"""
Generative AI Assistant - Main Application

This script provides a command-line interface to interact with different
AI assistant modes: Chatbot, Document Understanding, Coding Assistant, and Automation.
"""
from typing import Optional, Dict, Tuple
import textwrap
import time

from llm_client import generate_response
from prompts import (
    chatbot_prompt,
    document_prompt,
    code_prompt,
    automation_prompt
)
from config import TEMPERATURE as DEFAULT_TEMPERATURE

def display_menu() -> None:
    """Display the main menu options to the user."""
    print("\n" + "=" * 40)
    print("  Generative AI Assistant")
    print("=" * 40)
    print("1. Chatbot")
    print("2. Document Understanding")
    print("3. Coding Assistant")
    print("4. Automation")
    print("0. Exit")
    print("=" * 40)

def get_user_choice() -> Optional[int]:
    """
    Get and validate user's menu choice.
    
    Returns:
        Optional[int]: The user's choice as an integer, or None if invalid
    """
    try:
        choice = input("\nSelect a mode (0-4): ").strip()
        if not choice.isdigit():
            print("Error: Please enter a number.")
            return None
            
        choice_num = int(choice)
        if 0 <= choice_num <= 4:
            return choice_num
            
        print("Error: Please enter a number between 0 and 4.")
        return None
        
    except (ValueError, KeyboardInterrupt):
        return None

def get_prompt_for_mode(mode: str) -> str:
    """
    Get the appropriate system prompt for the selected mode.
    
    Args:
        mode: The selected mode
        
    Returns:
        str: System prompt for the mode
    """
    prompt_map = {
        "Chatbot": chatbot_prompt(),
        "Document Understanding": document_prompt(),
        "Coding Assistant": code_prompt(),
        "Automation": automation_prompt()
    }
    return prompt_map.get(mode, chatbot_prompt())

def display_response(response: str) -> None:
    """Display the AI response in a formatted way."""
    print("\n" + "=" * 60)
    print("🤖 AI RESPONSE")
    print("-" * 60)
    
    # Split response into lines and print with word wrap
    for line in response.split('\n'):
        # Handle code blocks differently
        if line.strip().startswith('```'):
            print(line)
        else:
            # Wrap text to 80 characters, preserving existing newlines
            wrapped_lines = textwrap.wrap(line, width=80) if line.strip() else ['']
            for wrapped_line in wrapped_lines:
                print(wrapped_line)
    
    print("=" * 60 + "\n")

def get_generation_parameters() -> dict:
    """
    Prompt user for all generation parameters.
    
    Returns:
        dict: Dictionary containing all generation parameters
    """
    params = {}
    
    # Temperature
    while True:
        try:
            temp = input("\nEnter temperature (0.1-1.0, controls randomness, default 0.7): ").strip()
            if not temp:
                params['temperature'] = 0.7
                break
            temp = float(temp)
            if 0.1 <= temp <= 1.0:
                params['temperature'] = temp
                break
            print("Please enter a value between 0.1 and 1.0")
        except ValueError:
            print("Please enter a valid number")
    
    # Top P
    while True:
        try:
            top_p = input("Enter top_p (0.0-1.0, nucleus sampling, default 0.9): ").strip()
            if not top_p:
                params['top_p'] = 0.9
                break
            top_p = float(top_p)
            if 0.0 <= top_p <= 1.0:
                params['top_p'] = top_p
                break
            print("Please enter a value between 0.0 and 1.0")
        except ValueError:
            print("Please enter a valid number")
    
    # Top K
    while True:
        try:
            top_k = input("Enter top_k (1-100, limits token selection, default 40): ").strip()
            if not top_k:
                params['top_k'] = 40
                break
            top_k = int(top_k)
            if 1 <= top_k <= 100:
                params['top_k'] = top_k
                break
            print("Please enter a value between 1 and 100")
        except ValueError:
            print("Please enter a valid integer")
    
    # Frequency Penalty
    while True:
        try:
            freq_penalty = input("Enter frequency penalty (-2.0 to 2.0, reduces repetition, default 0.0): ").strip()
            if not freq_penalty:
                params['frequency_penalty'] = 0.0
                break
            freq_penalty = float(freq_penalty)
            if -2.0 <= freq_penalty <= 2.0:
                params['frequency_penalty'] = freq_penalty
                break
            print("Please enter a value between -2.0 and 2.0")
        except ValueError:
            print("Please enter a valid number")
    
    # Max Tokens
    while True:
        try:
            max_tokens = input("Enter max tokens (1-2048, response length, default 1000): ").strip()
            if not max_tokens:
                params['max_tokens'] = 1000
                break
            max_tokens = int(max_tokens)
            if 1 <= max_tokens <= 2048:
                params['max_tokens'] = max_tokens
                break
            print("Please enter a value between 1 and 2048")
        except ValueError:
            print("Please enter a valid integer")
    
    return params

