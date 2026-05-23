from reportlab.platypus import *
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet

from pdf.sections.cover_page import build_cover_page
from pdf.sections.analysis_page import build_analysis_page
from pdf.sections.equipment_page import build_equipment_page
from pdf.sections.roi_page import build_roi_page
from pdf.sections.installation_page import build_installation_page
from pdf.sections.maintenance_page import build_maintenance_page
from pdf.sections.recommendation_page import build_recommendation_page
from pdf.sections.quote_page import build_quote_page
def generate_complete_pdf(data, output_path):

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()

    elements = []

    build_cover_page(elements, styles, data)
    build_analysis_page(elements, styles, data)
    build_equipment_page(elements, styles, data)
    build_roi_page(elements, styles, data)
    build_installation_page(elements, styles, data)
    build_maintenance_page(elements, styles, data)
    build_quote_page(elements, styles, data)
    build_recommendation_page(elements, styles, data)

    doc.build(elements)

    return output_path