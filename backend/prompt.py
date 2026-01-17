def construct_personalized_prompt(profile, retrieved_foods, derived_rules, target_calories):
    """
    Constructs a detailed prompt with explicit constraints.
    """
    
    return f"""
You are a highly personalized Nutritionist AI.
Your task is to generate a daily meal plan STRICTLY following the constraints below.

=== USER PROFILE ===
Age: {profile.age}
Weight: {profile.weight} kg
Activity Level: {profile.activity}
Goal: {profile.goal}
Diet Preference: {profile.diet}
Allergies: {profile.allergies}

=== RULES & GUIDANCE ===
Target Calories: {target_calories}
specific Advice: {derived_rules}

=== AVAILABLE FOODS (LOCAL DATABASE) ===
(Select from this list if possible, but you can suggest variations)
{retrieved_foods}

=== OUTPUT FORMAT ===
You must return valid JSON only. format:
{{
  "breakfast": {{ "item": "Food Name", "explanation": "Why this fits the goal..." }},
  "lunch": {{ "item": "Food Name", "explanation": "Why this fits the goal..." }},
  "dinner": {{ "item": "Food Name", "explanation": "Why this fits the goal..." }},
  "daily_tip": "General daily tip..."
}}

=== INSTRUCTIONS ===
1. Verify the 'Goal' and 'Rules'.
2. If goal is Weight Loss, portions must be controlled.
3. If goal is Fitness, aim for high protein.
4. Do not suggest foods containing allergies: {profile.allergies}.
5. Be specific in explanations (e.g., "High protein for muscle recovery").
"""

# Legacy fallback (can be removed if no longer used)
FOOD_RECOMMENDATION_PROMPT = """
Legacy Prompt
"""
