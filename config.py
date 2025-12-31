"""
Configuration settings for the Generative AI Assistant.

This module contains configuration parameters for the LLM client.
Environment variables should be used for sensitive information like API keys.
"""

# Available models and their configurations
MODELS = {
    "gemini-flash": {
        "name": "models/gemini-flash-latest",
        "max_tokens": 8192,
        "supports_system_prompt": True
    },
    "gemini-pro": {
        "name": "models/gemini-1.5-pro-latest",
        "max_tokens": 8192,
        "supports_system_prompt": True
    }
}

# Default model configuration
DEFAULT_MODEL = "gemini-flash"
MODEL_NAME = MODELS[DEFAULT_MODEL]["name"]

# Generation parameters
TEMPERATURE = 0.7  # 0.0 to 1.0 (deterministic to creative)
TOP_P = 0.9        # 0.0 to 1.0 (nucleus sampling)
TOP_K = 40         # 0-100 (number of highest probability tokens to consider)
FREQUENCY_PENALTY = 0.0  # -2.0 to 2.0 (positive values reduce repetition)
PRESENCE_PENALTY = 0.0   # -2.0 to 2.0 (positive values reduce topic repetition)
MAX_TOKENS = 1000        # Maximum tokens to generate

# Context management
MAX_CONTEXT_LENGTH = 8192  # Maximum context length in tokens
SYSTEM_MESSAGE = """You are a helpful AI assistant. Provide clear and concise responses.
If you don't know the answer, say you don't know rather than making something up."""

# Token estimation (approximate)
AVERAGE_CHARS_PER_TOKEN = 4  # Rough estimate for English text

def estimate_tokens(text: str) -> int:
    """Estimate the number of tokens in the given text."""
    return max(1, len(text) // AVERAGE_CHARS_PER_TOKEN)
