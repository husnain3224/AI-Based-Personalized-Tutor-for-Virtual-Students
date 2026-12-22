# AI-Based Personalized Tutor for Virtual Students

## Run
Backend (terminal 1):

    cd backend
    pip install -r requirements.txt
    cp .env.example .env      # Windows: copy .env.example .env
    uvicorn main:app --reload

Frontend (terminal 2, needs Node.js 18+):

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173

## How personalization works
Each student has a score per topic (starts at 0.3). Every quiz answer updates it,
and the score sets the difficulty of explanations and questions.

## Not included yet
Login, saved chat history, lesson content, teacher dashboard, deployment.
