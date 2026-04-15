import sys
from unittest.mock import MagicMock, patch
from datetime import datetime

# Mock external modules
sys.modules["pyautogui"] = MagicMock()
sys.modules["pyperclip"] = MagicMock()
sys.modules["win32com"] = MagicMock()
sys.modules["win32com.client"] = MagicMock()
sys.modules["requests"] = MagicMock()

import processor
import llm_manager
import json
import config

# Mock speech and managers
processor.speak = MagicMock()
processor.automation_manager = MagicMock()
processor.browser_manager = MagicMock()
processor.system_manager = MagicMock()

def test_jarvis():
    print("Testing J.A.R.V.I.S. Persona & Advanced Logic...")
    
    # 1. Test General Knowledge (Chat Intent)
    print("  Testing general knowledge (chat intent)...")
    chat_response = json.dumps({
        "intent": "chat", 
        "message": "The universe is approximately 13.8 billion years old, Sir. It began with the Big Bang and has been expanding ever since."
    })
    
    with patch("llm_manager.call_groq") as mock_groq:
        mock_groq.return_value = chat_response
        processor.process_command("Tell me about the universe")
        
        processor.speak.assert_called_with("The universe is approximately 13.8 billion years old, Sir. It began with the Big Bang and has been expanding ever since.")
        print("  PASS: Chat intent handles general knowledge in persona.")

    # 2. Test Multi-Paragraph Response
    print("  Testing paragraph support...")
    long_response = json.dumps({
        "intent": "chat",
        "message": "Paragraph 1: Details about quantum physics.\n\nParagraph 2: More details.\n\nParagraph 3: Conclusion, Sir."
    })
    
    with patch("llm_manager.call_groq") as mock_groq:
        mock_groq.return_value = long_response
        processor.process_command("Explain quantum physics in detail")
        
        last_speak = processor.speak.call_args[0][0]
        if "\n\n" in last_speak and "Sir" in last_speak:
            print("  PASS: Multi-paragraph persona response received.")
        else:
            print(f"  FAIL: Expected paragraphs, got: {last_speak}")

    # 3. Test Session Context (Time/Date)
    print("  Testing session context (time/date)...")
    # Verify the prompt includes the current time/date
    prompt = llm_manager.get_parser_prompt()
    current_date = datetime.now().strftime("%A, %B %d, %Y")
    if current_date in prompt and "Sir" in prompt:
        print(f"  PASS: Context injected into prompt: {current_date}")
    else:
        print("  FAIL: Context missing from prompt.")

    # 4. Test Jarvis Feedback
    print("  Testing Jarvis-style feedback...")
    with patch("llm_manager.call_groq") as mock_groq:
        # 1st call parser (regex fails), 2nd call feedback
        mock_groq.side_effect = [json.dumps({"intent": "open_app", "target": "edge"}), "Of course, Sir. I am initializing Microsoft Edge for you now."]
        
        # This command should bypass the regex parser entirely
        # Using a natural phrasing that regex doesn't handle
        processor.process_command("Initialize the browser please Jarvis")
        
        processor.speak.assert_called_with("Of course, Sir. I am initializing Microsoft Edge for you now.")
        print("  PASS: Jarvis feedback confirmed.")

if __name__ == "__main__":
    test_jarvis()
    print("\nJarvis integration tests completed.")
