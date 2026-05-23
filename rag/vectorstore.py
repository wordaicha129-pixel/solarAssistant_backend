from langchain_community.vectorstores import FAISS

from rag.loader import load_documents
from rag.splitter import split_documents
from rag.embeddings import get_embeddings


def create_vectorstore():

    docs = load_documents()

    chunks = split_documents(docs)

    embeddings = get_embeddings()

    vectorstore = FAISS.from_documents(
        chunks,
        embeddings
    )

    vectorstore.save_local("faiss_index")

    print("FAISS index créé ✅")