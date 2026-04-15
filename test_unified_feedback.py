import sys
import os
import time

# Add local directory to path
sys.path.append(os.getcwd())

import processor
import llm_manager

def test_unified_feedback():
    print("Testing Unified Feedback Aggregation...")
    
    # Mock some parsed commands: Wait 1s, Volume Up, Show Notes
    chain = [
        {"intent": "wait", "seconds": 1},
        {"intent": "volume_up"},
        {"intent": "show_notes"}
    ]
    
    print(f"Simulating Chain: {[c['intent'] for c in chain]}")
    
    # We should see Step 1/3, Step 2/3, Step 3/3 in logs
    # And then a single call to generate_chain_feedback
    res = processor.execute_command(chain)
    
    print("\nCheck logs above to ensure individual speak calls were suppressed.")
    print("The final 'speak' should have been the summary.")

if __name__ == "__main__":
    test_unified_feedback()
