"""
Baseline Condition Streamlit App for NeuroWise Study.
Simple chat interface with Autistic Partner Agent (Alex) only.
No Interpreter, Coach, or visible Stress Bar.
"""
import streamlit as st
import os
from datetime import datetime

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from neurowise.config import get_openai_client, MODEL_NAME, MAX_TOKENS, TEMPERATURE
from neurowise.prompts import ALEX_SYSTEM_PROMPT, SCENARIO_INSTRUCTIONS
from neurowise.stress_estimator import StressEstimator
from neurowise.session_logger import SessionLogger
from neurowise.survey_config import PRE_SURVEY, POST_SURVEY, LIKERT_7, LIKERT_7_LEARNING, LIKERT_7_LIKELIHOOD

# Page configuration
st.set_page_config(
    page_title="Communication Practice - Baseline",
    page_icon="💬",
    layout="centered"
)

# Custom CSS for survey styling
st.markdown("""
<style>
/* Make question labels same size as answers */
.stRadio > label, .stSelectbox > label, .stMultiSelect > label,
.stTextArea > label, .stNumberInput > label {
    font-size: 14px !important;
    font-weight: normal !important;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if "stage" not in st.session_state:
        st.session_state.stage = "consent"
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "stress_estimator" not in st.session_state:
        st.session_state.stress_estimator = StressEstimator()
    if "logger" not in st.session_state:
        st.session_state.logger = SessionLogger(condition="baseline")
    if "conversation_start" not in st.session_state:
        st.session_state.conversation_start = None
    if "pre_survey_responses" not in st.session_state:
        st.session_state.pre_survey_responses = {}
    if "post_survey_responses" not in st.session_state:
        st.session_state.post_survey_responses = {}

init_session_state()


def get_alex_response(user_message: str) -> str:
    """Get response from Alex (Autistic Partner Agent)."""
    try:
        client = get_openai_client()

        # Build conversation history for context
        messages = [{"role": "system", "content": ALEX_SYSTEM_PROMPT}]
        for msg in st.session_state.messages:
            role = "assistant" if msg["role"] == "alex" else "user"
            messages.append({"role": role, "content": msg["content"]})
        messages.append({"role": "user", "content": user_message})

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"[Error communicating with Alex: {str(e)}]"


def render_consent():
    """Render consent screen."""
    st.title("Communication Practice Study")

    st.markdown("""
    ### Welcome!

    Thank you for your interest in participating in this study about practicing communication
    with a simulated partner.

    **What you'll do:**
    1. Complete a brief pre-survey (~5 minutes)
    2. Practice a conversation scenario (~5-10 minutes)
    3. Complete a post-survey (~10 minutes)

    **Important information:**
    - You will interact with a simulated autistic partner in a challenging conversation scenario
    - The interaction may involve mild emotional discomfort as you navigate a difficult situation
    - Your participation is voluntary and you can withdraw at any time
    - All data will be kept confidential and used only for research purposes

    **Estimated total time:** 20-30 minutes

    **Compensation:** $10
    """)

    st.markdown("---")

    session_code = st.text_input(
        "Session code (required)",
        placeholder="Use a non-identifying code for local testing"
    )

    consent = st.checkbox("I have read and understand the information above, and I consent to participate in this study.")

    if st.button("Continue", disabled=not consent or not session_code):
        st.session_state.session_code = session_code
        st.session_state.logger.set_session_code(session_code)
        st.session_state.stage = "pre_survey"
        st.rerun()


def render_survey_question(question: dict, key_prefix: str) -> any:
    """Render a single survey question and return its value."""
    q_id = question["id"]
    q_type = question["type"]
    q_number = question.get("number", "")
    q_text = f"{q_number}. {question['text']}" if q_number else question["text"]
    key = f"{key_prefix}_{q_id}"

    if q_type == "number":
        return st.number_input(
            q_text,
            min_value=question.get("min", 0),
            max_value=question.get("max", 100),
            value=None,
            key=key
        )

    elif q_type == "select":
        options = ["-- Select --"] + question["options"]
        selected = st.selectbox(q_text, options, key=key)
        return question["options"].index(selected) if selected != "-- Select --" else None

    elif q_type == "multiselect":
        return st.multiselect(q_text, question["options"], key=key)

    elif q_type == "likert7":
        return st.radio(
            q_text,
            options=range(7),
            format_func=lambda x: LIKERT_7[x],
            horizontal=True,
            index=None,
            key=key
        )

    elif q_type == "likert7_learning":
        return st.radio(
            q_text,
            options=range(7),
            format_func=lambda x: LIKERT_7_LEARNING[x],
            horizontal=True,
            index=None,
            key=key
        )

    elif q_type == "likert7_likelihood":
        return st.radio(
            q_text,
            options=range(7),
            format_func=lambda x: LIKERT_7_LIKELIHOOD[x],
            horizontal=True,
            index=None,
            key=key
        )

    elif q_type == "textarea":
        return st.text_area(q_text, key=key)

    return None


def get_missing_required_questions(survey_sections, responses):
    """Return list of required questions that are not answered.
    Only textarea questions are optional; all other types are required.
    """
    missing = []
    for section in survey_sections:
        for question in section["questions"]:
            if question["type"] != "textarea":  # Only textarea is optional
                if question["id"] not in responses:
                    q_label = question.get("number", question["id"])
                    missing.append(q_label)
    return missing


def render_pre_survey():
    """Render pre-survey."""
    st.title("Pre-Survey")
    st.markdown("Please answer the following questions before we begin the activity.")

    responses = {}

    for section in PRE_SURVEY["sections"]:
        st.header(section["title"])
        if "instructions" in section:
            st.markdown(f"*{section['instructions']}*")

        for question in section["questions"]:
            response = render_survey_question(question, "pre")
            if response is not None:
                responses[question["id"]] = response

    st.markdown("---")

    if st.button("Continue to Activity"):
        # Check required questions are answered
        missing = get_missing_required_questions(PRE_SURVEY["sections"], responses)
        if missing:
            st.error(f"Please answer all required questions: {', '.join(missing)}")
            return

        # Check for screening exclusion
        if responses.get("autism_diagnosis") == 0:  # "Yes"
            st.error("Thank you for your interest, but this study is designed for non-autistic participants.")
            return

        # Check attention check
        if responses.get("attention_pre") != 4:  # Should be "Somewhat agree"
            st.warning("Please review your responses carefully.")
            return

        # Store responses
        st.session_state.pre_survey_responses = responses
        st.session_state.logger.log_pre_survey(responses)
        st.session_state.stage = "scenario"
        st.rerun()


def render_scenario():
    """Render scenario instructions."""
    st.title("Conversation Scenario")

    st.markdown('<p style="color: red; font-size: 24px; font-weight: bold;">⚠️ PLEASE READ CAREFULLY</p>', unsafe_allow_html=True)

    st.markdown(SCENARIO_INSTRUCTIONS)

    st.markdown("---")
    st.info("**Remember:** Your partner Alex is autistic. Navigate the conversation thoughtfully and try to reach a resolution.")

    if st.button("Start Conversation"):
        st.session_state.conversation_start = datetime.now()
        st.session_state.stage = "chat"
        st.rerun()


def render_chat():
    """Render chat interface."""
    st.title("Conversation with Alex")

    st.sidebar.markdown("---")
    st.sidebar.markdown("**Instructions:**")
    st.sidebar.markdown("Initiate the conversation by telling Alex you are home and explaining that the dinner plan has changed.")

    if st.sidebar.button("End Conversation"):
        st.session_state.stage = "post_survey"
        st.rerun()

    with st.sidebar.expander("View Scenario"):
        st.markdown(SCENARIO_INSTRUCTIONS)

    # Display chat messages
    for message in st.session_state.messages:
        role = message["role"]
        with st.chat_message("user" if role == "user" else "assistant"):
            if role == "alex":
                st.markdown(f"**Alex:** {message['content']}")
            else:
                st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Type your message to Alex..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.spinner("Alex is typing..."):
            # Calculate stress (logged but not displayed)
            stress_score, rationale, categories = st.session_state.stress_estimator.calculate_stress(prompt)

            # Log user message with stress data
            st.session_state.logger.log_message(
                speaker="user",
                message=prompt,
                stress_score=stress_score,
                stress_rationale=rationale,
                categories=categories
            )

            # Get Alex's response
            alex_response = get_alex_response(prompt)
            st.session_state.messages.append({"role": "alex", "content": alex_response})

            # Log Alex's response
            st.session_state.logger.log_message(speaker="alex", message=alex_response)

        st.rerun()


def render_post_survey():
    """Render post-survey."""
    st.title("Post-Survey")
    st.markdown("Thank you for completing the conversation! Please answer a few final questions.")

    responses = {}

    for section in POST_SURVEY["sections"]:
        st.header(section["title"])
        if "instructions" in section:
            st.markdown(f"*{section['instructions']}*")

        for question in section["questions"]:
            response = render_survey_question(question, "post")
            if response is not None:
                responses[question["id"]] = response

    st.markdown("---")

    if st.button("Submit Survey"):
        # Check required questions are answered
        missing = get_missing_required_questions(POST_SURVEY["sections"], responses)
        if missing:
            st.error(f"Please answer all required questions: {', '.join(missing)}")
            return

        # Check attention check
        if responses.get("attention_post") != 4:  # Should be "Somewhat agree" (index 4)
            st.warning("Please review your responses carefully.")
            return

        # Store responses and end session
        st.session_state.post_survey_responses = responses
        st.session_state.logger.log_post_survey(responses)
        st.session_state.logger.end_session()
        st.session_state.stage = "complete"
        st.rerun()


def render_complete():
    """Render completion screen."""
    st.title("Thank You!")

    st.success("You have completed the study. Thank you for your participation!")

    st.markdown("""
    ### What we were studying

    This study explored how people communicate with autistic partners during challenging situations,
    specifically around routine changes and sensory experiences.

    Your responses will help us understand how to better support communication between
    autistic and non-autistic people.

    ### Your session has been saved

    If you have any questions about this study, please contact the research team.
    """)

    # Show session ID for reference
    st.info(f"Session ID: {st.session_state.logger.session_id}")


# Main app logic
def main():
    stage = st.session_state.stage

    if stage == "consent":
        render_consent()
    elif stage == "pre_survey":
        render_pre_survey()
    elif stage == "scenario":
        render_scenario()
    elif stage == "chat":
        render_chat()
    elif stage == "post_survey":
        render_post_survey()
    elif stage == "complete":
        render_complete()


if __name__ == "__main__":
    main()
