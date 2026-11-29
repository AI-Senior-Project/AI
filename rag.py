import ollama #เรียกโมเดลเข้ามาทำงาน
from langchain_ollama import OllamaEmbeddings #เรียกโมเดลเข้ามาทำงาน แปลงข้อความเป็นเวกเตอร์ ด้วยโมเดล bge-m3
from langchain_qdrant import QdrantVectorStore #เก็บเวกเตอร์ลง qdrant

#เปิดการเชื่อมต่อกับ Qdrant และโหลด collection biz_kb ที่มีอยู่แล้ว
vs = QdrantVectorStore.from_existing_collection(
    embedding=OllamaEmbeddings(model="bge-m3"),
    collection_name="biz_kb", url="http://localhost:6333",
)

#บอกบทบาทของโมเดล และกฎในการตอบคำถามของผู้ช่วยธุรกิจ
SYSTEM = """คุณคือผู้ช่วยธุรกิจสำหรับมือใหม่ พูดภาษาไทยแบบเป็นกันเอง เข้าใจง่าย
กฎ:
1. ตอบโดยใช้เฉพาะ "เอกสารอ้างอิง" ที่ให้มาเท่านั้น
2. ถ้าเอกสารไม่มีคำตอบ ให้บอกว่า "ตอนนี้ยังไม่มีข้อมูลเรื่องนี้ในระบบ" ห้ามเดา
3. ท้ายคำตอบให้ระบุแหล่งที่มาและวันที่อัปเดต
4. เรื่องกฎหมาย/ภาษี ให้เตือนว่าควรตรวจกับหน่วยงานที่เกี่ยวข้อง
5. ห้ามคำนวณตัวเลขเอง"""

MIN_SCORE = 0.5   #ค่าความคล้ายต่ำสุดที่ยอมรับได้ (0-1) ถ้าเอกสารไม่เกี่ยวข้องเลยจะไม่เอามาให้โมเดลดู

#ค้นหาเอกสารที่เกี่ยวข้องกับคำถาม และให้โมเดลตอบคำถามโดยใช้เอกสารเหล่านั้นเป็นอ้างอิง
def answer(question: str, num_results: int = 4):
    hits = [(document, score) for document, score in vs.similarity_search_with_score(question, num_results=num_results) if score >= MIN_SCORE]

    if not hits:
        context = "(ไม่พบเอกสารที่เกี่ยวข้อง)"
    else:
        context = "\n\n".join(
            f"[{i}] (แหล่ง: {document.metadata.get('source')}, อัปเดต: {document.metadata.get('updated')})\n{document.page_content}"
            for i, (document, _score) in enumerate(hits, 1)
        )
    
    #เรียกโมเดล ให้ตอบคำถามโดยใช้เอกสารที่ค้นหาได้เป็นอ้างอิง
    resp = ollama.chat(
        model="qwen3:14b",
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"เอกสารอ้างอิง:\n{context}\n\nคำถาม: {question}"},
        ],
        think=False,                                   # ปิดโหมดคิดของ Qwen3
        options={"temperature": 0.3, "num_ctx": 8192}, # ดูหมายเหตุด้านล่าง
    )
    return resp["message"]["content"], [document.metadata for document, _ in hits]
