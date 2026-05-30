"""Survey Configuration for NeuroWise Study."""
from typing import Dict, List, Any

# 7-point Likert scale options (standard agree/disagree)
LIKERT_7 = [
    "Strongly disagree",
    "Disagree",
    "Somewhat disagree",
    "Neither agree nor disagree",
    "Somewhat agree",
    "Agree",
    "Strongly agree"
]

# 7-point scale for perceived learning (Not at all to A great deal)
LIKERT_7_LEARNING = [
    "Not at all",
    "Very little",
    "A little",
    "Somewhat",
    "Moderately",
    "Quite a bit",
    "A great deal"
]

# 7-point scale for behavioral intentions (Not at all likely to Extremely likely)
LIKERT_7_LIKELIHOOD = [
    "Not at all likely",
    "Very unlikely",
    "Somewhat unlikely",
    "Neutral",
    "Somewhat likely",
    "Very likely",
    "Extremely likely"
]

# Pre-Survey Configuration
PRE_SURVEY: Dict[str, Any] = {
    "sections": [
        {
            "id": "S1",
            "title": "Communication Attitudes",
            "subtitle": "(Autistic-Non-autistic Conversations)",
            "instructions": "Please answer based on what you would actually do or believe in real conversations, especially when you're rushed, stressed, or unsure.",
            "questions": [
                {
                    "id": "ca_effort",
                    "number": "Q1",
                    "text": "In autistic-non-autistic conversations, effective communication often requires active effort from both people, not just one side.",
                    "type": "likert7"
                },
                {
                    "id": "ca_flexibility",
                    "number": "Q2",
                    "text": "Even when it feels inconvenient, successful interactions usually require mutual flexibility (both people adapting at least a bit).",
                    "type": "likert7"
                },
                {
                    "id": "ca_adjust",
                    "number": "Q3",
                    "text": "I am willing to adjust how I communicate with an autistic person (e.g., be clearer/more direct, slow down, change pacing), even if it feels awkward or less natural to me.",
                    "type": "likert7"
                },
                {
                    "id": "ca_check",
                    "number": "Q4",
                    "text": "When I notice confusion or tension, I try to check how the other person might be interpreting my words before assuming they are being difficult.",
                    "type": "likert7"
                },
                {
                    "id": "ca_identify",
                    "number": "Q5",
                    "text": "After a misunderstanding, I can usually identify at least one thing I could change in my own communication next time.",
                    "type": "likert7"
                },
                {
                    "id": "ca_explicit",
                    "number": "Q6",
                    "text": "In autistic-non-autistic conversations, I would rather clarify explicitly than rely on hints or 'reading between the lines.'",
                    "type": "likert7"
                },
                {
                    "id": "attention_pre",
                    "number": "Q7",
                    "text": "To show that you are paying attention, please select 'Somewhat agree' for this item.",
                    "type": "likert7",
                    "attention_check": True,
                    "correct_answer": 4  # Index of "Somewhat agree" (0-indexed)
                },
                {
                    "id": "ca_deficit",
                    "number": "Q8",
                    "text": "Most communication problems would go away if autistic people changed to match typical social rules.",
                    "type": "likert7",
                    "reverse_scored": True
                },
                {
                    "id": "ca_intentions",
                    "number": "Q9",
                    "text": "If my intentions are good, I don't really need to change how I communicate.",
                    "type": "likert7",
                    "reverse_scored": True
                }
            ]
        },
        {
            "id": "S2",
            "title": "Autism Familiarity & Contact",
            "questions": [
                {
                    "id": "contact_frequency",
                    "number": "Q10",
                    "text": "In a typical month, how often do you interact with autistic people?",
                    "type": "select",
                    "options": [
                        "Never",
                        "Once or twice",
                        "Three to five times",
                        "Six to ten times",
                        "More than ten times"
                    ]
                },
                {
                    "id": "autism_knowledge",
                    "number": "Q11",
                    "text": "I feel knowledgeable about autism and autistic experiences.",
                    "type": "likert7"
                }
            ]
        },
        {
            "id": "S3",
            "title": "Self-Evaluation",
            "questions": [
                {
                    "id": "se_sensory",
                    "number": "Q12",
                    "text": "I have a basic understanding of how autistic people may differ in sensory experiences and information processing.",
                    "type": "likert7"
                },
                {
                    "id": "se_confidence",
                    "number": "Q13",
                    "text": "When communicating with an autistic person, I feel confident that I can adjust my communication to meet their needs.",
                    "type": "likert7"
                }
            ]
        },
        {
            "id": "S4",
            "title": "Demographics & Background",
            "questions": [
                {
                    "id": "age",
                    "number": "Q14",
                    "text": "What is your age?",
                    "type": "number",
                    "min": 18,
                    "max": 100
                },
                {
                    "id": "gender",
                    "number": "Q15",
                    "text": "Gender (select one)",
                    "type": "select",
                    "options": [
                        "Man",
                        "Woman",
                        "Prefer to self-describe",
                        "Prefer not to say"
                    ],
                    "allow_other": True  # For "Prefer to self-describe"
                },
                {
                    "id": "role",
                    "number": "Q16",
                    "text": "Current role (Select ALL that apply)",
                    "type": "multiselect",
                    "options": [
                        "K-12 teacher",
                        "College / university instructor",
                        "College / university student",
                        "Autism-related professional (e.g., therapist, clinician, support worker)",
                        "Other helping professional (e.g., counselor, social worker)",
                        "Parent/guardian",
                        "Other"
                    ]
                },
                {
                    "id": "autism_diagnosis",
                    "number": "Q17",
                    "text": "Have you ever been formally diagnosed as autistic?",
                    "type": "select",
                    "options": ["Yes", "No"],
                    "screening": True,
                    "exclude_if": "Yes"
                },
                {
                    "id": "neurodivergent",
                    "number": "Q18",
                    "text": "Do you identify as neurodivergent (e.g., ADHD, Dyslexia, Dyspraxia, Anxiety Disorder), excluding Autism?",
                    "type": "select",
                    "options": ["Yes", "No"]
                }
            ]
        }
    ]
}

