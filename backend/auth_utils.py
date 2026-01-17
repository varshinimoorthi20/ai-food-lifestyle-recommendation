import hashlib
import json
import os
from typing import Optional

USERS_FILE = "users.json"

def _load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def _save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def hash_password(password: str) -> str:
    """Simple SHA256 hash for student project level security."""
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(email, password, name):
    users = _load_users()
    if email in users:
        return False, "User already exists"
    
    users[email] = {
        "name": name,
        "password": hash_password(password),
        "email": email
    }
    _save_users(users)
    return True, "Registration successful"

def verify_user(email, password):
    users = _load_users()
    if email not in users:
        return False, "User not found"
    
    stored_hash = users[email]["password"]
    if stored_hash == hash_password(password):
        return True, users[email]["name"]
    else:
        return False, "Invalid password"
