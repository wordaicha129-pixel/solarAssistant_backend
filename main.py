# =========================================
# backend/main.py
# =========================================

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from pydantic import BaseModel

import os
from datetime import datetime

# =========================================
# SERVICES
# =========================================

from app.services.calculation.calculation_service import (
    calculate_system
)

from app.services.agent.agent_engine import (
    process_chat
)

from pdf.generator import generate_pdf_report

# =========================================
# APP
# =========================================

app = FastAPI(
    title="Solar AI Backend",
    version="1.0.0"
)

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
# INPUT MODELS
# =========================================

class SolarInput(BaseModel):

    city: str

    daily_consumption_kwh: float

    available_area_m2: float

    budget: float

    orientation: str

    installation_type: str

    autonomy_days: int

    shade_factor: float

    roof_type: str

    distance_to_load_m: float


class ChatInput(BaseModel):

    question: str


class PdfInput(BaseModel):

    city: str

    daily_consumption_kwh: float

    available_area_m2: float

    budget: float

    orientation: str

    installation_type: str

    autonomy_days: int

    shade_factor: float

    roof_type: str

    distance_to_load_m: float


# =========================================
# ROOT
# =========================================

@app.get("/")

def root():

    return {
        "message": "Solar AI Backend Running"
    }


# =========================================
# CALCULATE ROUTE
# =========================================

@app.post("/calculate")

def calculate(data: SolarInput):

    result = calculate_system(data)

    return result


# =========================================
# CHAT ROUTE
# =========================================

@app.post("/chat")

def chat(data: ChatInput):

    response = process_chat(data.question)

    return {
        "response": response
    }


# =========================================
# PDF GENERATION ROUTE
# =========================================

@app.post("/generate-pdf")

def generate_pdf(data: PdfInput):

    try:

        # =====================================
        # CALCUL COMPLET
        # =====================================

        result = calculate_system(data)

        # =====================================
        # DOSSIER PDF
        # =====================================

        output_dir = "generated_reports"

        os.makedirs(output_dir, exist_ok=True)

        # =====================================
        # NOM PDF
        # =====================================

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        pdf_filename = (
            f"rapport_solaire_{timestamp}.pdf"
        )

        pdf_path = os.path.join(
            output_dir,
            pdf_filename
        )

        # =====================================
        # GENERATE PDF
        # =====================================

        generate_pdf_report(

            filename=pdf_path,

            user_data=data.model_dump(),

            results=result

        )

        # =====================================
        # RESPONSE
        # =====================================

        return {

            "message":
                "PDF generated successfully",

            "pdf_url":
                f"/download-pdf/{pdf_filename}"

        }

    except Exception as e:

        return {
            "error": str(e)
        }


# =========================================
# DOWNLOAD PDF ROUTE
# =========================================

@app.get("/download-pdf/{file_name}")

def download_pdf(file_name: str):

    pdf_path = os.path.join(
        "generated_reports",
        file_name
    )

    if not os.path.exists(pdf_path):

        return {
            "error": "File not found"
        }

    return FileResponse(

        path=pdf_path,

        media_type="application/pdf",

        

    )
