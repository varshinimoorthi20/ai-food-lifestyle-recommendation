import json
import os
from datetime import datetime

HISTORY_FILE = "history.json"

def _load_history():
    if not os.path.exists(HISTORY_FILE):
        return {}
    try:
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def _save_history(history):
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

def save_recommendation(email: str, plan: dict, profile_summary: str):
    """
    Saves the latest plan to history.json. Keeps max 5 entries.
    """
    history = _load_history()
    
    if email not in history:
        history[email] = []
        
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "goal": profile_summary, # e.g., "Weight Loss (Low Activity)"
        "plan": plan
    }
    
    # Prepend (newest first)
    history[email].insert(0, entry)
    
    # Keep max 5
    if len(history[email]) > 5:
        history[email] = history[email][:5]
        
    _save_history(history)

def get_user_history(email: str):
    history = _load_history()
    return history.get(email, [])
