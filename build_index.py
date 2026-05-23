from rag.loader import load_documents
from rag.splitter import split_documents
from rag.embeddings import get_embeddings

from langchain_community.vectorstores import FAISS

# =========================================
# BUILD RAG INDEX
# =========================================

print("\n===== BUILDING RAG INDEX =====\n")

# -----------------------------------------
# 1. LOAD DOCUMENTS
# -----------------------------------------

print("Chargement des documents...")

documents = load_documents()

print(f"Nombre documents chargés : {len(documents)}")

if len(documents) == 0:
    raise Exception(
        "Aucun document trouvé dans le dossier data"
    )

# -----------------------------------------
# 2. SPLIT DOCUMENTS
# -----------------------------------------

print("\nDécoupage des documents...")

chunks = split_documents(documents)

print(f"Nombre chunks créés : {len(chunks)}")

if len(chunks) == 0:
    raise Exception(
        "Aucun chunk généré"
    )

# -----------------------------------------
# 3. LOAD EMBEDDINGS
# -----------------------------------------

print("\nChargement embeddings...")

embeddings = get_embeddings()

# -----------------------------------------
# 4. CREATE FAISS VECTORSTORE
# -----------------------------------------

print("\nCréation index FAISS...")

vectorstore = FAISS.from_documents(
    chunks,
    embeddings
)

# -----------------------------------------
# 5. SAVE INDEX
# -----------------------------------------

vectorstore.save_local("faiss_index")

print("\nFAISS index créé avec succès !\n")