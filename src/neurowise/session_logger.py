"""
Session Logger for NeuroWise Study.
Handles logging of conversation data and survey responses to JSON files and Google Sheets.
"""
import json
import os
import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd

try:
    import gspread
    from google.oauth2.service_account import Credentials
    GSPREAD_AVAILABLE = True
except ImportError:
    GSPREAD_AVAILABLE = False


def get_sheets_client():
    """
    Get Google Sheets client using Streamlit secrets.
    Returns None if credentials are not configured.
    """
    if not GSPREAD_AVAILABLE:
        return None, None

    try:
        import streamlit as st

        if "gcp_service_account" not in st.secrets:
            return None, None

        scopes = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]

        credentials = Credentials.from_service_account_info(
            st.secrets["gcp_service_account"],
            scopes=scopes
        )

        client = gspread.authorize(credentials)
        spreadsheet_id = st.secrets.get("spreadsheet_id")

        if not spreadsheet_id:
            return None, None

        return client, spreadsheet_id
    except Exception:
        return None, None


class SessionLogger:
    """
    Logs participant session data including surveys and conversations.
    Data is saved to Google Sheets (if configured) and JSON files locally.
    """

    def __init__(self, condition: str, data_dir: str = "data/sessions"):
        """
        Initialize a new session.

        Args:
            condition: "baseline" or "neurowise"
            data_dir: Directory to save session files
        """
        self.session_id = str(uuid.uuid4())
        self.condition = condition
        self.data_dir = data_dir
        self.timestamp_start = datetime.now().isoformat()
        self.timestamp_end: Optional[str] = None

        self.session_code: Optional[str] = None
        self.pre_survey: Dict[str, Any] = {}
        self.post_survey: Dict[str, Any] = {}
        self.conversation: List[Dict[str, Any]] = []

        # Ensure data directory exists
        os.makedirs(data_dir, exist_ok=True)

    def set_session_code(self, session_code: str):
        """Set the non-identifying session code."""
        self.session_code = session_code

    def log_pre_survey(self, responses: Dict[str, Any]):
        """Log pre-survey responses."""
        self.pre_survey = {
            "timestamp": datetime.now().isoformat(),
            "responses": responses
        }

    def log_post_survey(self, responses: Dict[str, Any]):
        """Log post-survey responses."""
        self.post_survey = {
            "timestamp": datetime.now().isoformat(),
            "responses": responses
        }

    def log_message(
        self,
        speaker: str,
        message: str,
        stress_score: Optional[float] = None,
        stress_rationale: Optional[str] = None,
        categories: Optional[List[str]] = None,
        intervention_type: Optional[str] = None
    ):
        """
        Log a conversation message.

        Args:
            speaker: "user", "alex", "interpreter", or "coach"
            message: The message content
            stress_score: Current stress score (if applicable)
            stress_rationale: Explanation of stress change
            categories: Classification categories for the message
            intervention_type: Type of intervention triggered (if any)
        """
        turn_number = len([m for m in self.conversation if m["speaker"] == "user"]) + (1 if speaker == "user" else 0)

        entry = {
            "turn": turn_number,
            "speaker": speaker,
            "message": message,
            "timestamp": datetime.now().isoformat(),
        }

        if stress_score is not None:
            entry["stress_score"] = stress_score
        if stress_rationale:
            entry["stress_rationale"] = stress_rationale
        if categories:
            entry["categories"] = categories
        if intervention_type:
            entry["intervention_type"] = intervention_type

        self.conversation.append(entry)

    def end_session(self):
        """Mark the session as ended and save to file and Google Sheets."""
        self.timestamp_end = datetime.now().isoformat()
        self._save()
        self._save_to_sheets()

    def _save(self):
        """Save session data to JSON file."""
        data = {
            "session_id": self.session_id,
            "condition": self.condition,
            "session_code": self.session_code,
            "timestamp_start": self.timestamp_start,
            "timestamp_end": self.timestamp_end,
            "pre_survey": self.pre_survey,
            "conversation": self.conversation,
            "post_survey": self.post_survey,
            "metadata": {
                "total_turns": len([m for m in self.conversation if m["speaker"] == "user"]),
                "conversation_messages": len(self.conversation)
            }
        }

        filename = f"{self.session_id}_{self.condition}.json"
        filepath = os.path.join(self.data_dir, filename)

        with open(filepath, "w") as f:
            json.dump(data, f, indent=2)

        return filepath

    def _save_to_sheets(self):
        """Save session data to Google Sheets."""
        client, spreadsheet_id = get_sheets_client()
        if client is None:
            return  # Sheets not configured, skip silently

        try:
            spreadsheet = client.open_by_key(spreadsheet_id)

            # Save to participants sheet
            self._append_participant_row(spreadsheet)

            # Save to conversations sheet
            self._append_conversation_rows(spreadsheet)

            # Save to stress_scores sheet
            self._append_stress_rows(spreadsheet)

        except Exception as e:
            # Log error but don't crash the app
            print(f"Error saving to Google Sheets: {e}")

    def _append_participant_row(self, spreadsheet):
        """Append a row to the participants sheet."""
        try:
            sheet = spreadsheet.worksheet("participants")
        except gspread.WorksheetNotFound:
            return

        # Build row data
        row = {
            "session_id": self.session_id,
            "condition": self.condition,
            "session_code": self.session_code or "",
            "timestamp_start": self.timestamp_start,
            "timestamp_end": self.timestamp_end or "",
            "total_turns": len([m for m in self.conversation if m["speaker"] == "user"])
        }

        # Flatten pre-survey responses
        for key, val in self.pre_survey.get("responses", {}).items():
            row[f"pre_{key}"] = val if val is not None else ""

        # Flatten post-survey responses
        for key, val in self.post_survey.get("responses", {}).items():
            row[f"post_{key}"] = val if val is not None else ""

        # Get existing headers or create them
        existing = sheet.get_all_values()
        if not existing:
            # First row - add headers
            headers = list(row.keys())
            sheet.append_row(headers)
            sheet.append_row([str(row.get(h, "")) for h in headers])
        else:
            headers = existing[0]
            # Add any new columns
            new_headers = [k for k in row.keys() if k not in headers]
            if new_headers:
                headers = headers + new_headers
                sheet.update("1:1", [headers])

            # Append row matching header order
            row_values = [str(row.get(h, "")) for h in headers]
            sheet.append_row(row_values)

    def _append_conversation_rows(self, spreadsheet):
        """Append rows to the conversations sheet."""
        try:
            sheet = spreadsheet.worksheet("conversations")
        except gspread.WorksheetNotFound:
            return

        headers = [
            "session_id", "condition", "session_code", "turn", "speaker",
            "message", "timestamp", "stress_score", "stress_rationale",
            "categories"
        ]

        # Check if headers exist, add if missing or incorrect
        existing = sheet.get_all_values()
        if not existing or existing[0] != headers:
            if existing and existing[0] != headers:
                # Insert headers at top
                sheet.insert_row(headers, 1)
            else:
                sheet.append_row(headers)

        # Append each message
        for msg in self.conversation:
            categories = msg.get("categories", [])
            row = [
                self.session_id,
                self.condition,
                self.session_code or "",
                msg.get("turn", ""),
                msg.get("speaker", ""),
                msg.get("message", ""),
                msg.get("timestamp", ""),
                msg.get("stress_score", ""),
                msg.get("stress_rationale", ""),
                ",".join(categories) if categories else ""
            ]
            sheet.append_row(row)

    def _append_stress_rows(self, spreadsheet):
        """Append rows to the stress_scores sheet."""
        try:
            sheet = spreadsheet.worksheet("stress_scores")
        except gspread.WorksheetNotFound:
            return

        headers = [
            "session_id", "condition", "session_code", "turn",
            "stress_score", "stress_rationale", "categories"
        ]

        # Check if headers exist, add if missing or incorrect
        existing = sheet.get_all_values()
        if not existing or existing[0] != headers:
            if existing and existing[0] != headers:
                # Insert headers at top
                sheet.insert_row(headers, 1)
            else:
                sheet.append_row(headers)

        # Append stress data for user messages only
        for msg in self.conversation:
            if msg.get("speaker") == "user" and "stress_score" in msg:
                categories = msg.get("categories", [])
                row = [
                    self.session_id,
                    self.condition,
                    self.session_code or "",
                    msg.get("turn", ""),
                    msg.get("stress_score", ""),
                    msg.get("stress_rationale", ""),
                    ",".join(categories) if categories else ""
                ]
                sheet.append_row(row)

    def get_session_data(self) -> Dict[str, Any]:
        """Get current session data as a dictionary."""
        return {
            "session_id": self.session_id,
            "condition": self.condition,
            "session_code": self.session_code,
            "timestamp_start": self.timestamp_start,
            "timestamp_end": self.timestamp_end,
            "pre_survey": self.pre_survey,
            "conversation": self.conversation,
            "post_survey": self.post_survey
        }


