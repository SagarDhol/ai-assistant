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
    automation_prompt,
    tokens_embeddings_prompt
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
    print("5. Tokens & Embeddings Demo")
    print("0. Exit")
    print("=" * 40)

def get_user_choice() -> Optional[int]:
    """
    Get and validate user's menu choice.
    
    Returns:
        Optional[int]: The user's choice as an integer, or None if invalid
    """
    try:
        choice = input("\nSelect a mode (0-5): ").strip()
        if not choice.isdigit():
            print("Error: Please enter a number.")
            return None
            
        choice_num = int(choice)
        if 0 <= choice_num <= 5:
            return choice_num
            
        print("Error: Please enter a number between 0 and 5.")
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
    mode_prompts = {
        "chatbot": chatbot_prompt(),
        "document": document_prompt(),
        "code": code_prompt(),
        "automation": automation_prompt(),
        "tokens_embeddings": tokens_embeddings_prompt()
    }
    return mode_prompts.get(mode, chatbot_prompt())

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
        if mode == "chatbot":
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
        if mode == "chatbot":
            user_input = f"{response_type}|||{user_input}"
            
        return user_input, params
        
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        return None, None

def demonstrate_tokens_embeddings(text: str) -> None:
    """
    Demonstrate tokenization and embeddings for the given text.
    
    Args:
        text: The text to analyze
    """
    print("\n" + "=" * 60)
    print("  Tokens & Embeddings Analysis")
    print("=" * 60)
    
    # Tokenization demonstration
    print("\n1. Tokenization:")
    print("   - Input text:", repr(text)[:100] + ("..." if len(text) > 100 else ""))
    
    # Simple whitespace tokenization
    tokens = text.split()
    print(f"\n   - Number of tokens (whitespace split): {len(tokens)}")
    print(f"   - First 5 tokens: {tokens[:5]}")
    
    # Character-level tokenization
    chars = list(text)
    print(f"\n   - Number of characters: {len(chars)}")
    print(f"   - First 10 characters: {chars[:10]}")
    
    # Word-level tokenization (approximate)
    import re
    words = re.findall(r'\b\w+\b', text.lower())
    unique_words = sorted(list(set(words)))
    print(f"\n   - Number of words (approx): {len(words)}")
    print(f"   - Unique words: {len(unique_words)}")
    
    # Create a simple vocabulary mapping (word -> id)
    vocab = {word: idx for idx, word in enumerate(unique_words, 1)}  # Start IDs from 1
    
    # Show token IDs for the first few words
    print("\n2. Token IDs (Simple Vocabulary):")
    print("   - Vocabulary size:", len(vocab))
    print("   - Word to ID mapping (first 5 words):")
    for word in unique_words[:5]:
        print(f"     '{word}': {vocab[word]}")
    
    # Convert words to token IDs
    token_ids = [vocab[word] for word in words]
    print(f"\n   - First 10 token IDs: {token_ids[:10]}")
    
    # N-grams demonstration
    print("\n3. N-grams (n=2,3):")
    n = 2
    ngrams_2 = [' '.join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]
    print(f"   - Bigrams (n=2): {ngrams_2[:5]}...")
    
    n = 3
    ngrams_3 = [' '.join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]
    print(f"   - Trigrams (n=3): {ngrams_3[:3]}...")
    
    # Basic embeddings explanation (conceptual)
    print("\n4. Numerical Vectors (Embeddings):")
    print("   - Words can be represented as vectors in a high-dimensional space")
    print("   - Similar words are closer together in this space")
    print("   - Example dimensions might capture meaning, tense, plurality, etc.")
    
    # Create a simple one-hot encoding for demonstration
    print("\n5. One-Hot Encoding Example:")
    print("   - Each word is represented by a vector of 0s and a single 1")
    print("   - Vector length = vocabulary size")
    
    # Show one-hot encoding for first few words
    print("\n   - One-hot vectors (first 3 words):")
    for i, word in enumerate(unique_words[:3]):
        vec = [0] * len(vocab)
        vec[i] = 1
        print(f"     '{word}': {vec[:10]}{'...' if len(vec) > 10 else ''}")
    
    # Simple word frequency vector (basic form of embedding)
    print("\n6. Simple Word Frequency Vector (Bag of Words):")
    word_freq = {}
    for word in words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Create frequency vector
    freq_vector = [word_freq.get(word, 0) for word in unique_words]
    
    print("   - Vocabulary (first 5 words):", unique_words[:5])
    print("   - Frequency vector (first 10 dimensions):", freq_vector[:10])
    
    # Show word similarities (conceptual)
    print("\n7. Word Similarities (Conceptual):")
    print("   - In real embeddings, similar words have similar vectors")
    print("   - Example (using cosine similarity):")
    print("     'king' - 'man' + 'woman' ≈ 'queen'")
    print("     'Paris' - 'France' + 'Italy' ≈ 'Rome'")
    
    print("\nNote: Real-world systems use more sophisticated techniques:")
    print("- Word2Vec: Captures word relationships in vector space")
    print("- GloVe: Global Vectors for word representation")
    print("- BERT: Contextual embeddings based on transformer architecture")
    print("=" * 60 + "\n")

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
            1: "chatbot",
            2: "document",
            3: "code",
            4: "automation",
            5: "tokens_embeddings"
        }
        
        selected_mode = modes[choice]
        print(f"\nYou selected: {selected_mode}")
        
        # Handle tokens & embeddings demo separately
        if selected_mode == "tokens_embeddings":
            user_input, _ = get_user_input(selected_mode)
            if user_input is not None:
                demonstrate_tokens_embeddings(user_input)
            continue
        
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
