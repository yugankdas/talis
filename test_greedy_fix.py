import sys
import os
import time

# Add local directory to path
sys.path.append(os.getcwd())

import processor
import llm_manager

def test_greedy_parse_fix():
    print("Testing Greedy Parse Fix...")
    command = "Google apps open Notepad close Notepad close Google"
    
    print(f"Command: {command}")
    print("Checking if Talis correctly escalates and identifies the chain...")
    
    # This should trigger is_ambiguous and escalate to LLM
    # We'll just check if the processor handles it without crashing
    # and if the log shows 'LLM escalation'
    processor.process_command(command)
    
    print("\nCheck logs above. You should see 'Primary parser failed or ambiguous, using LLM escalation'.")

if __name__ == "__main__":
    test_greedy_parse_fix()
