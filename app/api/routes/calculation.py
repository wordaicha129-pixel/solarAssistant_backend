from fastapi import APIRouter, status

from app.dependencies import DBSession, AuthToken
from app.schemas.calculation import (
    CalculationRequest,
    CalculationResponse,
    PanelEstimationRequest,
    PanelEstimationResponse,
    BatteryEstimationRequest,
    BatteryEstimationResponse,
    InverterEstimationRequest,
    InverterEstimationResponse,
    CostEstimationRequest,
    CostEstimationResponse,
    ROIRequest,
    ROIResponse,
)
from app.services.calculation.calculation_service import CalculationService

router = APIRouter()


@router.post("/", response_model=CalculationResponse, status_code=status.HTTP_200_OK)
def calculate_pv_system(request: CalculationRequest, db: DBSession, token: AuthToken):
    calculation_service = CalculationService(db=db)
    return calculation_service.calculate_complete_system(request=request, token=token)


@router.post("/panels", response_model=PanelEstimationResponse, status_code=status.HTTP_200_OK)
def estimate_panels(request: PanelEstimationRequest):
    calculation_service = CalculationService()
    return calculation_service.estimate_panels(request)


@router.post("/batteries", response_model=BatteryEstimationResponse, status_code=status.HTTP_200_OK)
def estimate_batteries(request: BatteryEstimationRequest):
    calculation_service = CalculationService()
    return calculation_service.estimate_batteries(request)


@router.post("/inverter", response_model=InverterEstimationResponse, status_code=status.HTTP_200_OK)
def estimate_inverter(request: InverterEstimationRequest):
    calculation_service = CalculationService()
    return calculation_service.estimate_inverter(request)


@router.post("/cost", response_model=CostEstimationResponse, status_code=status.HTTP_200_OK)
def estimate_cost(request: CostEstimationRequest):
    calculation_service = CalculationService()
    return calculation_service.estimate_cost(request)


@router.post("/roi", response_model=ROIResponse, status_code=status.HTTP_200_OK)
def calculate_roi(request: ROIRequest):
    calculation_service = CalculationService()
    return calculation_service.calculate_roi(request)