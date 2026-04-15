import pyautogui
from config import logger

def mouse_move(direction: str, amount: int = 100):
    logger.info(f"Mouse Move: {direction} by {amount}")
    match direction:
        case "up": pyautogui.moveRel(0, -amount, duration=0.2)
        case "down": pyautogui.moveRel(0, amount, duration=0.2)
        case "left": pyautogui.moveRel(-amount, 0, duration=0.2)
        case "right": pyautogui.moveRel(amount, 0, duration=0.2)

def mouse_click(button: str = "left", double: bool = False):
    logger.info(f"Mouse Click: {button} (Double: {double})")
    if double:
        pyautogui.doubleClick()
    else:
        if button == "left": pyautogui.click()
        else: pyautogui.rightClick()

def scroll(direction: str):
    logger.info(f"Scroll: {direction}")
    amount = 500 if direction == "up" else -500
    pyautogui.scroll(amount)

def keyboard_type(text: str):
    if text:
        logger.info(f"Typing: {text}")
        pyautogui.write(text, interval=0.03)

def press_key(key: str):
    logger.info(f"Press Key: {key}")
    
    # Map friendly names to pyautogui keys
    key_map = {
        "enter": "enter",
        "escape": "esc",
        "space": "space",
        "tab": "tab",
        "backspace": "backspace",
        "up" : "up",
        "down" : "down",
        "left" : "left",
        "right" : "right",
        "page down" : "pagedown",
        "page up" : "pageup"
    }
    actual_key = key_map.get(key.lower(), key.lower())
    pyautogui.press(actual_key)

def media_control(action: str):
    logger.info(f"Media Control: {action}")
    
    match action:
        case "pause" | "play" | "resume": pyautogui.press("playpause")
        case "next": pyautogui.press("nexttrack")
        case "previous": pyautogui.press("prevtrack")
        case "mute": pyautogui.press("volumemute")
        case "volume_up":
            for _ in range(5): pyautogui.press("volumeup")
        case "volume_down":
            for _ in range(5): pyautogui.press("volumedown")

def clipboard_read():
    import pyperclip
    text = pyperclip.paste().strip()
    logger.info("Reading clipboard")
    return text

def clipboard_hotkey(action: str):
    logger.info(f"Clipboard hotkey: {action}")
    match action:
        case "copy": pyautogui.hotkey("ctrl", "c")
        case "paste": pyautogui.hotkey("ctrl", "v")
        case "cut": pyautogui.hotkey("ctrl", "x")
        case "save": pyautogui.hotkey("ctrl", "s")

def window_control(action: str):
    logger.info(f"Window Control: {action}")
    
    match action:
        case "snap_left": pyautogui.hotkey("win", "left")
        case "snap_right": pyautogui.hotkey("win", "right")
        case "snap_top": pyautogui.hotkey("win", "up")
        case "snap_bottom": pyautogui.hotkey("win", "down")
        case "switch": pyautogui.hotkey("alt", "tab")
        case "show_desktop": pyautogui.hotkey("win", "d")
        case "maximize": pyautogui.hotkey("win", "up")
        case "minimize": 
            pyautogui.hotkey("win", "down")
            pyautogui.hotkey("win", "down")
        case "restore": pyautogui.hotkey("win", "down")
        case "select_all": pyautogui.hotkey("ctrl", "a")
