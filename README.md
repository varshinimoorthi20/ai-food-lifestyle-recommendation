# AI-Powered Lifestyle & Food Recommendation System (V2)

## 📌 Introduction
This project is an AI-driven application designed to provide **truly personalized** food and lifestyle recommendations. It analyzes user inputs (age, weight, goal) to suggest customized daily meal plans. The V2 upgrade introduces **Authentication** and **Enhanced Personalization Logic**.

## 🚀 Key Features (V2)
-   **Authentication**: Secure Register/Login flow (Student Level).
-   **Personalized AI**: Recommendations adapt strictly to goals (e.g., Weight Loss = Calorie Deficit).
-   **Smart RAG**: Retrieves relevant foods from a local dataset.
-   **Dashboard**: Protected area for personalized health insights.

## 🏗️ System Architecture
1.  **Frontend**: React + Vite + React Router (for navigation).
2.  **Backend**: FastAPI (Python) with JSON-based Auth.
3.  **AI Layer**: OpenAI GPT combined with Rule-Based Logic (Hybrid Approach).
4.  **Data**: Local `foods.csv` + `users.json`.

## ⚙️ How to Run
### 1. Backend
```bash
cd backend
# Create .env with OPENAI_API_KEY=...
python -m uvicorn main:app --reload
```

### 2. Frontend
```bash
cd frontend
npm install
npm run dev
```

### 3. Usage
1.  Go to `http://localhost:5173`.
2.  **Register** a new account.
3.  **Login** with your credentials.
4.  Get your personalized plan!

## ⚠️ Disclaimer
Educational project only. Not medical advice.
