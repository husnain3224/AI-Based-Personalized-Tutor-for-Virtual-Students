import sqlite3, uuid
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import tutor

load_dotenv()
app = FastAPI(title="AI Personalized Tutor")
db = sqlite3.connect("tutor.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS progress(student TEXT, topic TEXT, score REAL, PRIMARY KEY(student, topic))")
pending: dict[str, tuple[str, str, int]] = {}  # quiz id -> student, topic, answer

def score_of(student: str, topic: str) -> float:
    row = db.execute("SELECT score FROM progress WHERE student=? AND topic=?", (student, topic)).fetchone()
    return row[0] if row else 0.3

class Topic(BaseModel):
    student: str
    topic: str

class Chat(Topic):
    question: str

class Answer(BaseModel):
    quiz_id: str
    choice: int

@app.post("/api/chat")
async def chat(body: Chat):
    return {"reply": await tutor.explain(body.topic, body.question, score_of(body.student, body.topic))}

@app.post("/api/quiz")
async def quiz(body: Topic):
    q = await tutor.make_quiz(body.topic, score_of(body.student, body.topic))
    qid = uuid.uuid4().hex
    pending[qid] = (body.student, body.topic, q["answer"])
    return {"quiz_id": qid, "question": q["question"], "options": q["options"]}

@app.post("/api/answer")
def answer(body: Answer):
    if body.quiz_id not in pending:
        raise HTTPException(404, "Quiz expired. Start a new one.")
    student, topic, right = pending.pop(body.quiz_id)
    correct = body.choice == right
    # moving average: recent answers count more
    score = 0.7 * score_of(student, topic) + 0.3 * correct
    db.execute("INSERT OR REPLACE INTO progress VALUES(?,?,?)", (student, topic, score))
    db.commit()
    return {"correct": correct, "answer": right}

@app.get("/api/progress/{student}")
def progress(student: str):
    rows = db.execute("SELECT topic, score FROM progress WHERE student=?", (student,)).fetchall()
    return [{"topic": t, "score": s, "level": tutor.level(s)} for t, s in rows]
