from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from rag import answer

app = FastAPI(title="AI Business Advisor")


class Ask(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(body: Ask):
    try:
        text, metas = answer(body.question)
    except Exception as e:  # เช่น Ollama/Qdrant ไม่ได้เปิดอยู่
        raise HTTPException(status_code=503, detail=f"ระบบ AI ยังไม่พร้อม: {e}")

    # ส่งกลับเฉพาะข้อมูลที่ทีมแอปต้องใช้ (ไม่ส่ง path ในเครื่องออกไป)
    sources = [
        {
            "title": m.get("title"),
            "source": m.get("source"),
            "updated": m.get("updated"),
        }
        for m in metas
    ]
    return {"answer": text, "sources": sources}