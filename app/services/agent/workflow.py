# app/services/agent/workflow.py

from app.services.calculation.calculation_service import CalculationService
from app.services.llm.llm_service import LLMService


class AgentWorkflow:

    def __init__(self, db=None):

        self.db = db

        self.calculation_service = CalculationService(db)

        self.llm_service = LLMService(db)

    def run(
        self,
        user_message: str,
        user_inputs=None,
        token=None
    ):

        message = user_message.lower()

        # =========================================
        # ANALYSE PHOTOVOLTAIQUE
        # =========================================

        if (
            "analyse" in message
            or "dimensionnement" in message
            or "installation" in message
            or "solaire" in message
            or "photovoltaïque" in message
            or "panneaux" in message
        ):

            calc = self.calculation_service.calculate_complete_system(
                user_inputs
            )

            solar = calc["solar_data"]

            panels = calc["panels"]

            battery = calc["battery"]

            inverter = calc["inverter"]

            roi = calc["roi"]

            cost = calc["cost"]

            battery_needed = battery["battery_needed"]

            installation_type = user_inputs.installation_type

            prompt = f"""
Tu es un expert photovoltaïque marocain.

IMPORTANT :

Tu dois répondre uniquement avec les données calculées.

Ville : {user_inputs.city}

Installation : {installation_type}

Panneaux : {panels['panel_count']}

Puissance : {panels['total_power_kwp']} kWc

Production : {panels['estimated_daily_production_kwh']} kWh/j

ROI : {roi['roi_years']} ans

Budget : {cost['total_cost']} DH

Inclinaison : {solar['optimal_tilt']}°

Batterie nécessaire : {battery_needed}

Capacité batterie : {battery['required_capacity_kwh']} kWh

Onduleur : {inverter['recommended_power_kw']} kW

Si le système est sans batterie :
- ne jamais afficher batterie
- ne jamais parler batterie

Si hybride :
- expliquer les avantages hybrides

Réponds professionnellement.
"""

            ai_response = self.llm_service._call_llm(prompt)

            results = {

                "ville": user_inputs.city,

                "system_type": installation_type,

                "panneaux": f"{panels['panel_count']} panneaux",

                "panel_type": "Monocristallin",

                "power": f"{round(panels['total_power_kwp'], 2)} kWc",

                "battery": (
                    f"{round(battery['required_capacity_kwh'],1)} kWh"
                    if battery_needed
                    else None
                ),

                "battery_type": (
                    "LiFePO4"
                    if battery_needed
                    else None
                ),

                "battery_count": (
                    round(
                        battery['required_capacity_kwh'] / 5
                    )
                    if battery_needed
                    else 0
                ),

                "inverter": f"{round(inverter['recommended_power_kw'],1)} kW",

                "production": f"{round(panels['estimated_daily_production_kwh'],1)} kWh/j",

                "roi": f"{round(roi['roi_years'],1)} ans",

                "cout": f"{round(cost['total_cost'])} DH",

                "inclinaison": f"{solar['optimal_tilt']}°",

                "orientation": "Sud",

                "irradiation": f"{solar['ghi']} kWh/m²",

                "installation": installation_type
            }

            return {

                "success": True,

                "message": ai_response,

                "results": results,

                "raw_data": calc
            }

        # =========================================
        # CHAT NORMAL
        # =========================================

        response = self.llm_service.generate_response(
            request=user_inputs
        )

        return {

            "success": True,

            "message": response["response"]
        }