# Post-Survey Configuration
POST_SURVEY: Dict[str, Any] = {
    "sections": [
        {
            "id": "S1",
            "title": "Communication Attitudes (After the Activity)",
            "instructions": "Please indicate how much you agree or disagree with each statement now, after completing the activity.",
            "questions": [
                {
                    "id": "ca_effort_post",
                    "number": "Q1",
                    "text": "In autistic-non-autistic conversations, effective communication often requires active effort from both people, not just one side.",
                    "type": "likert7"
                },
                {
                    "id": "ca_flexibility_post",
                    "number": "Q2",
                    "text": "Even when it feels inconvenient, successful interactions usually require mutual flexibility (both people adapting at least a bit).",
                    "type": "likert7"
                },
                {
                    "id": "ca_adjust_post",
                    "number": "Q3",
                    "text": "I am willing to adjust how I communicate with an autistic person (e.g., be clearer/more direct, slow down, change pacing), even if it feels awkward or less natural to me.",
                    "type": "likert7"
                },
                {
                    "id": "ca_check_post",
                    "number": "Q4",
                    "text": "When I notice confusion or tension, I try to check how the other person might be interpreting my words before assuming they are being difficult.",
                    "type": "likert7"
                },
                {
                    "id": "ca_identify_post",
                    "number": "Q5",
                    "text": "After a misunderstanding, I can usually identify at least one thing I could change in my own communication next time.",
                    "type": "likert7"
                },
                {
                    "id": "ca_explicit_post",
                    "number": "Q6",
                    "text": "In autistic-non-autistic conversations, I would rather clarify explicitly than rely on hints or 'reading between the lines.'",
                    "type": "likert7"
                },
                {
                    "id": "ca_deficit_post",
                    "number": "Q7",
                    "text": "Most communication problems would go away if autistic people changed to match typical social rules.",
                    "type": "likert7",
                    "reverse_scored": True
                },
                {
                    "id": "ca_intentions_post",
                    "number": "Q8",
                    "text": "If my intentions are good, I don't really need to change how I communicate.",
                    "type": "likert7",
                    "reverse_scored": True
                },
                {
                    "id": "attention_post",
                    "number": "Q9",
                    "text": "To show that you are paying attention, please select 'Somewhat agree' for this item.",
                    "type": "likert7",
                    "attention_check": True,
                    "correct_answer": 4  # Index of "Somewhat agree" (0-indexed)
                }
            ]
        },
        {
            "id": "S2",
            "title": "Perceived Learning",
            "instructions": "Compared to before this activity, how much did this activity increase your understanding of...",
            "scale_type": "learning",
            "questions": [
                {
                    "id": "pl_conversations",
                    "number": "Q10",
                    "text": "...how autistic people may experience everyday conversations (e.g., what conversations can feel like in the moment).",
                    "type": "likert7_learning"
                },
                {
                    "id": "pl_routine",
                    "number": "Q11",
                    "text": "...why unexpected routine changes can be difficult for some autistic people.",
                    "type": "likert7_learning"
                },
                {
                    "id": "pl_sensory",
                    "number": "Q12",
                    "text": "...how sensory factors (e.g., noise, smell, texture, lighting) can contribute to distress for some autistic people.",
                    "type": "likert7_learning"
                },
                {
                    "id": "pl_respond",
                    "number": "Q13",
                    "text": "...how to respond in ways that reduce overwhelm (e.g., offering options, adjusting the environment, being clear and direct).",
                    "type": "likert7_learning"
                },
                {
                    "id": "pl_mutual",
                    "number": "Q14",
                    "text": "...that misunderstandings between autistic and non-autistic people can be mutual, not only a deficit on one side.",
                    "type": "likert7_learning"
                }
            ]
        },
        {
            "id": "S3",
            "title": "Behavioral Intentions",
            "instructions": "The next questions ask about future interactions with autistic people or others who might have similar sensory or routine-related needs. Even if you do not currently know any autistic people, please answer based on what you would try to do in situations like the ones you practiced here.",
            "scale_type": "likelihood",
            "questions": [
                {
                    "id": "bi_checkin",
                    "number": "Q15",
                    "text": "In future interactions, I intend to explicitly check how the other person is feeling (e.g., 'How are you doing right now?').",
                    "type": "likert7_likelihood"
                },
                {
                    "id": "bi_accommodate",
                    "number": "Q16",
                    "text": "If someone seems overwhelmed by noise or an unexpected change, I will try to offer options or accommodations that reduce overwhelm (e.g., quieter space, break, clearer choices).",
                    "type": "likert7_likelihood"
                },
                {
                    "id": "bi_apply",
                    "number": "Q17",
                    "text": "I intend to use the communication strategies I practiced here in real-life situations.",
                    "type": "likert7_likelihood"
                }
            ]
        },
        {
            "id": "S4",
            "title": "Barriers to Using These Strategies",
            "questions": [
                {
                    "id": "barrier_forget",
                    "number": "Q18",
                    "text": "Even if I want to use these strategies, I expect I'll forget or find it hard to apply them when I'm stressed or rushed.",
                    "type": "likert7"
                },
                {
                    "id": "barrier_awkward",
                    "number": "Q19",
                    "text": "Using these communication approaches might feel awkward or unnatural for me at first.",
                    "type": "likert7"
                }
            ]
        },
        {
            "id": "S5",
            "title": "System Usability & Satisfaction",
            "questions": [
                {
                    "id": "usability_easy",
                    "number": "Q20",
                    "text": "I thought the system was easy to use.",
                    "type": "likert7"
                },
                {
                    "id": "usability_integrated",
                    "number": "Q21",
                    "text": "I found the various functions in this system were well integrated.",
                    "type": "likert7"
                },
                {
                    "id": "usability_recommend",
                    "number": "Q22",
                    "text": "I would recommend this system to others who want to learn how to communicate better with autistic people.",
                    "type": "likert7"
                }
            ]
        },
        {
            "id": "S6",
            "title": "Reflections",
            "questions": [
                {
                    "id": "reflection_learned",
                    "number": "Q23",
                    "text": "What is one important thing you learned about communication from this activity? If possible, please give a specific example of something you might say or do differently in real life.",
                    "type": "textarea"
                },
                {
                    "id": "reflection_suggestions",
                    "number": "Q24",
                    "text": "What suggestions do you have to make this system better? (For example, what would you add, remove, or change to improve the experience?)",
                    "type": "textarea"
                }
            ]
        }
    ]
}

