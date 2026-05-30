"""
Configuration for NeuroWise Study Apps
"""
import os
try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

if load_dotenv is not None:
    load_dotenv()

# Model configuration
MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")  # Default model, configurable via env
TEMPERATURE = 0.7
MAX_TOKENS = 300

# Conversation settings
MIN_TURNS_FOR_VALID_SESSION = 2

def get_openai_client():
    """Get configured OpenAI client."""
    if OpenAI is None:
        raise ImportError("Install the OpenAI package with `pip install -r requirements.txt`.")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable not set. Create a .env file with your API key.")
    return OpenAI(api_key=api_key)
