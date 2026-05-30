
# =========================================
# app/services/rag/rag_engine.py
# =========================================

import os

from groq import Groq

from app.services.rag.retriever import (
    get_retriever
)

# =========================================
# GROQ CLIENT
# =========================================

client = Groq(

    api_key=os.getenv("GROQ_API_KEY")
)

# =========================================
# SYSTEM PROMPT
# =========================================

SYSTEM_PROMPT = """

Tu es un expert photovoltaïque marocain.

Tu aides les utilisateurs à :

- dimensionner installation solaire
- choisir panneaux
- choisir batteries
- calculer ROI
- optimiser orientation
- expliquer photovoltaïque simplement

Tu dois :

- répondre clairement
- utiliser les documents RAG
- expliquer simplement
- ne jamais inventer des chiffres
- être professionnel
- répondre en français
"""

# =========================================
# ASK QUESTION
# =========================================

def ask_question(question):

    try:

        retriever = get_retriever()

        docs = retriever.invoke(
            question
        )

        context = "\n\n".join(

            doc.page_content

            for doc in docs
        )

        final_prompt = f"""

CONTEXTE DOCUMENTS :

{context}

QUESTION :

{question}
"""

        completion = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[

                {
                    "role": "system",

                    "content": SYSTEM_PROMPT
                },

                {
                    "role": "user",

                    "content": final_prompt
                }
            ],

            temperature=0.3,

            max_tokens=1200
        )

        answer = (
            completion
            .choices[0]
            .message
            .content
        )

        return answer

    except Exception as e:

        print("CHAT ERROR =", e)

        return (
            "Erreur pendant génération IA."
        )
