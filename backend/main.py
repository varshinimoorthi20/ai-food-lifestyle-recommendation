import os
import json
import random
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from dotenv import load_dotenv

# Import our modules
from rag import FoodRAG
from prompt import FOOD_RECOMMENDATION_PROMPT, construct_personalized_prompt
from auth_utils import register_user, verify_user
from history_utils import save_recommendation, get_user_history
import io

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Food Recommendation System V3")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG System
csv_path = os.path.join("data", "foods.csv")
if not os.path.exists(csv_path):
    csv_path = os.path.join(os.getcwd(), "backend", "data", "foods.csv")

try:
    food_rag = FoodRAG(csv_path)
except Exception as e:
    print(f"Warning: RAG initialization failed: {e}")
    food_rag = None

# --- SESSION STORAGE (IN-MEMORY) ---
# For V4 Like/Dislike Feature and Reset
# Key: Auth Token (or user email if simple), Value: List of disliked food names
session_dislikes = {} 

# --- MODELS ---
class UserRegister(BaseModel):
    name: str
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserProfile(BaseModel):
    age: int
    weight: float
    activity: str 
    diet: str    
    goal: str    
    allergies: str = "None"

class SwapRequest(BaseModel):
    profile: UserProfile
    meal_type: str # breakfast, lunch, or dinner
    current_item: str

class FeedbackRequest(BaseModel):
    action: str # "like" or "dislike"
    food_name: str
    meal_type: str

class DownloadRequest(BaseModel):
    plan_text: str

# --- AUTH ENDPOINTS (Previously Missing) ---

@app.post("/register")
def register(user: UserRegister):
    success, message = register_user(user.email, user.password, user.name)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    return {"message": "Registration successful"}

@app.post("/login")
def login(user: UserLogin):
    success, result = verify_user(user.email, user.password)
    if not success:
        raise HTTPException(status_code=401, detail=result)
    
    # Simple token simulation (using email as token for student project)
    # Clear session dislikes on new login
    if user.email in session_dislikes:
        del session_dislikes[user.email]
        
    return {
        "token": user.email, 
        "name": result
    }

# --- HISTORY ENDPOINTS (Previously Missing) ---

