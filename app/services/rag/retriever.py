
# =========================================
# app/services/rag/retriever.py
# =========================================

from langchain_community.vectorstores import (
    FAISS
)

from app.services.rag.embeddings import (
    get_embeddings
)

DB_PATH = "faiss_index"

# =========================================
# RETRIEVER
# =========================================

def get_retriever():

    embeddings = get_embeddings()

    db = FAISS.load_local(

        DB_PATH,

        embeddings,

        allow_dangerous_deserialization=True
    )

    retriever = db.as_retriever(

        search_kwargs={"k": 3}
    )

    return retriever
