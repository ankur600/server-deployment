#!/usr/bin/env python3
"""
Example usage of the prompt middleware.
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from middleware import processPrompt

def main():
    """Example of using the middleware."""
    if len(sys.argv) > 1:
        user_prompt = ' '.join(sys.argv[1:])
    else:
        user_prompt = input("Enter your prompt: ")
    
    print("\n" + "="*60)
    print("MIDDLEWARE: Intercepting prompt")
    print("="*60)
    print(f"Original prompt: {user_prompt}\n")
    
    # Process through middleware (sends to server and waits for approval)
    approved_prompt = processPrompt(user_prompt, wait_for_approval=True)
    
    print("\n" + "="*60)
    print("MIDDLEWARE: Prompt approved")
    print("="*60)
    print(f"Approved prompt: {approved_prompt}\n")
    
    # Here you would normally process the prompt
    print("(In a real system, this is where the prompt would be processed)")

if __name__ == '__main__':
    main()