def export_sessions_to_csv(data_dir: str = "data/sessions", output_dir: str = "data") -> Dict[str, str]:
    """
    Export all session data to CSV files for analysis.

    Creates:
    - participants.csv: One row per participant with survey data
    - conversations.csv: One row per message
    - stress_scores.csv: One row per user turn with stress data

    Returns:
        Dict mapping export type to filepath
    """
    sessions = []
    conversations = []
    stress_data = []

    # Load all session files
    for filename in os.listdir(data_dir):
        if filename.endswith(".json"):
            filepath = os.path.join(data_dir, filename)
            with open(filepath) as f:
                session = json.load(f)
                sessions.append(session)

                # Extract conversation data
                for msg in session.get("conversation", []):
                    conv_row = {
                        "session_id": session["session_id"],
                        "condition": session["condition"],
                        "session_code": session.get("session_code"),
                        **msg
                    }
                    conversations.append(conv_row)

                    # Extract stress data for user messages
                    if msg.get("speaker") == "user" and "stress_score" in msg:
                        stress_row = {
                            "session_id": session["session_id"],
                            "condition": session["condition"],
                            "turn": msg["turn"],
                            "stress_score": msg["stress_score"],
                            "stress_rationale": msg.get("stress_rationale", ""),
                            "categories": ",".join(msg.get("categories", []))
                        }
                        stress_data.append(stress_row)

    # Create DataFrames and export
    os.makedirs(output_dir, exist_ok=True)
    output_files = {}

    if sessions:
        # Flatten participant data
        participant_rows = []
        for s in sessions:
            row = {
                "session_id": s["session_id"],
                "condition": s["condition"],
                "session_code": s.get("session_code"),
                "timestamp_start": s["timestamp_start"],
                "timestamp_end": s.get("timestamp_end"),
                "total_turns": s.get("metadata", {}).get("total_turns", 0)
            }
            # Flatten survey responses
            for key, val in s.get("pre_survey", {}).get("responses", {}).items():
                row[f"pre_{key}"] = val
            for key, val in s.get("post_survey", {}).get("responses", {}).items():
                row[f"post_{key}"] = val
            participant_rows.append(row)

        df_participants = pd.DataFrame(participant_rows)
        participants_path = os.path.join(output_dir, "participants.csv")
        df_participants.to_csv(participants_path, index=False)
        output_files["participants"] = participants_path

    if conversations:
        df_conversations = pd.DataFrame(conversations)
        conversations_path = os.path.join(output_dir, "conversations.csv")
        df_conversations.to_csv(conversations_path, index=False)
        output_files["conversations"] = conversations_path

    if stress_data:
        df_stress = pd.DataFrame(stress_data)
        stress_path = os.path.join(output_dir, "stress_scores.csv")
        df_stress.to_csv(stress_path, index=False)
        output_files["stress_scores"] = stress_path

    return output_files
