from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.schemas.agent import AgentRequest
from app.services.agent.agent_service import AgentService

router = APIRouter()

@router.post("/chat")

def chat(
    request: AgentRequest,
    db: Session = Depends(get_db)
):

    agent = AgentService(db) 

    result = agent.run(request)

    return result