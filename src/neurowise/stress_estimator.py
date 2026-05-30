"""Stress Estimator Module for NeuroWise Study."""
import json
from typing import Tuple, List, Dict, Any
from .config import get_openai_client, MODEL_NAME
from .prompts import STRESS_CLASSIFIER_PROMPT


class StressEstimator:
    """
    Calculates and tracks stress scores for the autistic partner agent.
    Uses anchors, deltas, and floor rules as specified in the study design.
    """

    # Stress anchors
    PRE_TRIGGER_BASELINE = 0.1
    POST_TRIGGER_ANCHOR = 0.5
    RESOLUTION_FLOOR = 0.25
    CEILING = 1.0

    # Delta adjustments per turn
    DELTAS = {
        "INVALIDATION": 0.2,
        "PRESSURE": 0.3,
        "VALIDATION": -0.1,
        "OPTIONS_AGENCY": -0.1,
        "SENSORY_BRIDGE": -0.2,
    }
    DECAY = -0.05

    def __init__(self):
        self.current_score = self.PRE_TRIGGER_BASELINE
        self.triggered = False
        self.turn_history: List[Dict[str, Any]] = []
        self.client = None

    def _get_client(self):
        """Lazy initialization of OpenAI client."""
        if self.client is None:
            self.client = get_openai_client()
        return self.client

    def classify_message(self, message: str) -> Tuple[List[str], str]:
        """
        Use LLM to classify the user's message into stress-relevant categories.

        Returns:
            Tuple of (categories list, rationale string)
        """
        try:
            client = self._get_client()
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": STRESS_CLASSIFIER_PROMPT},
                    {"role": "user", "content": f"Classify this message: \"{message}\""}
                ],
                temperature=0.3,
                max_tokens=200
            )

            result_text = response.choices[0].message.content.strip()

            # Parse JSON response
            # Handle potential markdown code blocks
            if "```" in result_text:
                result_text = result_text.split("```")[1]
                if result_text.startswith("json"):
                    result_text = result_text[4:]
                result_text = result_text.strip()

            result = json.loads(result_text)
            return result.get("categories", ["NEUTRAL"]), result.get("rationale", "")

        except Exception as e:
            print(f"Classification error: {e}")
            return ["NEUTRAL"], "Classification failed"

    def check_trigger(self, message: str) -> bool:
        """
        Check if the message contains the trigger event (revealing plan change).
        """
        trigger_phrases = [
            "closed", "no pizza", "thai", "curry", "pad thai",
            "different", "changed", "couldn't get", "wasn't open",
            "not pizza", "something else", "instead"
        ]
        message_lower = message.lower()
        return any(phrase in message_lower for phrase in trigger_phrases)

    def calculate_stress(self, user_message: str) -> Tuple[float, str, List[str]]:
        """
        Calculate stress score after a user message.

        Algorithm:
        1. Sum adjustments based on message categories
        2. Apply to previous score
        3. Apply decay if no stressors added
        4. Clip to floor (post-trigger) and ceiling

        Returns:
            Tuple of (stress_score, rationale, categories)
        """
        previous_score = self.current_score

        # Check for trigger event
        if not self.triggered and self.check_trigger(user_message):
            self.triggered = True
            self.current_score = self.POST_TRIGGER_ANCHOR

        # Classify the message
        categories, rationale = self.classify_message(user_message)

        # Calculate net adjustment
        net_adjustment = 0.0
        for category in categories:
            if category in self.DELTAS:
                net_adjustment += self.DELTAS[category]

        # Apply adjustment
        temp_score = self.current_score + net_adjustment

        # Apply decay if no stressors were added
        if net_adjustment <= 0:
            temp_score += self.DECAY

        # Apply floor and ceiling (The Floor Rule)
        if self.triggered:
            final_score = max(self.RESOLUTION_FLOOR, min(temp_score, self.CEILING))
        else:
            final_score = max(self.PRE_TRIGGER_BASELINE, min(temp_score, self.CEILING))

        self.current_score = final_score

        # Record turn history
        self.turn_history.append({
            "message": user_message,
            "categories": categories,
            "rationale": rationale,
            "previous_score": previous_score,
            "adjustment": net_adjustment,
            "final_score": final_score,
            "triggered": self.triggered
        })

        return final_score, rationale, categories

    def get_stress_delta(self) -> float:
        """Get the change in stress from the previous turn."""
        if len(self.turn_history) < 2:
            return 0.0
        return self.turn_history[-1]["final_score"] - self.turn_history[-2]["final_score"]

    def get_recent_scores(self, n: int = 2) -> List[float]:
        """Get the last n stress scores."""
        return [t["final_score"] for t in self.turn_history[-n:]]

    def reset(self):
        """Reset the stress estimator to initial state."""
        self.current_score = self.PRE_TRIGGER_BASELINE
        self.triggered = False
        self.turn_history = []


