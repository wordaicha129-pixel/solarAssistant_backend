from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from dotenv import load_dotenv

from langchain_groq import ChatGroq

from langchain.chains import ConversationalRetrievalChain

from langchain.memory import ConversationBufferWindowMemory

from langchain.prompts import PromptTemplate

from pdf.generator import generate_complete_pdf

from rag.retriever import get_retriever

import traceback
import os

# =========================================
# LOAD ENV
# =========================================

load_dotenv()

# =========================================
# FASTAPI
# =========================================

app = FastAPI()

# =========================================
# CORS
# =========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =========================================
# RETRIEVER
# =========================================

retriever = get_retriever()

# =========================================
# LLM
# =========================================

llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.2,
    max_tokens=500
)

# =========================================
# MEMORY
# =========================================



memory = ConversationBufferWindowMemory(
    memory_key="chat_history",
    return_messages=True,
    output_key="answer",
    k=3
)

# =========================================
# SYSTEM PROMPT
# =========================================

SYSTEM_PROMPT = """
Tu es Solar AI ☀️

Tu es un ingénieur photovoltaïque professionnel.

Tu es spécialisé uniquement dans :

- panneaux solaires
- batteries lithium LiFePO4
- onduleurs hybrides
- dimensionnement photovoltaïque
- installation solaire
- maintenance solaire
- ROI énergétique
- autoconsommation
- stockage batterie

Tu dois :

- utiliser les documents RAG
- utiliser la mémoire conversationnelle
- réutiliser automatiquement les informations utilisateur

Si l'utilisateur a déjà donné :
- ville
- consommation
- budget
- surface

tu ne dois plus les redemander.

Tu réponds :
- clairement
- précisément
- sans texte inutile
- comme un expert solaire

Si hors sujet :
"Je suis spécialisé uniquement dans les systèmes photovoltaïques."
"""

# =========================================
# CUSTOM PROMPT
# =========================================

CUSTOM_PROMPT = PromptTemplate.from_template("""
Tu es Solar AI ☀️

Expert photovoltaïque.

Utilise :
- mémoire conversationnelle
- documents RAG

Historique :
{chat_history}

Contexte :
{context}

Question :
{question}

Réponse :
""")
# =========================================
# QA CHAIN
# =========================================

qa_chain = ConversationalRetrievalChain.from_llm(
    llm=llm,

    retriever=retriever,

    memory=memory,

    combine_docs_chain_kwargs={
        "prompt": CUSTOM_PROMPT
    },

    return_source_documents=False,

    verbose=True
)

# =========================================
# MODELS
# =========================================

class Question(BaseModel):
    question: str


class SolarRequest(BaseModel):

    consommation: int
    surface: int
    budget: int
    inclinaison: int

    localisation: str = "Casablanca"
    orientation: str = "Sud"
    installation_type: str = "Avec batterie"

# =========================================
# HOME
# =========================================

@app.get("/")
async def root():

    return {
        "message": "Solar AI Backend OK ☀️"
    }

# =========================================
# CHAT
# =========================================

@app.post("/chat")
async def chat(data: Question):

    try:

        response = qa_chain.invoke({
    "question": data.question
})

        return {
            "response": response["answer"]
        }

    except Exception as e:

        traceback.print_exc()

        return {
            "response": str(e)
        }

# =========================================
# CALCULATE
# =========================================

@app.post("/calculate")
async def calculate(data: SolarRequest):

    try:

        # =====================================
        # CALCULS RÉELS
        # =====================================

        panneaux = round(data.consommation / 1.5)

        puissance = round(panneaux * 0.4, 1)

        batterie = round(data.consommation * 1.5)

        onduleur = round(puissance * 1.2, 1)

        production = round(panneaux * 1.65, 1)

        roi = round((data.budget / 2000) + 3)

        return {

            "panneaux": panneaux,

            "power": f"{puissance} kWc",

            "battery": f"{batterie} kWh",

            "inverter": f"{onduleur} kVA",

            "production": f"{production} kWh/j",

            "roi": f"{roi} ans",

            "coverage": "100%"
        }

    except Exception as e:

        traceback.print_exc()

        return {
            "response": str(e)
        }

# =========================================
# DISCUSSION
# =========================================

@app.post("/discussion")
async def discussion(data: SolarRequest):

    try:

        # =====================================
        # CALCUL PYTHON
        # =====================================

        panneaux = round(data.consommation / 1.5)

        puissance = round(panneaux * 0.4, 1)

        batterie = round(data.consommation * 1.5)

        onduleur = round(puissance * 1.2, 1)

        production = round(panneaux * 1.65, 1)

        roi = round((data.budget / 2000) + 3)

        # =====================================
        # QUESTION
        # =====================================

        question = f"""
Utilisateur :

- localisation : {data.localisation}
- consommation : {data.consommation} kWh/j
- surface : {data.surface} m²
- budget : {data.budget} €
- inclinaison : {data.inclinaison}°
- orientation : {data.orientation}

Résultats calculés :

- panneaux : {panneaux}
- puissance : {puissance} kWc
- batterie : {batterie} kWh
- onduleur : {onduleur} kVA
- production : {production} kWh/j
- ROI : {roi} ans

Explique l'installation professionnellement.
Donne :
- conseils
- optimisation
- batterie recommandée
- type onduleur
- maintenance
"""

        response = qa_chain.invoke({
    "question": question
})
        return {
            "response": response["answer"]
        }

    except Exception as e:

        traceback.print_exc()

        return {
            "response": str(e)
        }

# =========================================
# PDF
# =========================================

@app.post("/generate-pdf")
async def generate_pdf(data: dict):

    try:

        pdf_path = generate_complete_pdf(
            data,
            "rapport_solaire.pdf"
        )

        return FileResponse(
            pdf_path,
            media_type="application/pdf",
            filename="rapport_solaire.pdf"
        )

    except Exception as e:

        traceback.print_exc()

        return {
            "error": str(e)
        }