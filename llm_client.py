"""
LLM Client for interacting with Google's Gemini API.
Handles secure API key management and provides a simple interface for text generation.
"""
import os
import json
from typing import Optional, Dict, List, Union, Tuple
from dataclasses import dataclass, asdict
import google.generativeai as genai
from dotenv import load_dotenv

from config import (
    MODELS, MODEL_NAME, TEMPERATURE, TOP_P, TOP_K, 
    FREQUENCY_PENALTY, PRESENCE_PENALTY, MAX_TOKENS,
    MAX_CONTEXT_LENGTH, estimate_tokens, SYSTEM_MESSAGE
)

# Load environment variables from .env file
load_dotenv()

# Configure the API key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY environment variable not set")
genai.configure(api_key=api_key)

@dataclass
class GenerationConfig:
    """Configuration for text generation parameters."""
    temperature: float = TEMPERATURE
    top_p: float = TOP_P
    top_k: int = TOP_K
    max_output_tokens: int = MAX_TOKENS
    stop_sequences: List[str] = None

@dataclass
class Message:
    """A message in the conversation."""
    role: str  # 'user', 'assistant', or 'system'
    content: str
    tokens: int = 0

    def __post_init__(self):
        self.tokens = estimate_tokens(self.content)

class Conversation:
    """Manages conversation history and context."""
    def __init__(self, system_prompt: str = None, max_tokens: int = MAX_CONTEXT_LENGTH):
        self.messages: List[Message] = []
        self.max_tokens = max_tokens
        self.current_tokens = 0
        
        if system_prompt:
            self.add_message('system', system_prompt)
    
    def add_message(self, role: str, content: str) -> None:
        """Add a message to the conversation."""
        message = Message(role, content)
        self.messages.append(message)
        self.current_tokens += message.tokens
        self._trim_context()
    
    def _trim_context(self) -> None:
        """Trim the conversation history if it exceeds the maximum token limit."""
        while (self.current_tokens > self.max_tokens and len(self.messages) > 1):
            removed = self.messages.pop(0)
            self.current_tokens -= removed.tokens
    
    def get_messages(self) -> List[Dict[str, str]]:
        """Get messages in the format expected by the API."""
        formatted_messages = []
        for msg in self.messages:
            # Convert 'assistant' role to 'model' for Gemini API
            role = 'model' if msg.role == 'assistant' else 'user'
            formatted_messages.append({
                'role': role,
                'parts': [msg.content]
            })
        return formatted_messages
    
    def get_conversation_history(self) -> List[Message]:
        """Get the full conversation history."""
        return self.messages.copy()
    
    def get_token_count(self) -> int:
        """Get the current token count of the conversation."""
        return self.current_tokens

def generate_response(
    system_prompt: str,
    user_prompt: str,
    temperature: float = TEMPERATURE,
    top_p: float = TOP_P,
    top_k: int = TOP_K,
    frequency_penalty: float = FREQUENCY_PENALTY,
    presence_penalty: float = PRESENCE_PENALTY,
    max_tokens: int = MAX_TOKENS,
    model_name: str = MODEL_NAME,
    conversation: Conversation = None,
    **kwargs
) -> Tuple[Optional[str], Optional[Dict], Optional[Conversation]]:
    """
    Generate a response from Google's Gemini model with advanced parameters.
    
    Args:
        system_prompt: The system prompt to set the assistant's behavior
        user_prompt: The user's input/message
        temperature: Controls randomness (0.0 to 1.0)
        top_p: Nucleus sampling parameter (0.0 to 1.0)
        top_k: Number of highest probability tokens to consider (0-100)
        frequency_penalty: Penalize new tokens based on frequency (-2.0 to 2.0)
        presence_penalty: Penalize new tokens based on presence (-2.0 to 2.0)
        max_tokens: Maximum number of tokens to generate
        model_name: Name of the model to use
        conversation: Optional Conversation object for managing context
        **kwargs: Additional model-specific parameters
        
    Returns:
        Tuple of (response_text, metadata, updated_conversation)
    """
    # Validate parameters
    temperature = min(max(temperature, 0.0), 1.0)
    top_p = min(max(top_p, 0.0), 1.0)
    top_k = min(max(top_k, 1), 100)
    frequency_penalty = min(max(frequency_penalty, -2.0), 2.0)
    presence_penalty = min(max(presence_penalty, -2.0), 2.0)
    
    # Initialize or update conversation
    if conversation is None:
        conversation = Conversation()
    
    # Add system prompt as the first message if it's a new conversation
    if not conversation.get_conversation_history() and system_prompt:
        conversation.add_message('system', system_prompt)
    
    # Add user message to conversation
    conversation.add_message('user', user_prompt)
    
    # Prepare generation config
    generation_config = {
        'temperature': temperature,
        'top_p': top_p,
        'top_k': top_k,
        'max_output_tokens': min(max_tokens, 2048),  # API limit
        **kwargs
    }
    
    # Prepare metadata
    metadata = {
        'model': model_name,
        'tokens': {
            'prompt': conversation.get_token_count(),
            'max_tokens': max_tokens,
            'estimated_completion_tokens': min(
                max_tokens,
                MODELS.get(model_name.split('/')[-1].split('-')[0], {}).get('max_tokens', 2048) - conversation.get_token_count()
            )
        },
        'parameters': {
            'temperature': temperature,
            'top_p': top_p,
            'top_k': top_k,
            'frequency_penalty': frequency_penalty,
            'presence_penalty': presence_penalty
        }
    }
    
    try:
        # Create the model instance
        model = genai.GenerativeModel(
            model_name=model_name,
            generation_config=generation_config,
            system_instruction=system_prompt if not conversation.get_conversation_history() else None
        )
        
        # Generate the response
        # Filter out system messages as they should be passed as system_instruction
        messages = [
            msg for msg in conversation.get_messages() 
            if msg['role'] != 'system'
        ]
        response = model.generate_content(messages)
        
        # Extract the response text with better error handling
        response_text = None
        try:
            # Try to get response text using the standard method
            if hasattr(response, 'text') and response.text:
                response_text = response.text
            elif hasattr(response, 'candidates') and response.candidates:
                # Check if we have a valid candidate with parts
                candidate = response.candidates[0]
                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    if candidate.content.parts and hasattr(candidate.content.parts[0], 'text'):
                        response_text = candidate.content.parts[0].text
            
            # If we still don't have text but the response has a finish_reason
            if not response_text and hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'finish_reason'):
                    if candidate.finish_reason == 2:  # MAX_TOKENS
                        response_text = "[Response was truncated due to token limit]"
                    elif candidate.finish_reason == 1:  # STOP
                        response_text = "[Response completed]"
                    else:
                        response_text = f"[Response ended with status: {candidate.finish_reason}]"
            
            # If we still don't have text, provide a fallback
            if not response_text:
                response_text = "[No valid response was generated. The response may be too short or incomplete.]"
            
            # Update conversation with assistant's response
            conversation.add_message('assistant', response_text)
            metadata['tokens']['completion'] = estimate_tokens(response_text)
            metadata['tokens']['total'] = conversation.get_token_count()
            
            return response_text, metadata, conversation
            
        except Exception as e:
            # If we get any error while processing the response
            error_msg = f"[Error processing response: {str(e)}]"
            conversation.add_message('assistant', error_msg)
            return error_msg, metadata, conversation
        
    except Exception as e:
        error_info = {
            'error': str(e),
            'type': type(e).__name__,
            'details': getattr(e, 'details', None)
        }
        print(f"Error generating response: {error_info}")
        return None, {'error': error_info}, conversation
