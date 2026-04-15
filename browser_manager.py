import webbrowser
import pyautogui
import pygetwindow as gw
import time
from speak import speak
from config import WEBSITES, logger

def google_search(query: str):
    if query:
        logger.info(f"Searching Google for: {query}")
        speak("Searching Google for " + query)
        webbrowser.open(f"https://www.google.com/search?q={query.replace(' ', '+')}")
    else:
        speak("You did not say what to search for.")

def youtube_search(query: str):
    if query:
        logger.info(f"Searching YouTube for: {query}")
        speak("Searching YouTube for " + query)
        webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
    else:
        speak("You did not say what to search for on YouTube.")

def open_website(site_name: str):
    if site_name in WEBSITES:
        logger.info(f"Opening website: {site_name}")
        speak(f"Opening {site_name}")
        webbrowser.open(WEBSITES[site_name])
        return True
    return False

def focus_browser():
    """Finds and activates a browser window, forcing focus using ctypes."""
    import ctypes
    
    BROWSER_KEYWORDS = [
        "chrome", "firefox", "edge", "brave", "opera", "vivaldi",
        "google", "youtube", "reddit", "spotify", "github", "gmail",
        "mozilla", "browser"
    ]
    
    all_titles = gw.getAllTitles()
    for title in all_titles:
        title_lower = title.lower()
        if any(kw in title_lower for kw in BROWSER_KEYWORDS):
            try:
                wins = gw.getWindowsWithTitle(title)
                if wins:
                    win = wins[0]
                    if win.isMinimized:
                        win.restore()
                        
                    # Alt key hack to bypass Windows focus stealing restrictions
                    ctypes.windll.user32.keybd_event(0x12, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(0x12, 0, 2, 0)
                    
                    win.activate()
                    time.sleep(0.5)  # Let window actually take focus before sending hotkey
                    logger.info(f"Focused browser: {title}")
                    return True
            except Exception as e:
                logger.warning(f"Could not activate '{title}': {e}")
    
    logger.warning("No browser window found to focus.")
    return False

def browser_control(action: str):
    logger.info(f"Browser action requested: {action}")
    
    # For tab actions, focus the browser first so hotkeys land on the right window
    if action in ["close_tab", "new_tab", "refresh", "reopen_tab", "fullscreen"]:
        if not focus_browser():
            speak("I could not find a browser window to control.")
            return False

    match action:
        case "new_tab":
            speak("Opening new tab")
            pyautogui.hotkey("ctrl", "t")
        case "close_tab":
            pyautogui.hotkey("ctrl", "w")
        case "fullscreen":
            # YouTube/Video player standard full screen shortcut
            pyautogui.press("f")
        case "reopen_tab":
            speak("Reopening tab")
            pyautogui.hotkey("ctrl", "shift", "t")
        case "refresh":
            speak("Refreshing page")
            pyautogui.hotkey("ctrl", "r")
        case "history":
            speak("Opening history")
            pyautogui.hotkey("ctrl", "h")
        case "downloads":
            speak("Opening downloads")
            pyautogui.hotkey("ctrl", "j")
    
    return True