class InterventionEngine:
    """
    Determines when to show Interpreter and Coach interventions.
    Implements the Strategic Intervention Logic (Trigger Engine).
    """

    def __init__(self, stress_estimator: StressEstimator):
        self.stress_estimator = stress_estimator
        self.last_intervention_type = None
        self.last_intervention_turn = -2  # Allow first turn intervention

    def should_intervene(self, current_turn: int) -> Dict[str, Any]:
        """
        Determine if and what type of intervention should occur.

        Priority Order:
        1. Mistake (stress increase >= 0.1) -> Interpreter + Coach
        2. Plateau (stress > 0.4 for 2 turns, not dropping) -> Coach only
        3. Win (stress drops >= 0.15 to < 0.5) -> Coach praise
        4. Neutral -> No intervention

        Constraints:
        - Max 1 intervention per turn
        - Cooldown: no same-type intervention on consecutive turns

        Returns:
            Dict with keys: type, show_interpreter, show_coach, reason
        """
        history = self.stress_estimator.turn_history
        if not history:
            return {"type": "NEUTRAL", "show_interpreter": False, "show_coach": False, "reason": "No history"}

        current_score = history[-1]["final_score"]
        stress_delta = self.stress_estimator.get_stress_delta()
        recent_scores = self.stress_estimator.get_recent_scores(2)

        intervention = {"type": "NEUTRAL", "show_interpreter": False, "show_coach": False, "reason": ""}

        # Priority 1: Mistake (Immediate Repair)
        if stress_delta >= 0.1:
            if self.last_intervention_type != "MISTAKE" or current_turn - self.last_intervention_turn > 1:
                intervention = {
                    "type": "MISTAKE",
                    "show_interpreter": True,
                    "show_coach": True,
                    "reason": f"Stress increased by {stress_delta:.2f}"
                }

        # Priority 2: Plateau (Breakthrough Needed)
        elif len(recent_scores) >= 2 and all(s > 0.4 for s in recent_scores) and stress_delta > -0.05:
            if self.last_intervention_type != "PLATEAU" or current_turn - self.last_intervention_turn > 1:
                intervention = {
                    "type": "PLATEAU",
                    "show_interpreter": False,
                    "show_coach": True,
                    "reason": "Stress stuck above 0.4 for 2+ turns"
                }

        # Priority 3: Win (Reinforcement)
        elif stress_delta <= -0.15 and current_score < 0.5:
            if self.last_intervention_type != "WIN" or current_turn - self.last_intervention_turn > 1:
                intervention = {
                    "type": "WIN",
                    "show_interpreter": False,
                    "show_coach": True,
                    "reason": f"Stress dropped significantly to {current_score:.2f}"
                }

        # Update tracking if intervention occurs
        if intervention["type"] != "NEUTRAL":
            self.last_intervention_type = intervention["type"]
            self.last_intervention_turn = current_turn

        return intervention
