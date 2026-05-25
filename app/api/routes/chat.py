from fastapi import APIRouter, status

from app.dependencies import DBSession, AuthToken
from app.schemas.chat import ChatRequest, ChatResponse, ChatHistoryResponse
from app.services.llm.llm_service import LLMService
from app.services.rag.retriever import RAGRetriever

router = APIRouter()


@router.post("/", response_model=ChatResponse, status_code=status.HTTP_200_OK)
def chat_with_assistant(request: ChatRequest, db: DBSession, token: AuthToken):
    llm_service = LLMService(db=db)
    return llm_service.generate_response(request=request, token=token)


@router.get("/history", response_model=list[ChatHistoryResponse])
def get_chat_history(db: DBSession, token: AuthToken):
    llm_service = LLMService(db=db)
    return llm_service.get_chat_history(token=token)


@router.delete("/history", status_code=status.HTTP_200_OK)
def clear_chat_history(db: DBSession, token: AuthToken):
    llm_service = LLMService(db=db)
    return llm_service.clear_chat_history(token=token)


@router.post("/rag/build")
def build_rag_index():
    retriever = RAGRetriever()
    return retriever.build_index()