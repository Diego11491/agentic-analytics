import os
from typing import List, Tuple

from .config import OLLAMA_BASE_URL
from langchain_core.tools import tool
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import OllamaEmbeddings, HuggingFaceEmbeddings

from .config import KB_DIR, LLM_PROVIDER, OLLAMA_EMBED_MODEL

_vectorstore = None


def _load_docs(kb_dir: str) -> List[Document]:
    docs: List[Document] = []
    if not os.path.isdir(kb_dir):
        return docs
    for root, _, files in os.walk(kb_dir):
        for f in files:
            if not f.lower().endswith((".md", ".txt")):
                continue
            path = os.path.join(root, f)
            with open(path, "r", encoding="utf-8", errors="ignore") as fp:
                text = fp.read()
            docs.append(Document(page_content=text, metadata={"source": path}))
    return docs


def _get_embeddings():
    # Default: Ollama embeddings (local). Alternativa: HF embeddings si no usas Ollama embeddings.
    if LLM_PROVIDER == "ollama":
        return OllamaEmbeddings(model=OLLAMA_EMBED_MODEL, base_url=OLLAMA_BASE_URL)

    # Para openai, igual podemos usar embeddings HF locales (sin costo)
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")


def init_vectorstore():
    global _vectorstore
    kb_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", KB_DIR))
    docs = _load_docs(kb_dir)
    if not docs:
        _vectorstore = None
        return

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=120)
    chunks = splitter.split_documents(docs)
    embeddings = _get_embeddings()
    _vectorstore = FAISS.from_documents(chunks, embeddings)


@tool("rag_search")
def rag_search(query: str) -> dict:
    """Busca en la base de conocimiento local (RAG) y devuelve los mejores fragmentos."""
    if _vectorstore is None:
        return {"nota": "No hay base de conocimiento indexada (kb/ vacío)."}
    results = _vectorstore.similarity_search(query, k=4)
    return {
        "matches": [
            {"source": r.metadata.get("source", ""), "content": r.page_content[:600]}
            for r in results
        ]
    }
