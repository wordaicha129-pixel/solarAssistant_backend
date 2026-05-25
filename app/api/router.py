from fastapi import APIRouter

from app.api.routes import auth, chat, agent, calculation, monitoring, solar, stores

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chatbot"])
api_router.include_router(agent.router, prefix="/agent", tags=["Agent"])
api_router.include_router(calculation.router, prefix="/calculation", tags=["Calculation"])
api_router.include_router(monitoring.router, prefix="/monitoring", tags=["Monitoring"])
api_router.include_router(solar.router, prefix="/solar", tags=["Solar Data"])
api_router.include_router(stores.router, prefix="/stores", tags=["Stores"])