from pathlib import Path

import frontmatter #แยกหัวข้อไฟล์
from langchain_core.documents import Document
from langchain_ollama import OllamaEmbeddings #เรียกโมเดลเข้ามาทำงาน
from langchain_qdrant import QdrantVectorStore #เก็บเวกเตอร์ลง qdrant
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)
from qdrant_client import QdrantClient #ตรวจสอบและลบ collection

# ---------- ตั้งค่า ----------
# โฟลเดอร์ knowledge ต้องอยู่ข้างๆ ไฟล์นี้ (ไม่ขึ้นกับว่าเปิดเทอร์มินัลที่ไหน)
KB_DIR = Path(__file__).parent / "knowledge" #ที่อยู่ floder ของ .md
QDRANT_URL = "http://localhost:6333" #wedsit qdrant
COLLECTION = "biz_kb" #name collection
EMBED_MODEL = "bge-m3" #Aiที่ใช้คัดแยก


# ---------- 1) โหลดไฟล์ความรู้ ----------
def clean_meta(meta: dict) -> dict:
    # Qdrant เก็บได้เฉพาะ str/int/float/bool/list ที่เหลือแปลงเป็นข้อความ (กันปัญหาวันที่)
    return {
        title : value if isinstance(value, (str, int, float, bool, list)) else str(value)
        for title, value in meta.items()
    }


def load_docs():
    docs = []
    for path in KB_DIR.rglob("*.md"):
        post = frontmatter.load(path)
        meta = clean_meta(post.metadata)
        meta["file"] = str(path)
        docs.append(Document(page_content=post.content, metadata=meta))
    return docs


# ---------- 2) ตัดชิ้น ----------
header_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "h1"), ("##", "h2"), ("###", "h3")]
)
char_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)


def split_docs(docs):
    chunks = []
    for d in docs:
        for sec in header_splitter.split_text(d.page_content):  # ตัดตามหัวข้อก่อน
            sec.metadata = {**d.metadata, **sec.metadata}
            for piece in char_splitter.split_documents([sec]):  # ยาวไปก็ตัดย่อยอีก
                heading = " > ".join(
                    filter(
                        None,
                        [
                            d.metadata.get("title"),
                            sec.metadata.get("h2"),
                            sec.metadata.get("h3"),
                        ],
                    )
                )
                # ติดชื่อเรื่อง/หัวข้อไว้หน้าชิ้น ให้ชิ้นนั้นรู้ว่าตัวเองเป็นเรื่องอะไร
                piece.page_content = f"[{heading}]\n{piece.page_content}"
                chunks.append(piece)
    return chunks


# ---------- 3) แปลงเป็นเวกเตอร์ + เก็บลง Qdrant ----------
if __name__ == "__main__":
    print("อ่านไฟล์จาก:", KB_DIR)
    docs = load_docs()
    print(f"พบไฟล์ .md จำนวน {len(docs)} ไฟล์")
    if not docs:
        raise SystemExit("ไม่พบไฟล์ความรู้ เช็กว่าโฟลเดอร์ knowledge อยู่ข้างไฟล์ ingest.py")

    chunks = split_docs(docs)
    print(f"ได้ {len(chunks)} ชิ้น")

    client = QdrantClient(url=QDRANT_URL)
    if client.collection_exists(COLLECTION):  # ลบของเก่าก่อน กันข้อมูลซ้ำตอน re-index
        client.delete_collection(COLLECTION)

    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    QdrantVectorStore.from_documents(
        chunks,
        embeddings,
        url=QDRANT_URL,
        collection_name=COLLECTION,
    )
    print("เก็บลง Qdrant เรียบร้อย")