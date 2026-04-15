import sys
import os

# Add local directory to path
sys.path.append(os.getcwd())

import parser
import llm_manager
from processor import execute_command

def test_chain_parsing():
    print("Testing Multi-Action Parsing...")
    
    test_cases = [
        "Open edge, then search for news",
        "Open notepad; wait 2 seconds; type Hello",
        "Take a screenshot followed by volume up",
        "Open calc and wait 1 second and close calc"
    ]
    
    for case in test_cases:
        print(f"\nCommand: {case}")
        parsed = parser.parse_command(case)
        if isinstance(parsed, list):
            print(f"  PASS: {len(parsed)} steps detected.")
            for i, step in enumerate(parsed, 1):
                print(f"    Step {i}: {step['intent']}")
        else:
            print(f"  FAIL: Only 1 step detected: {parsed.get('intent') if parsed else 'None'}")

def test_llm_chaining():
    print("\nTesting LLM Chaining Fallback...")
    # This will actually call the API, so we use it sparingly
    command = "Open edge, search for lofi on youtube, and then tell me what time it is"
    print(f"Command: {command}")
    parsed = llm_manager.parse_with_llm(command)
    if isinstance(parsed, list):
        print(f"  PASS: LLM returned list of {len(parsed)} intents.")
        for i, step in enumerate(parsed, 1):
             print(f"    Step {i}: {step['intent']}")
    else:
        print(f"  FAIL: LLM returned single object: {parsed.get('intent') if parsed else 'None'}")

if __name__ == "__main__":
    test_chain_parsing()
    # Uncomment to test actual LLM
    # test_llm_chaining()