def get_user_input(mode: str) -> Tuple[Optional[str], Optional[Dict]]:
    """
    Get input from user based on the selected mode and generation parameters.
    
    Args:
        mode: The selected mode (Chatbot, Document, etc.)
        
    Returns:
        tuple[Optional[str], Optional[dict]]: 
            - User's input or None if cancelled
            - Dictionary of generation parameters
    """
    try:
        print("\n" + "=" * 60)
        print(f"MODE: {mode.upper()}")
        print("-" * 60)
        
        # Get generation parameters first
        print("\n=== GENERATION PARAMETERS ===")
        params = get_generation_parameters()
        
        print("\n=== YOUR MESSAGE ===")
        
        # Special handling for Chatbot mode
        if mode == "Chatbot":
            print("\nChoose response type:")
            print("1. Classification (get a quick category or label)")
            print("2. Explanation (get a detailed response)")
            
            while True:
                choice = input("\nEnter your choice (1-2, default 2): ").strip()
                
                # Set default to explanation if no input
                if not choice:
                    choice = "2"
                    print("  → Using default: Explanation mode")
                
                if choice in ["1", "2"]:
                    response_type = "classification" if choice == "1" else "explanation"
                    print(f"\n{'='*60}")
                    print(f"RESPONSE TYPE: {response_type.upper()}")
                    print("=" * 60)
                    break
                    
                print("⚠️  Please enter 1 or 2")
                
            print("Enter your message below (press Enter twice to send):")
            print("-" * 60)
            
        else:
            # For other modes, just show the prompt
            print("Enter your input below (press Enter twice to send):")
            print("-" * 60)
        
        # Get multi-line input (allows for more complex queries)
        lines = []
        while True:
            try:
                line = input()
                if not line and lines:  # End input on empty line if we have content
                    if len(lines) > 0 and not lines[-1]:  # Two empty lines in a row
                        lines.pop()  # Remove the last empty line
                        break
                lines.append(line)
            except (EOFError, KeyboardInterrupt):
                return None, None
        
        user_input = '\n'.join(lines).strip()
        if not user_input:
            print("No input provided. Cancelling...")
            return None, None
            
        # For Chatbot mode, prepend the response type
        if mode == "Chatbot":
            user_input = f"{response_type}|||{user_input}"
            
        return user_input, params
        
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        return None, None

def main() -> None:
    """Main application loop."""
    while True:
        display_menu()
        choice = get_user_choice()
        
        if choice is None:
            continue
            
        if choice == 0:
            print("\nThank you for using the Generative AI Assistant. Goodbye!")
            break
        
        # Map choices to their corresponding modes
        modes = {
            1: "Chatbot",
            2: "Document Understanding",
            3: "Coding Assistant",
            4: "Automation"
        }
        
        selected_mode = modes[choice]
        print(f"\nYou selected: {selected_mode}")
        
        # Get user input and generation parameters
        result = get_user_input(selected_mode)
        if result is None or result[0] is None:
            input("\nPress Enter to return to the main menu...")
            continue
            
        user_input, gen_params = result
        
        # Get the appropriate system prompt for the mode
        system_prompt = get_prompt_for_mode(selected_mode)
        
        # Display processing information
        print("\n" + "=" * 60)
        print("🧠 GENERATING RESPONSE")
        print("=" * 60)
        print(f"Mode: {selected_mode}")
        print(f"Temperature: {gen_params.get('temperature', 0.7):.1f} (0.1 = precise, 1.0 = creative)")
        print(f"Max Tokens: {gen_params.get('max_tokens', 1000)}")
        print("=" * 60 + "\n")
        
        try:
            start_time = time.time()
            
            # Generate the response with all parameters
            response, metadata, conversation = generate_response(
                system_prompt=system_prompt,
                user_prompt=user_input,
                **gen_params
            )
            processing_time = time.time() - start_time
            
            # Display the response
            if response:
                display_response(response)
                print(f"⏱️  Generated in {processing_time:.1f} seconds")
                if metadata and 'tokens' in metadata:
                    print(f"📊 Tokens: {metadata['tokens'].get('prompt', '?')} prompt, "
                          f"{metadata['tokens'].get('completion', '?')} completion, "
                          f"{metadata['tokens'].get('total', '?')} total")
            
        except Exception as e:
            print("\n" + "!" * 60)
            print("❌ Error generating response:")
            print(f"   {str(e)}")
            print("!" * 60)
        
        input("\nPress Enter to return to the main menu...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user. Exiting...")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