# NeuroWise-only post-survey sections
POST_SURVEY_NEUROWISE_ONLY: Dict[str, Any] = {
    "sections": [
        {
            "id": "S5_NW",
            "title": "System Feedback",
            "questions": [
                {
                    "id": "usability_overwhelmed",
                    "number": "Q22",
                    "text": "I felt overwhelmed by the extra feedback (Stress Bar, Interpreter, Coach).",
                    "type": "likert7"
                }
            ]
        },
        {
            "id": "S8",
            "title": "Feature Usage & Helpfulness",
            "instructions": "The following questions are about the specific features you used during the conversation.",
            "questions": [
                {
                    "id": "usage_stressbar",
                    "number": "Q26",
                    "text": "During the conversation, I frequently paid attention to the Stress Bar.",
                    "type": "likert7_learning",
                    "scale_label": "Usage: 1 = Not at all, 7 = A great deal"
                },
                {
                    "id": "usage_interpreter",
                    "number": "Q27",
                    "text": "I read the Interpreter's explanations about the autistic partner's perspective.",
                    "type": "likert7_learning"
                },
                {
                    "id": "usage_coach",
                    "number": "Q28",
                    "text": "I adjusted my responses based on the Coach's suggestions.",
                    "type": "likert7_learning"
                },
                {
                    "id": "helpful_stressbar",
                    "number": "Q29",
                    "text": "The Stress Bar helped me notice when I might be overwhelming or invalidating the autistic partner.",
                    "type": "likert7"
                },
                {
                    "id": "helpful_interpreter",
                    "number": "Q30",
                    "text": "The Interpreter's explanations made it easier to understand the autistic partner's perspective.",
                    "type": "likert7"
                },
                {
                    "id": "helpful_coach",
                    "number": "Q31",
                    "text": "The Coach's suggestions were relevant and appropriate for the situation.",
                    "type": "likert7"
                },
                {
                    "id": "helpful_overall",
                    "number": "Q32",
                    "text": "Overall, NeuroWise was helpful in supporting me to communicate more effectively in this conversation.",
                    "type": "likert7"
                }
            ]
        },
        {
            "id": "S9",
            "title": "NeuroWise vs. Generic Chatbot",
            "questions": [
                {
                    "id": "compare_chatbot",
                    "number": "Q33",
                    "text": "Compared to a generic AI chatbot (e.g., ChatGPT), NeuroWise is more helpful for practicing how to communicate with an autistic person.",
                    "type": "likert7"
                },
                {
                    "id": "compare_reason",
                    "number": "Q34",
                    "text": "Why do you feel this way? If possible, please give specific examples (e.g., a moment where the Stress Bar / Interpreter / Coach changed what you said or helped you understand the partner).",
                    "type": "textarea"
                }
            ]
        }
    ]
}


