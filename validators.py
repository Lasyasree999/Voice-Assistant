import re
from pathlib import Path

def validate_email(email: str) -> bool:
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email))

def validate_audio_file(filename: str) -> bool:
    return Path(filename).suffix.lower() in [".mp3", ".wav", ".m4a", ".webm", ".ogg"]
