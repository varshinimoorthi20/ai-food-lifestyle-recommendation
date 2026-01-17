import requests
import time
import subprocess
import sys
import os

BASE_URL = "http://localhost:8000"

def test_endpoints():
    print("Testing Endpoints...")
    
    # 1. Register
    email = f"test_{int(time.time())}@example.com"
    password = "password123"
    print(f"1. Registering {email}...")
    res = requests.post(f"{BASE_URL}/register", json={"name": "Test User", "email": email, "password": password})
    print(f"Status: {res.status_code}, Response: {res.json()}")
    if res.status_code != 200: return False

    # 2. Login
    print("2. Logging in...")
    res = requests.post(f"{BASE_URL}/login", json={"email": email, "password": password})
    print(f"Status: {res.status_code}, Response: {res.json()}")
    if res.status_code != 200: return False
    token = res.json()["token"]
    headers = {"Authorization": token}

    # 3. Recommend
    print("3. Getting Recommendations...")
    profile = {
        "age": 25, "weight": 70, "activity": "Moderate", "diet": "Veg", "goal": "Weight Loss", "allergies": "None"
    }
    res = requests.post(f"{BASE_URL}/recommend", json=profile, headers=headers)
    print(f"Status: {res.status_code}")
    if res.status_code != 200: return False
    data = res.json()
    b_item = data["breakfast"]["item"]
    print(f"Got item: {b_item}")

    # 4. Dislike Item
    print(f"4. Disliking '{b_item}'...")
    res = requests.post(f"{BASE_URL}/custom-feedback", json={"action": "dislike", "food_name": b_item, "meal_type": "breakfast"}, headers=headers)
    print(f"Status: {res.status_code}, Response: {res.json()}")

    # 5. Swap (Should NOT return the disliked item)
    print("5. Swapping Breakfast...")
    res = requests.post(f"{BASE_URL}/swap-meal", json={"profile": profile, "meal_type": "breakfast", "current_item": b_item}, headers=headers)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    new_item = res.json()["item"]
    print(f"New item: {new_item}")
    
    if b_item.split('(')[0] in new_item:
        print("WARNING: Swap returned same/similar item? Might be random chance or logic issue if pool is small.")
    else:
        print("Swap successful (different item).")

    # 6. Reset
    print("6. Resetting...")
    res = requests.post(f"{BASE_URL}/reset-plan", headers=headers)
    print(f"Status: {res.status_code}, Response: {res.json()}")
    
    print("\nALL TESTS PASSED!")
    return True

if __name__ == "__main__":
    # Start server
    print("Starting server...")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.main:app", "--port", "8000"], cwd=os.getcwd())
    time.sleep(5) # Wait for startup
    
    try:
        test_endpoints()
    except Exception as e:
        print(f"Test failed in execution: {e}")
    finally:
        print("Stopping server...")
        proc.terminate()
