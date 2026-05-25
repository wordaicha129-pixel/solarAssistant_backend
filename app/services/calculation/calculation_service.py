import math

from sqlalchemy.orm import Session

from app.models.simulation_result import SimulationResult
from app.schemas.calculation import (
    BatteryEstimationRequest,
    CableSizingRequest,
    CableSizingResponse,
    CalculationRequest,
    CostEstimationRequest,
    InverterEstimationRequest,
    PanelEstimationRequest,
    ROIRequest,
)
from app.schemas.solar import SolarDataRequest
from app.services.calculation.battery_service import BatteryService
from app.services.calculation.inverter_service import InverterService
from app.services.calculation.panel_service import PanelService
from app.services.calculation.pricing_service import PricingService
from app.services.calculation.roi_service import ROIService
from app.services.calculation.solar_service import SolarService
from app.services.calculation.store_recommendation_service import StoreRecommendationService


class CalculationService:
    def __init__(self, db: Session | None = None):
        self.db = db
        self.solar_service = SolarService()
        self.panel_service = PanelService()
        self.battery_service = BatteryService()
        self.inverter_service = InverterService()
        self.pricing_service = PricingService()
        self.roi_service = ROIService()
        self.store_service = StoreRecommendationService()

    def calculate_complete_system(
        self,
        request: CalculationRequest,
        token: str | None = None
    ) -> dict:
        solar_data = self.solar_service.get_solar_data(
            SolarDataRequest(
                city=request.city,
                latitude=request.latitude,
                longitude=request.longitude
            )
        )

        panel_result = self.estimate_panels(
            PanelEstimationRequest(
                daily_consumption_kwh=request.daily_consumption_kwh,
                panel_power_w=450,
                peak_sun_hours=solar_data.peak_sun_hours,
                performance_ratio=0.75,
                shade_factor=request.shade_factor,
                available_area_m2=request.available_area_m2,
                panel_area_m2=2.0
            )
        )

        battery_result = self.estimate_batteries(
            BatteryEstimationRequest(
                daily_consumption_kwh=request.daily_consumption_kwh,
                autonomy_days=request.autonomy_days,
                battery_voltage=48,
                dod=0.8,
                battery_efficiency=0.9,
                installation_type=request.installation_type
            )
        )

        inverter_result = self.estimate_inverter(
            InverterEstimationRequest(
                total_panel_power_kwp=panel_result.total_power_kwp,
                max_load_kw=None,
                margin=1.25
            )
        )

        battery_count = self._estimate_battery_count(
            required_capacity_kwh=battery_result.required_capacity_kwh
        )

        cost_result = self.estimate_cost(
            CostEstimationRequest(
                panel_count=panel_result.panel_count,
                panel_unit_price=1500,
                battery_count=battery_count,
                battery_unit_price=3000,
                inverter_count=1,
                inverter_unit_price=5000,
                installation_cost=3000,
                cable_cost=800 if request.distance_to_load_m else 500,
                maintenance_cost=0
            )
        )

        annual_production = panel_result.estimated_daily_production_kwh * 365

        roi_result = self.calculate_roi(
            ROIRequest(
                total_cost=cost_result.total_cost,
                annual_production_kwh=annual_production,
                electricity_price=1.5,
                annual_maintenance_cost=300
            )
        )

        cable_result = None

        if request.distance_to_load_m:
            current_a = self._estimate_current(
                power_kw=inverter_result.recommended_power_kw,
                voltage=220
            )

            cable_result = self.calculate_cable_section(
                CableSizingRequest(
                    length_m=request.distance_to_load_m,
                    current_a=current_a,
                    voltage_drop_v=6.6,
                    conductivity=56
                )
            )

        recommendations = self._build_recommendations(
            request=request,
            panel_result=panel_result,
            battery_result=battery_result,
            inverter_result=inverter_result,
            cost_result=cost_result,
            roi_result=roi_result,
            cable_result=cable_result
        )

        assumptions = [
            "Puissance panneau utilisée : 450 W.",
            "Performance ratio utilisé : 0.75.",
            "Rendement batterie utilisé : 0.9.",
            "DOD batterie utilisé : 0.8.",
            "Prix d'électricité utilisé : 1.5 DH/kWh.",
            "Les résultats sont des estimations pour un projet académique."
        ]

        result = {
            "success": True,
            "message": "Dimensionnement photovoltaïque réalisé avec succès.",
            "solar_data": solar_data.model_dump(),
            "panels": panel_result.model_dump(),
            "battery": battery_result.model_dump(),
            "inverter": inverter_result.model_dump(),
            "cost": cost_result.model_dump(),
            "roi": roi_result.model_dump(),
            "cable": cable_result.model_dump() if cable_result else None,
            "stores": [],
            "recommendations": recommendations,
            "assumptions": assumptions
        }

        self._save_simulation_result(request, result)

        return result

    def estimate_panels(self, request: PanelEstimationRequest):
        return self.panel_service.estimate_panels(request)

    def estimate_batteries(self, request: BatteryEstimationRequest):
        return self.battery_service.estimate_battery(request)

    def estimate_inverter(self, request: InverterEstimationRequest):
        return self.inverter_service.estimate_inverter(request)

    def estimate_cost(self, request: CostEstimationRequest):
        return self.pricing_service.estimate_cost(request)

    def calculate_roi(self, request: ROIRequest):
        return self.roi_service.calculate_roi(request)

    def calculate_cable_section(self, request: CableSizingRequest) -> CableSizingResponse:
        section = (
            2
            * request.length_m
            * request.current_a
        ) / (
            request.conductivity
            * request.voltage_drop_v
        )

        recommended_section = self._nearest_standard_section(section)

        return CableSizingResponse(
            cable_section_mm2=round(section, 2),
            recommended_standard_section_mm2=recommended_section
        )

    def _nearest_standard_section(self, section: float) -> float:
        standards = [1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120]

        for standard in standards:
            if standard >= section:
                return standard

        return standards[-1]

    def _estimate_battery_count(self, required_capacity_kwh: float) -> int:
        if required_capacity_kwh <= 0:
            return 0

        default_battery_capacity_kwh = 2.4

        return math.ceil(required_capacity_kwh / default_battery_capacity_kwh)

    def _estimate_current(self, power_kw: float, voltage: float) -> float:
        return (power_kw * 1000) / voltage

    def _build_recommendations(
        self,
        request,
        panel_result,
        battery_result,
        inverter_result,
        cost_result,
        roi_result,
        cable_result
    ) -> list[str]:
        recommendations = []

        if not panel_result.is_area_sufficient:
            recommendations.append(
                "La surface disponible semble insuffisante. Il faut choisir des panneaux plus puissants ou réduire la consommation couverte."
            )

        if request.installation_type.lower() == "off-grid" and not battery_result.battery_needed:
            recommendations.append(
                "Pour une installation off-grid, une batterie est normalement indispensable."
            )

        if battery_result.battery_needed:
            recommendations.append(
                "La batterie doit être choisie avec une profondeur de décharge adaptée pour augmenter sa durée de vie."
            )

        if roi_result.roi_years > 10:
            recommendations.append(
                "Le ROI est long. Il est conseillé d'optimiser le coût du matériel ou d'augmenter l'autoconsommation."
            )

        if request.shade_factor < 0.8:
            recommendations.append(
                "L'ombrage réduit fortement la production. Il faut éviter les zones proches des arbres ou bâtiments hauts."
            )

        if cable_result:
            recommendations.append(
                f"Section câble recommandée : {cable_result.recommended_standard_section_mm2} mm²."
            )

        recommendations.append(
            "Comparer plusieurs fournisseurs avant l'achat du matériel."
        )

        return recommendations

    def _save_simulation_result(self, request: CalculationRequest, result: dict) -> None:
        if self.db is None:
            return

        try:
            simulation = SimulationResult(
                simulation_type="dimensioning",
                city=request.city,
                latitude=request.latitude,
                longitude=request.longitude,
                daily_consumption_kwh=request.daily_consumption_kwh,
                available_area_m2=request.available_area_m2,
                budget=request.budget,
                autonomy_days=request.autonomy_days,
                installation_type=request.installation_type,
                orientation=request.orientation,
                tilt_angle=request.tilt_angle,
                shade_factor=request.shade_factor,
                roof_type=request.roof_type,
                distance_to_load_m=request.distance_to_load_m,
                ghi=result["solar_data"].get("ghi"),
                dni=result["solar_data"].get("dni"),
                temperature_avg=result["solar_data"].get("temperature_avg"),
                peak_sun_hours=result["solar_data"].get("peak_sun_hours"),
                panel_count=result["panels"].get("panel_count"),
                panel_power_w=result["panels"].get("panel_power_w"),
                total_power_kwp=result["panels"].get("total_power_kwp"),
                estimated_daily_production_kwh=result["panels"].get("estimated_daily_production_kwh"),
                required_area_m2=result["panels"].get("required_area_m2"),
                battery_capacity_kwh=result["battery"].get("required_capacity_kwh"),
                battery_capacity_ah=result["battery"].get("required_capacity_ah"),
                battery_needed=str(result["battery"].get("battery_needed")),
                inverter_power_kw=result["inverter"].get("recommended_power_kw"),
                total_cost=result["cost"].get("total_cost"),
                annual_saving=result["roi"].get("annual_saving"),
                roi_years=result["roi"].get("roi_years"),
                cable_section_mm2=result["cable"].get("recommended_standard_section_mm2")
                if result.get("cable")
                else None,
                input_data=request.model_dump(),
                solar_data=result.get("solar_data"),
                panels_result=result.get("panels"),
                battery_result=result.get("battery"),
                inverter_result=result.get("inverter"),
                cost_result=result.get("cost"),
                roi_result=result.get("roi"),
                cable_result=result.get("cable"),
                stores_result=result.get("stores"),
                recommendations=result.get("recommendations"),
                assumptions=result.get("assumptions"),
                status="completed"
            )

            self.db.add(simulation)
            self.db.commit()

        except Exception:
            self.db.rollback()