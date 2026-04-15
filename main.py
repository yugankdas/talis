from speak import speak
from listen import listen
from processor import process_command
from config import logger

def main():
    speak("Welcome, Sir. I am Talis. What should we do today?")
    logger.info("Talis session started.")
    
    while True:
        try:
            command = listen()
            
            if not command:
                continue
            
            # The processor handles the lower/strip logic internally but 
            # we can pass it cleaned up here too.
            result = process_command(command)
            
            if result == "exit":
                logger.info("Talis session ended.")
                break
                
        except KeyboardInterrupt:
            speak("Goodbye")
            logger.info("Talis session interrupted by user.")
            break
        except Exception as e:
            logger.error(f"Critical error in main loop: {e}")
            speak("I encountered an error. Please check the log.")

if __name__ == "__main__":
    main()