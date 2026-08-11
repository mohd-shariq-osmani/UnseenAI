import base64
import io
import pyperclip
from mss import mss
from PIL import Image

def get_clipboard_text():
    try:
        return pyperclip.paste()
    except Exception as e:
        print(f"Clipboard read error: {e}")
        return ""

def get_screen_base64():
    try:
        with mss() as sct:
            # Grab the first monitor
            monitor = sct.monitors[1]
            sct_img = sct.grab(monitor)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
            
            # Resize image to save bandwidth and tokens (e.g. max 1280x720)
            img.thumbnail((1280, 720))
            
            # Convert to base64
            buffered = io.BytesIO()
            img.save(buffered, format="JPEG", quality=75)
            img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
            
            return f"data:image/jpeg;base64,{img_str}"
    except Exception as e:
        print(f"Screenshot error: {e}")
        return None
