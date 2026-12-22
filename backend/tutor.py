import json, os
import httpx

def level(score: float) -> str:
    return "beginner" if score < 0.4 else "intermediate" if score < 0.75 else "advanced"

async def ask(system: str, user: str) -> str | None:
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    async with httpx.AsyncClient(timeout=60) as c:
        r = await c.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={"model": os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
                  "messages": [{"role": "system", "content": system},
                               {"role": "user", "content": user}]})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

async def explain(topic: str, question: str, score: float) -> str:
    system = (f"You are a patient tutor. Topic: {topic}. The student is {level(score)}. "
              "Explain at that level with one example, then ask one check question. Plain text.")
    return await ask(system, question) or (
        f"Demo mode ({level(score)} level): add GROQ_API_KEY to get real answers about {topic}.")

async def make_quiz(topic: str, score: float) -> dict:
    system = ('Return only JSON: {"question": str, "options": [4 str], "answer": index 0-3}')
    raw = await ask(system, f"One {level(score)} multiple-choice question on {topic}.")
    if raw:
        return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
    return {"question": f"Demo question on {topic}: what is 2 + 2?",
            "options": ["3", "4", "5", "6"], "answer": 1}