def calculate_ca_score(responses: Dict[str, int], prefix: str = "") -> float:
    """
    Calculate Communication Attitudes score from responses.

    Args:
        responses: Dict of question_id -> Likert response (1-7)
        prefix: Prefix for question IDs (empty for pre, "_post" for post)

    Returns:
        Mean score after reverse-scoring items Q8 and Q9
    """
    items = [
        f"ca_effort{prefix}",
        f"ca_flexibility{prefix}",
        f"ca_adjust{prefix}",
        f"ca_check{prefix}",
        f"ca_identify{prefix}",
        f"ca_explicit{prefix}",
        f"ca_deficit{prefix}",  # Reverse scored
        f"ca_intentions{prefix}"  # Reverse scored
    ]

    scores = []
    for item in items:
        if item in responses:
            score = responses[item]
            # Reverse score the deficit and intentions items
            if "deficit" in item or "intentions" in item:
                score = 8 - score  # Reverse 1-7 scale
            scores.append(score)

    return sum(scores) / len(scores) if scores else 0.0


def calculate_perceived_learning_score(responses: Dict[str, int]) -> float:
    """
    Calculate Perceived Learning score from post-survey responses.

    Args:
        responses: Dict of question_id -> Likert response (1-7)

    Returns:
        Mean score across all perceived learning items
    """
    items = [
        "pl_conversations",
        "pl_routine",
        "pl_sensory",
        "pl_respond",
        "pl_mutual"
    ]

    scores = [responses[item] for item in items if item in responses]
    return sum(scores) / len(scores) if scores else 0.0


def calculate_behavioral_intentions_score(responses: Dict[str, int]) -> float:
    """
    Calculate Behavioral Intentions score from post-survey responses.

    Args:
        responses: Dict of question_id -> Likert response (1-7)

    Returns:
        Mean score across all behavioral intention items
    """
    items = [
        "bi_checkin",
        "bi_accommodate",
        "bi_apply"
    ]

    scores = [responses[item] for item in items if item in responses]
    return sum(scores) / len(scores) if scores else 0.0


def check_attention(responses: Dict[str, int], question_id: str, expected: int) -> bool:
    """
    Check if attention check question was answered correctly.

    Args:
        responses: Dict of question_id -> Likert response (0-indexed)
        question_id: The attention check question ID
        expected: The expected answer index (0-indexed)

    Returns:
        True if answered correctly, False otherwise
    """
    return responses.get(question_id) == expected
