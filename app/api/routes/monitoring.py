from fastapi import APIRouter, status

from app.dependencies import DBSession, AuthToken
from app.schemas.monitoring import (
    MonitoringSimulationRequest,
    MonitoringSimulationResponse,
    MonitoringStatusResponse,
    AnomalyDetectionRequest,
    AnomalyDetectionResponse,
    AlertResponse,
    EnergyPredictionRequest,
    EnergyPredictionResponse,
)
from app.services.monitoring.monitoring_service import MonitoringService

router = APIRouter()


@router.post("/simulate", response_model=MonitoringSimulationResponse, status_code=status.HTTP_200_OK)
def simulate_monitoring(request: MonitoringSimulationRequest, db: DBSession, token: AuthToken):
    monitoring_service = MonitoringService(db=db)
    return monitoring_service.simulate_system(request=request, token=token)


@router.get("/status/{simulation_id}", response_model=MonitoringStatusResponse, status_code=status.HTTP_200_OK)
def get_system_status(simulation_id: int, db: DBSession, token: AuthToken):
    monitoring_service = MonitoringService(db=db)
    return monitoring_service.get_system_status(simulation_id=simulation_id, token=token)


@router.post("/detect-anomalies", response_model=AnomalyDetectionResponse, status_code=status.HTTP_200_OK)
def detect_anomalies(request: AnomalyDetectionRequest, db: DBSession, token: AuthToken):
    monitoring_service = MonitoringService(db=db)
    return monitoring_service.detect_anomalies(request=request, token=token)


@router.get("/alerts", response_model=list[AlertResponse], status_code=status.HTTP_200_OK)
def get_alerts(db: DBSession, token: AuthToken):
    monitoring_service = MonitoringService(db=db)
    return monitoring_service.get_alerts(token=token)


@router.post("/predict", response_model=EnergyPredictionResponse, status_code=status.HTTP_200_OK)
def predict_energy(request: EnergyPredictionRequest, db: DBSession, token: AuthToken):
    monitoring_service = MonitoringService(db=db)
    return monitoring_service.predict_energy(request=request, token=token)