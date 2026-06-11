from datetime import datetime
import uuid
from pathlib import Path

def generate_uuid():
    return str(uuid.uuid4())

def current_timestamp():
    return datetime.utcnow().isoformat()

def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)
