"""
NeuroWise Condition Streamlit App for NeuroWise Study.
Full system with Autistic Partner Agent, Stress Bar, Interpreter, and Coach.
"""
import streamlit as st
import os
import re
from datetime import datetime

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../src")))

from neurowise.config import get_openai_client, MODEL_NAME, MAX_TOKENS, TEMPERATURE
from neurowise.prompts import ALEX_SYSTEM_PROMPT, INTERPRETER_SYSTEM_PROMPT, COACH_SYSTEM_PROMPT, SCENARIO_INSTRUCTIONS
from neurowise.stress_estimator import StressEstimator, InterventionEngine
from neurowise.session_logger import SessionLogger
from neurowise.survey_config import PRE_SURVEY, POST_SURVEY, POST_SURVEY_NEUROWISE_ONLY, LIKERT_7, LIKERT_7_LEARNING, LIKERT_7_LIKELIHOOD

# Page configuration
st.set_page_config(
    page_title="NeuroWise - Communication Practice",
    page_icon="🧠",
    layout="wide"
)

# Custom CSS for stress bar (dark mode compatible) and survey styling
st.markdown("""
<style>
.stress-bar-container {
    padding: 10px;
    border-radius: 10px;
    background-color: #252540;
    margin-bottom: 20px;
}
.stress-label {
    font-weight: bold;
    margin-bottom: 5px;
    color: #e0e0e0;
}
.interpreter-box {
    background-color: #1a3a4a;
    border-left: 4px solid #4a9eff;
    padding: 15px;
    margin: 10px 0;
    border-radius: 5px;
    color: #e0e0e0;
}
.coach-box {
    background-color: #1a3a1a;
    border-left: 4px solid #4aff4a;
    padding: 15px;
    margin: 10px 0;
    border-radius: 5px;
    color: #e0e0e0;
}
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
    if "intervention_engine" not in st.session_state:
        st.session_state.intervention_engine = InterventionEngine(st.session_state.stress_estimator)
    if "logger" not in st.session_state:
        st.session_state.logger = SessionLogger(condition="neurowise")
    if "conversation_start" not in st.session_state:
        st.session_state.conversation_start = None
    if "pre_survey_responses" not in st.session_state:
        st.session_state.pre_survey_responses = {}
    if "post_survey_responses" not in st.session_state:
        st.session_state.post_survey_responses = {}
    if "current_turn" not in st.session_state:
        st.session_state.current_turn = 0
    if "interpreter_message" not in st.session_state:
        st.session_state.interpreter_message = None
    if "coach_message" not in st.session_state:
        st.session_state.coach_message = None

init_session_state()


def markdown_to_html(text: str) -> str:
    """Convert markdown bold/italic to HTML for display in custom divs."""
    # Convert **text** to <strong>text</strong>
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    # Convert *text* to <em>text</em>
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    # Convert newlines to <br>
    text = text.replace('\n', '<br>')
    return text


def get_stress_color(score: float) -> str:
    """Get color for stress bar based on score."""
    if score < 0.3:
        return "#4CAF50"  # Green
    elif score < 0.5:
        return "#FFC107"  # Yellow
    elif score < 0.7:
        return "#FF9800"  # Orange
    else:
        return "#F44336"  # Red


def render_stress_bar(score: float):
    """Render the stress bar visualization."""
    color = get_stress_color(score)
    percentage = int(score * 100)

    st.markdown(f"""
    <div class="stress-bar-container">
        <div class="stress-label">Alex's Stress Level</div>
        <div style="background-color: #444444; border-radius: 10px; height: 25px; overflow: hidden;">
            <div style="background-color: {color}; width: {percentage}%; height: 100%;
                        transition: width 0.5s ease-in-out; border-radius: 10px;">
            </div>
        </div>
        <div style="text-align: center; margin-top: 5px; font-size: 14px; color: #e0e0e0;">
            {percentage}% - {"Very Calm" if score < 0.2 else "Calm" if score < 0.4 else "Moderate" if score < 0.6 else "High" if score < 0.8 else "Very High"}
        </div>
    </div>
    """, unsafe_allow_html=True)


def get_alex_response(user_message: str) -> str:
    """Get response from Alex (Autistic Partner Agent)."""
    try:
        client = get_openai_client()

        messages = [{"role": "system", "content": ALEX_SYSTEM_PROMPT}]
        for msg in st.session_state.messages:
            if msg["role"] in ["user", "alex"]:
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


def get_interpreter_response(user_message: str, stress_score: float, categories: list) -> str:
    """Get response from Interpreter Agent."""
    try:
        client = get_openai_client()

        context = f"""
User's message: "{user_message}"
Current stress level: {stress_score:.2f}
Message categories: {', '.join(categories)}

Recent conversation context:
"""
        for msg in st.session_state.messages[-4:]:
            if msg["role"] in ["user", "alex"]:
                context += f"- {msg['role'].title()}: {msg['content']}\n"

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": INTERPRETER_SYSTEM_PROMPT},
                {"role": "user", "content": f"Explain how Alex might be interpreting this interaction:\n{context}"}
            ],
            temperature=0.7,
            max_tokens=250
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"[Interpreter unavailable: {str(e)}]"


def get_coach_response(user_message: str, stress_score: float, intervention_type: str) -> str:
    """Get response from Coach Agent."""
    try:
        client = get_openai_client()

        if intervention_type == "WIN":
            prompt = f"""The user just made a good move! Stress dropped to {stress_score:.2f}.
User's message: "{user_message}"
Provide brief positive reinforcement explaining what worked."""
        else:
            prompt = f"""
User's message: "{user_message}"
Current stress level: {stress_score:.2f}
Situation: {"User needs immediate repair" if intervention_type == "MISTAKE" else "Conversation is stuck at high stress"}

Recent conversation:
"""
            for msg in st.session_state.messages[-4:]:
                if msg["role"] in ["user", "alex"]:
                    prompt += f"- {msg['role'].title()}: {msg['content']}\n"

            prompt += "\nProvide a helpful suggestion for what the user could try next."

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": COACH_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=200
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"[Coach unavailable: {str(e)}]"


def render_consent():
    """Render consent screen."""
    st.title("NeuroWise Communication Practice")

    st.markdown("""
    ### Welcome!

    Thank you for your interest in participating in this study about practicing communication
    with a simulated partner using the NeuroWise system.

    **What you'll do:**
    1. Complete a brief pre-survey (~5 minutes)
    2. Practice a conversation scenario with AI support (~5-10 minutes)
    3. Complete a post-survey (~10 minutes)

    **About NeuroWise:**
    During your conversation, you'll have access to:
    - **Stress Bar** - Shows how your partner is feeling
    - **Interpreter** - Explains your partner's perspective
    - **Coach** - Suggests helpful response strategies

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
        if responses.get("autism_diagnosis") == 0:
            st.error("Thank you for your interest, but this study is designed for non-autistic participants.")
            return

        if responses.get("attention_pre") != 4:
            st.warning("Please review your responses carefully.")
            return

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

    st.info("""
    **NeuroWise Features:**
    During your conversation, you'll see:
    - A **Stress Bar** showing Alex's current stress level
    - **Interpreter messages** explaining Alex's perspective
    - **Coach suggestions** to help you respond more effectively

    Use these tools to help navigate the conversation!
    """)

    if st.button("Start Conversation"):
        st.session_state.conversation_start = datetime.now()
        st.session_state.stage = "chat"
        st.rerun()


def render_chat():
    """Render chat interface with NeuroWise features."""
    st.title("Conversation with Alex")

    # Create layout: main chat area and sidebar
    col_main, col_support = st.columns([2, 1])

    with col_support:
        st.markdown("### NeuroWise Support")

        # Stress Bar
        current_stress = st.session_state.stress_estimator.current_score
        render_stress_bar(current_stress)

        st.markdown("---")

        # Interpreter Panel
        if st.session_state.interpreter_message:
            st.markdown("#### 🔍 Interpreter")
            st.markdown(f"""
            <div class="interpreter-box">
            {markdown_to_html(st.session_state.interpreter_message)}
            </div>
            """, unsafe_allow_html=True)

        # Coach Panel
        if st.session_state.coach_message:
            st.markdown("#### 💡 Coach")
            st.markdown(f"""
            <div class="coach-box">
            {markdown_to_html(st.session_state.coach_message)}
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        if st.button("End Conversation"):
            st.session_state.stage = "post_survey"
            st.rerun()

        with st.expander("View Scenario"):
            st.markdown(SCENARIO_INSTRUCTIONS)

    with col_main:
        # Display chat messages
        chat_container = st.container()
        with chat_container:
            for message in st.session_state.messages:
                role = message["role"]
                if role == "user":
                    with st.chat_message("user"):
                        st.markdown(message["content"])
                elif role == "alex":
                    with st.chat_message("assistant"):
                        st.markdown(f"**Alex:** {message['content']}")

        # Chat input
        if prompt := st.chat_input("Type your message to Alex..."):
            st.session_state.current_turn += 1

            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})

            with st.spinner("Alex is typing..."):
                # Calculate stress
                stress_score, rationale, categories = st.session_state.stress_estimator.calculate_stress(prompt)

                # Check for interventions
                intervention = st.session_state.intervention_engine.should_intervene(st.session_state.current_turn)

                # Log user message
                st.session_state.logger.log_message(
                    speaker="user",
                    message=prompt,
                    stress_score=stress_score,
                    stress_rationale=rationale,
                    categories=categories,
                    intervention_type=intervention["type"]
                )

                # Get and show interpreter message if triggered
                if intervention["show_interpreter"]:
                    interpreter_msg = get_interpreter_response(prompt, stress_score, categories)
                    st.session_state.interpreter_message = interpreter_msg
                    st.session_state.logger.log_message(speaker="interpreter", message=interpreter_msg)
                else:
                    st.session_state.interpreter_message = None

                # Get and show coach message if triggered
                if intervention["show_coach"]:
                    coach_msg = get_coach_response(prompt, stress_score, intervention["type"])
                    st.session_state.coach_message = coach_msg
                    st.session_state.logger.log_message(speaker="coach", message=coach_msg)
                else:
                    st.session_state.coach_message = None

                # Get Alex's response
                alex_response = get_alex_response(prompt)
                st.session_state.messages.append({"role": "alex", "content": alex_response})
                st.session_state.logger.log_message(speaker="alex", message=alex_response)

            st.rerun()


def render_post_survey():
    """Render post-survey with NeuroWise-specific questions."""
    st.title("Post-Survey")
    st.markdown("Thank you for completing the conversation! Please answer a few final questions.")

    responses = {}

    # Regular post-survey sections
    for section in POST_SURVEY["sections"]:
        st.header(section["title"])
        if "instructions" in section:
            st.markdown(f"*{section['instructions']}*")

        for question in section["questions"]:
            response = render_survey_question(question, "post")
            if response is not None:
                responses[question["id"]] = response

    # NeuroWise-specific sections
    for section in POST_SURVEY_NEUROWISE_ONLY["sections"]:
        st.header(section["title"])
        if "instructions" in section:
            st.markdown(f"*{section['instructions']}*")

        for question in section["questions"]:
            response = render_survey_question(question, "post_nw")
            if response is not None:
                responses[question["id"]] = response

    st.markdown("---")

    if st.button("Submit Survey"):
        if responses.get("attention_post") != 4:  # Should be "Somewhat agree" (index 4)
            st.warning("Please review your responses carefully.")
            return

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

    This study explored how the NeuroWise system—with its Stress Bar, Interpreter, and Coach—
    can help people communicate more effectively with autistic partners during challenging situations.

    Your responses will help us understand:
    - Whether these support tools help improve communication
    - How people use and perceive each feature
    - What makes communication practice effective

    ### Your session has been saved

    If you have any questions about this study, please contact the research team.
    """)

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
