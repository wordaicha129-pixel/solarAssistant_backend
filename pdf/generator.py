
# ============================================================
# GENERATE PDF COMPLET — RAPPORT IA PHOTOVOLTAÏQUE
# ============================================================

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus.paragraph import ParagraphStyle
from reportlab.lib.pagesizes import A4

from datetime import datetime


# ============================================================
# PDF FUNCTION
# ============================================================


def generate_pdf_report(
    filename,
    user_data,
    results
):

    # ========================================================
    # DATA
    # ========================================================

    city = user_data.get("city", "-")

    installation_type = user_data.get(
        "installation_type",
        "-"
    )

    consumption = user_data.get(
        "daily_consumption_kwh",
        0
    )

    orientation_user = user_data.get(
        "orientation",
        "-"
    )

    client_name = user_data.get(
    "client_name",
    "Client"
)

    panels = results.get("panels", {})
    battery = results.get("battery", {})
    inverter = results.get("inverter", {})
    installation = results.get("installation", {})
    solar = results.get("solar_data", {})
    cost = results.get("cost", {})
    roi = results.get("roi", {})
    recommendations = results.get(
        "recommendations",
        []
    )

    # ========================================================
    # DOCUMENT
    # ========================================================

    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        rightMargin=25,
        leftMargin=25,
        topMargin=25,
        bottomMargin=25
    )

    styles = getSampleStyleSheet()

    # ========================================================
    # COLORS
    # ========================================================

    PRIMARY = colors.HexColor("#2f8de4")
    LIGHT = colors.HexColor("#dfeefb")
    BORDER = colors.HexColor("#c7c7c7")

    # ========================================================
    # STYLES
    # ========================================================

    title_style = ParagraphStyle(
        "title",
        parent=styles["Heading1"],
        fontSize=22,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#0d47a1"),
        spaceAfter=10,
    )

    subtitle_style = ParagraphStyle(
        "sub",
        parent=styles["BodyText"],
        fontSize=10,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=20,
    )

    section_style = ParagraphStyle(
        "section",
        parent=styles["Heading2"],
        backColor=LIGHT,
        textColor=colors.HexColor("#1565c0"),
        fontSize=12,
        leading=16,
        spaceBefore=12,
        spaceAfter=12,
        leftIndent=6,
        borderPadding=6,
    )

    body_style = ParagraphStyle(
        "body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=20,
    )

    # ========================================================
    # ELEMENTS
    # ========================================================

    elements = []

    # ========================================================
    # TITLE
    # ========================================================

    elements.append(
        Paragraph(
            "RAPPORT : SYSTÈME PHOTOVOLTAÏQUE",
            title_style
        )
    )

    elements.append(
        Paragraph(
            "Dimensionnement intelligent photovoltaïque",
            subtitle_style
        )
    )

    # ========================================================
    # INFORMATIONS CLIENT
    # ========================================================

    elements.append(
        Paragraph(
            "Informations Client",
            section_style
        )
    )

    info_data = [

        

        ["Client", client_name],

        ["Ville", city],

        [
            "Date",
            datetime.now().strftime("%d/%m/%Y")
        ],

        [
            "Type système",
            installation_type
        ],

        [
            "Consommation",
            f"{consumption} kWh/jour"
        ],

        [
            "Orientation",
            orientation_user
        ],

    ]

    table = Table(
        info_data,
        colWidths=[220, 220]
    )

    table.setStyle(TableStyle([

        ("GRID", (0,0), (-1,-1), 1, BORDER),

        ("BACKGROUND", (0,0), (-1,0), colors.whitesmoke),

        ("FONTNAME", (0,0), (-1,-1), "Helvetica"),

        ("BOTTOMPADDING", (0,0), (-1,-1), 10),

        ("TOPPADDING", (0,0), (-1,-1), 10),
         ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('RIGHTPADDING', (0,0), (-1,-1), 8)

    ]))

    elements.append(table)

    elements.append(
        Spacer(1, 20)
    )

    # ========================================================
    # RÉSUMÉ IA
    # ========================================================

    elements.append(
        Paragraph(
            "Résumé Intelligent IA",
            section_style
        )
    )

    irradiation = solar.get(
        "irradiation",
        5.5
    )

    tilt = installation.get(
        "tilt_angle",
        30
    )

    orientation_opt = installation.get(
        "orientation",
        orientation_user
    )

    roi_years = roi.get(
        "roi_years",
        0
    )
    ai_analysis = results.get(
    "ai_analysis",
    {}
)

    ai_score = ai_analysis.get(
    "score",
    0
)
    project_status = results.get(
    "project_status",
    "-"
)
    environment = results.get(
    "environment",
    {}
)

    co2_saved = environment.get(
    "co2_saved_kg_per_year",
    0
)
    performance = results.get(
    "performance",
    {}
)

    coverage_rate = performance.get(
    "coverage_rate_percent",
    0
)

    if tilt < 15:
        tilt_comment = """
    • Inclinaison faible adaptée aux régions fortement ensoleillées.<br/>
    • Production estivale optimisée.
    """
    elif tilt <= 35:
     tilt_comment = """
    • Excellent compromis pour une production annuelle équilibrée.<br/>
    • Rendement photovoltaïque optimisé sur l'ensemble des saisons.
    """
    else:
     tilt_comment = """
    • Inclinaison favorisant la production hivernale.<br/>
    • Réduction de l'accumulation d'eau et de poussière.
    """
    
    summary = f"""
    Le système photovoltaïque proposé a été conçu
    spécialement pour répondre à une consommation énergétique
    quotidienne estimée à
    <b>{consumption} kWh/jour</b>.

    <br/><br/>

    Après analyse des besoins énergétiques,
    du budget disponible ainsi que des conditions
    d’ensoleillement de la région de
    <b>{city}</b>,
    la solution retenue est un système
    <b>{installation_type}</b>.

    <br/><br/>

    <b>Irradiation solaire moyenne :</b> {irradiation} kWh/m²/j

    <br/><br/>

    <b>Inclinaison optimale recommandée :</b> {tilt}°

    <br/><br/>

    <b>Analyse IA de l'inclinaison :</b>

<br/><br/>

{tilt_comment}

    <b>Orientation optimale :</b> {orientation_opt}
    <br/><br/>

    Le retour sur investissement estimé est de
    <b>{roi_years} ans</b>.
    <br/><br/>

    <b>Score IA :</b> {ai_score}/100
    <br/><br/>

    <b>Statut du projet :</b> {project_status}
    <br/><br/>

    <b>Taux de couverture énergétique :</b>
    {coverage_rate} %
    <br/><br/>
    """

    elements.append(
        Paragraph(
            summary,
            body_style
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    # ========================================================
    # PANNEAUX
    # ========================================================

    elements.append(
        Paragraph(
            "Panneaux Solaires",
            section_style
        )
    )

    panel_table = Table([

        [
            "Marque",
            "Modèle",
            "Puissance",
            "Qté",
            "Production"
        ],

        [
            panels.get(
    "panel_brand",
    "-"
),

            panels.get(
                "panel_model",
                "-"
            ),

            f'{panels.get("panel_power_w", 0)} W',

            str(
                panels.get(
                    "panel_count",
                    0
                )
            ),

            f'{panels.get("estimated_daily_production_kwh", 0)} kWh/j'
        ]

    ], colWidths=[95,140,90,50,100])

    panel_table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), PRIMARY),

        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("GRID", (0,0), (-1,-1), 1, BORDER),

        ("BOTTOMPADDING", (0,0), (-1,-1), 10),

        ("TOPPADDING", (0,0), (-1,-1), 10),

        ("ALIGN", (0,0), (-1,-1), "CENTER"),

    ]))

    elements.append(panel_table)

    elements.append(
        Spacer(1, 20)
    )

    # ========================================================
    # BATTERIES
    # ========================================================

    elements.append(
        Paragraph(
            "Système de Batteries",
            section_style
        )
    )

    battery_table = Table([

    [
        "Type",
        "Capacité",
        "Qté",
        "Prix unité",
        "Prix total"
    ],

    [

        battery.get(
            "battery_type",
            "-"
        ),

        f'{performance.get("storage_capacity_kwh",0)} kWh',

        str(
            battery.get(
                "battery_count",
                0
            )
        ),

        f'{cost.get("battery_unit_price",0)} DH',

        f'{cost.get("battery_cost",0)} DH'
    ]

], colWidths=[120,100,70,100,100])

    battery_table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), PRIMARY),

        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("GRID", (0,0), (-1,-1), 1, BORDER),

        ("BOTTOMPADDING", (0,0), (-1,-1), 10),

        ("TOPPADDING", (0,0), (-1,-1), 10),

        ("ALIGN", (0,0), (-1,-1), "CENTER"),

    ]))

    elements.append(battery_table)

    elements.append(
        Spacer(1, 20)
    )

    # ========================================================
    # ONDULEUR
    # ========================================================

    elements.append(
        Paragraph(
    f"Onduleur {inverter.get('inverter_type','')}",
    section_style
)
    )

    inverter_table = Table([

    [
        "Modèle",
        "Puissance",
        "Type",
        "Fonction"
    ],

    [
    Paragraph(
        inverter.get("inverter_model", "-"),
        body_style
    ),

    Paragraph(
        f'{inverter.get("recommended_power_kw",0)} kW',
        body_style
    ),

    Paragraph(
        inverter.get("inverter_type", "-"),
        body_style
    ),

    Paragraph(
        inverter.get("description", "-"),
        body_style
    )
]

], colWidths=[140,100,100,120])

    inverter_table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), PRIMARY),

        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("GRID", (0,0), (-1,-1), 1, BORDER),

        ("BOTTOMPADDING", (0,0), (-1,-1), 10),

        ("TOPPADDING", (0,0), (-1,-1), 10),

        ("ALIGN", (0,0), (-1,-1), "CENTER"),

    ]))

    elements.append(inverter_table)

    elements.append(
        Spacer(1, 20)
    )

    # ========================================================
    # BUDGET
    # ========================================================

    elements.append(
        Paragraph(
            "Budget Détaillé du Système",
            section_style
        )
    )

    budget_table = Table([

        [
            "Matériel",
            "Description",
            "Qté",
            "Prix Unitaire",
            "Prix Global"
        ],

        [
            "Panneaux",

            panels.get(
                "panel_model",
                "-"
            ),

            str(
                panels.get(
                    "panel_count",
                    0
                )
            ),

            f'{cost.get("panel_unit_price", 0)} DH',

            f'{cost.get("panels_cost", 0)} DH'
        ],

        [
            "Batteries",

            battery.get(
                "battery_type",
                "-"
            ),

            str(
                battery.get(
                    "battery_count",
                    0
                )
            ),

            f'{cost.get("battery_unit_price", 0)} DH',

            f'{cost.get("battery_cost", 0)} DH'
        ],

        [
            "Onduleur",

            inverter.get(
                "inverter_model",
                "-"
            ),

            "1",

            f'{cost.get("inverter_unit_price", 0)} DH',

            f'{cost.get("inverter_cost", 0)} DH'
        ],

        [
    "Installation",

    f"Main d'oeuvre système {panels.get('total_power_kwp',0)} kWp",

    "1",

    f'{cost.get("installation_cost_per_kw",0)} DH/kW',

    f'{cost.get("installation_cost",0)} DH'
],

        [
            "", "", "",

            "BUDGET FINAL",

            f'{cost.get("total_cost", 0)} DH'
        ]

    ], colWidths=[95,150,55,90,100])

    budget_table.setStyle(TableStyle([

        ("BACKGROUND", (0,0), (-1,0), PRIMARY),

        ("TEXTCOLOR", (0,0), (-1,0), colors.white),

        ("GRID", (0,0), (-1,-1), 1, BORDER),

        ("BOTTOMPADDING", (0,0), (-1,-1), 10),

        ("TOPPADDING", (0,0), (-1,-1), 10),

        ("ALIGN", (0,0), (-1,-1), "CENTER"),

        ("FONTNAME", (3,-1), (4,-1), "Helvetica-Bold"),

        ("BACKGROUND", (3,-1), (4,-1), LIGHT),

    ]))

    elements.append(budget_table)

    elements.append(
        Spacer(1, 20)
    )

    elements.append(PageBreak())
    # ========================================================
    # GUIDE INSTALLATION
    # ========================================================

    elements.append(
        Paragraph(
            "Guide Installation",
            section_style
        )
    )

    guide_steps = [

    f"Installer {panels.get('panel_count',0)} panneaux solaires.",

    f"Orienter les panneaux vers {orientation_opt}.",

    f"Respecter une inclinaison optimale de {tilt}°.",

    f"Installer l'onduleur {inverter.get('inverter_model','-')}.",

    "Installer les protections AC/DC.",

    "Effectuer les tests de mise en service."
]
    if battery.get("battery_count",0) > 0:
        guide_steps.append(
          f"Installer {battery.get('battery_count')} batterie(s)."
    ),

    guide_text = ""

    for step in guide_steps:

     guide_text += f"• {step}<br/><br/>"

    elements.append(
      Paragraph(
        guide_text,
        body_style
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    # ========================================================
    # MAINTENANCE
    # ========================================================
    elements.append(
        Paragraph(
            "Maintenance Préventive",
            section_style
        )
    )

    maintenance_tasks = []

    if panels.get("panel_count",0) > 10:

     maintenance_tasks.append(
        "Nettoyage des panneaux tous les 3 mois."
    )

    else:

     maintenance_tasks.append(
        "Nettoyage des panneaux tous les 6 mois."
    )

    maintenance_tasks.extend([

    "Inspection des connexions électriques.",

    "Vérification des protections AC/DC.",

    "Contrôle de la production énergétique.",

    f"Inspection de l'onduleur {inverter.get('inverter_model','-')}."

])

    if battery.get("battery_count",0) > 0:

     maintenance_tasks.append(
        "Contrôle périodique des batteries."
    )

    maintenance = ""

    for task in maintenance_tasks:

     maintenance += f"• {task}<br/><br/>"

    elements.append(
        Paragraph(
            maintenance,
            body_style
        )
    )
    elements.append(
    Spacer(1,20)
)

    elements.append(
    Paragraph(
        "Recommandations IA",
        section_style
    )
)

    if recommendations:

     recommendation_text = ""

     for rec in recommendations:

        recommendation_text += (
            f"• {rec}<br/><br/>"
        )
 
    else:

     recommendation_text = """
    Aucune recommandation spécifique disponible.
    """

    elements.append(
    Paragraph(
        recommendation_text,
        body_style
    )
)
    
    elements.append(
    Paragraph(
        "Impact Environnemental",
        section_style
    )
)

    elements.append(
    Paragraph(
        f"""
        Ce système permettra d'éviter environ
<b>{co2_saved} kg de CO2 par an</b>,
contribuant à la réduction de l'empreinte carbone.
        """,
        body_style
    )
)
    # ========================================================
    # BUILD
    # ========================================================
    doc.build(elements)

    return filename