@app.get("/history")
def get_history(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return get_user_history(authorization)

# --- NEW V4 ENDPOINTS ---

@app.post("/custom-feedback")
def custom_feedback(request: FeedbackRequest, authorization: str = Header(None)):
    """
    Handles Like/Dislike actions.
    - Dislike: Adds food to session blocklist.
    - Like: (Currently just acknowledges, could be used for ranking later)
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    if request.action == "dislike":
        if authorization not in session_dislikes:
            session_dislikes[authorization] = []
        
        # Add to dislikes if not already there
        food_clean = request.food_name.split('(')[0].strip()
        if food_clean not in session_dislikes[authorization]:
            session_dislikes[authorization].append(food_clean)
        
        return {"message": "Preference saved. We will avoid this food next time."}
    
    return {"message": "Feedback received."}

@app.post("/reset-plan")
def reset_plan(authorization: str = Header(None)):
    """
    Clears session preferences for the user.
    """
    if authorization and authorization in session_dislikes:
        del session_dislikes[authorization]
    return {"message": "Plan and preferences reset."}

@app.post("/download-plan")
def download_plan(request: DownloadRequest):
    """
    Generates a downloadable text file of the plan.
    """
    stream = io.BytesIO(request.plan_text.encode())
    return StreamingResponse(
        stream,
        media_type="text/plain",
        headers={"Content-Disposition": "attachment; filename=my_daily_plan.txt"}
    )

# --- CORE LOGIC ---

@app.post("/swap-meal")
def swap_meal(request: SwapRequest, authorization: str = Header(None)):
    """
    Regenerates a single meal option based on profile rules.
    """
    if not authorization:
        raise HTTPException(status_code=401, detail="Unauthorized")

    if not food_rag:
        raise HTTPException(status_code=503, detail="Food Database unavailable")

    # Get user dislikes
    excluded = session_dislikes.get(authorization, [])

    # 1. Get pool of valid foods
    # Use strict goal filtering AND exclusion logic
    filtered_df = food_rag.filter_foods(
        request.profile.diet, 
        request.profile.allergies, 
        request.profile.goal,
        excluded_foods=excluded
    )
    
    if filtered_df.empty:
        return {"item": "Oatmeal (Fallback)", "explanation": "No other options found."}

    # 2. Exclude current item
    # Fuzzy match to exclude
    current = request.current_item.split('(')[0].strip().lower()
    
    candidates = []
    for _, row in filtered_df.iterrows():
        food_name = row['food_name'].split('(')[0].strip()
        if food_name.lower() != current:
             candidates.append(row)
             
    if not candidates:
        return {"item": request.current_item, "explanation": "No alternative found."}

    # 3. Pick a suitable replacement (Random for student level simpler logic)
    new_food = random.choice(candidates)
    
    return {
        "item": f"{new_food['food_name']} ({new_food['calories']} kcal)",
        "explanation": f"Alternative option fitting your {request.profile.goal} goal."
    }

@app.post("/recommend")
def get_recommendations(profile: UserProfile, authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Unauthorized: Please Login")
    
    # Get user dislikes
    excluded = session_dislikes.get(authorization, [])

    # 1. Strict Personalization Rules & Dynamic Tip
    advice_prefix = ""
    target_calories = "Standard"
    daily_tip = "Stay consistent!"
    
    # Allergy Warning Logic (V4)
    allergy_warning = None
    if profile.allergies and profile.allergies.lower() != "none":
        allergy_warning = f"⚠️ Foods containing '{profile.allergies}' were excluded."

    # "Why This Plan" Logic 
    why_explanation = f"Based on your goal of '{profile.goal}' and '{profile.activity}' activity level, "

    if profile.goal.lower() == "weight loss":
        advice_prefix = "GOAL: Strict Calorie Deficit. Avoid fried foods and sugar."
        target_calories = "Low (<1500)"
        why_explanation += "we selected low-calorie, high-satiety foods to create a calorie deficit without hunger."
        if profile.activity.lower() == "low":
            daily_tip = "Focus on portion control and try a 15-minute walk after dinner."
        elif profile.activity.lower() == "high":
            daily_tip = "Fuel your workouts with protein, but keep carbs moderate."
        else:
            daily_tip = "Drink a glass of water before every meal to reduce appetite."
            
    elif profile.goal.lower() == "fitness":
        advice_prefix = "GOAL: High Protein for muscle repair. Balanced Carbs."
        target_calories = "High (>2200)"
        why_explanation += "we prioritized high-protein options to support muscle recovery and growth."
        if profile.activity.lower() == "high":
            daily_tip = "Ensure you get protein within 30 mins post-workout."
        else:
            daily_tip = "Focus on compound exercises and sleep for recovery."
            
    elif profile.goal.lower() == "maintenance":
         why_explanation += "we focused on balanced macronutrients to maintain your current weight."
         daily_tip = "Maintain a balanced plate: 50% veggies, 25% protein, 25% carbs."

    if profile.weight > 80 and profile.goal == "weight loss":
        daily_tip += " Try substituting one meal with a large salad."

    # 2. Retrieve Foods (Personalized)
    if food_rag:
        retrieved_string = food_rag.retrieve(
            goal=profile.goal,
            diet_preference=profile.diet,
            allergies=profile.allergies,
            k=20,
            excluded_foods=excluded # Pass excludes here
        )
    else:
        retrieved_string = ""

    # 3. Construct Prompt
    prompt = construct_personalized_prompt(
        profile=profile,
        retrieved_foods=retrieved_string,
        derived_rules=advice_prefix,
        target_calories=target_calories
    )

    # 4. Call LLM (or Smart Mock)
    from openai import OpenAI
    client = None
    api_key = os.getenv("OPENAI_API_KEY")
    response_data = None

    if api_key and not api_key.startswith("sk-placeholder"):
        client = OpenAI(api_key=api_key)

    if client:
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a personalized nutritionist JSON assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                response_format={ "type": "json_object" }
            )
            content = response.choices[0].message.content
            response_data = json.loads(content)
        except Exception as e:
            print(f"GenAI Error: {e}")
            pass

    if not response_data:
        # --- SMART MOCK LOGIC (Fallback) ---
        food_lines = retrieved_string.split('\n')
        
        # Improved Mock parsing to handle empty/fail cases better
        valid_foods = []
        for line in food_lines:
            if '(' in line:
                valid_foods.append(line.split('(')[0].strip())
        
        # Filter excludes again just in case RAG didn't catch (or if RAG failed)
        if excluded:
             valid_foods = [f for f in valid_foods if f not in excluded]

        if not valid_foods:
            # Emergency fallback if user disliked EVERYTHING
            valid_foods = ["Oatmeal", "Salad", "Soup", "Grilled Veggies", "Rice & Dal"]

        random.shuffle(valid_foods)
        b_item = valid_foods[0] if len(valid_foods) > 0 else "Oats"
        l_item = valid_foods[1] if len(valid_foods) > 1 else "Rice"
        d_item = valid_foods[2] if len(valid_foods) > 2 else "Soup"

        response_data = {
            "breakfast": {
                "item": b_item,
                "explanation": f"Chosen for your {profile.diet} preference."
            },
            "lunch": {
                "item": l_item,
                "explanation": "Balanced meal from your personalized list."
            },
            "dinner": {
                "item": d_item,
                "explanation": "Light and easy to digest."
            },
            "daily_tip": daily_tip
        }
    
    # Add new fields to response
    response_data["why_this_plan"] = why_explanation
    response_data["allergy_warning"] = allergy_warning
    
    # Save to History
    save_recommendation(authorization, response_data, f"{profile.goal} ({profile.activity})")

    return response_data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
