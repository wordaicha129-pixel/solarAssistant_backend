from app.services.agent.decision_engine import DecisionEngine
from app.services.agent.tool_registry import ToolRegistry


class AgentWorkflow:
    def __init__(self, db=None):
        self.db = db
        self.decision_engine = DecisionEngine()
        self.tool_registry = ToolRegistry(db=db)

    def run(
        self,
        user_message: str,
        user_inputs: dict | None = None,
        token: str | None = None
    ) -> dict:
        user_inputs = user_inputs or {}

        decision = self.decision_engine.decide(
            user_message=user_message,
            user_inputs=user_inputs
        )

        tool_name = decision.get("tool_name")

        if tool_name is None:
            return {
                "success": True,
                "action": decision["action"],
                "message": self._general_message(),
                "decision": decision,
                "tools_used": [],
                "result": None,
                "recommendations": self._general_recommendations()
            }

        execution = self.tool_registry.execute(
            tool_name=tool_name,
            parameters=user_inputs,
            token=token
        )

        if not execution["success"]:
            return {
                "success": False,
                "action": decision["action"],
                "message": "L'agent a identifié l'action à faire, mais l'exécution a échoué.",
                "decision": decision,
                "tools_used": [tool_name],
                "result": None,
                "error": execution["error"],
                "recommendations": self._missing_data_recommendations(tool_name)
            }

        recommendations = self._build_recommendations(
            action=decision["action"],
            result=execution["result"]
        )

        return {
            "success": True,
            "action": decision["action"],
            "message": self._build_success_message(decision["action"]),
            "decision": decision,
            "tools_used": [tool_name],
            "result": execution["result"],
            "recommendations": recommendations
        }

    def execute_tool(
        self,
        tool_name: str,
        parameters: dict,
        token: str | None = None
    ) -> dict:
        return self.tool_registry.execute(
            tool_name=tool_name,
            parameters=parameters,
            token=token
        )

    def list_tools(self) -> list[dict]:
        return self.tool_registry.list_tools()

    def _build_success_message(self, action: str) -> str:
        messages = {
            "calculate_pv_system": "Le dimensionnement photovoltaïque a été réalisé avec succès.",
            "get_solar_data": "Les données solaires ont été récupérées avec succès.",
            "simulate_system": "La simulation de monitoring a été générée avec succès.",
            "detect_anomalies": "L'analyse des anomalies a été effectuée avec succès.",
            "find_stores": "La recherche des magasins proches a été effectuée avec succès.",
            "calculate_roi": "Le retour sur investissement a été calculé avec succès."
        }

        return messages.get(action, "L'action demandée a été exécutée avec succès.")

    def _build_recommendations(self, action: str, result: dict | None) -> list[str]:
        if result is None:
            return []

        if action == "calculate_pv_system":
            return [
                "Vérifier que la surface disponible est suffisante pour les panneaux.",
                "Comparer plusieurs types de panneaux avant l'achat.",
                "Adapter la capacité batterie selon le besoin réel d'autonomie.",
                "Vérifier la compatibilité entre panneaux, batterie et onduleur."
            ]

        if action == "get_solar_data":
            return [
                "Utiliser les coordonnées exactes pour un résultat plus précis.",
                "Comparer les données solaires de plusieurs mois si possible."
            ]

        if action == "simulate_system":
            return [
                "Analyser les pics de consommation.",
                "Surveiller le niveau de batterie pendant les périodes de faible production.",
                "Tester plusieurs scénarios : normal, panne, surcharge et météo défavorable."
            ]

        if action == "detect_anomalies":
            return [
                "Vérifier les panneaux si la production baisse fortement.",
                "Contrôler la batterie si son niveau devient instable.",
                "Analyser la météo avant de conclure à une panne matérielle."
            ]

        if action == "find_stores":
            return [
                "Comparer les prix entre magasins physiques et sites e-commerce.",
                "Vérifier la garantie des équipements.",
                "Vérifier la disponibilité des panneaux, batteries et onduleurs."
            ]

        if action == "calculate_roi":
            return [
                "Comparer le ROI avec et sans batterie.",
                "Prendre en compte les coûts de maintenance.",
                "Vérifier le prix local de l'électricité."
            ]

        return []

    def _missing_data_recommendations(self, tool_name: str) -> list[str]:
        tool = self.tool_registry.get_tool(tool_name)

        if tool is None:
            return ["Vérifier le nom de l'outil demandé."]

        required_parameters = tool["required_parameters"]

        if not required_parameters:
            return ["Vérifier les données envoyées à l'agent."]

        return [
            "Veuillez fournir les informations suivantes : "
            + ", ".join(required_parameters)
        ]

    def _general_message(self) -> str:
        return (
            "Je peux vous aider à dimensionner une installation photovoltaïque, "
            "simuler son fonctionnement, détecter des anomalies ou rechercher des fournisseurs."
        )

    def _general_recommendations(self) -> list[str]:
        return [
            "Pour un dimensionnement, fournissez la consommation journalière, la surface disponible et la localisation.",
            "Pour le monitoring, fournissez la puissance installée, la consommation et la capacité batterie.",
            "Pour les magasins, fournissez la latitude et la longitude."
        ]