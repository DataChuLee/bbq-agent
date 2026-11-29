import os
import secrets
from typing import Annotated

from fastapi import Depends, Header, Request

from api.exceptions import AppError
from api.services.knowledge import KnowledgeService
from api.services.message import MessageService
from api.services.response import ResponseService
from api.services.session import SessionService


def _session_svc(request: Request) -> SessionService:
    return request.app.state.session_svc


def _message_svc(request: Request) -> MessageService:
    return request.app.state.message_svc


def _response_svc(request: Request) -> ResponseService:
    return request.app.state.response_svc


def _knowledge_svc(request: Request) -> KnowledgeService:
    return request.app.state.knowledge_svc


def require_admin_token(
    x_admin_token: Annotated[str, Header()] = "",
) -> None:
    # 토큰을 설정하지 않은 배포에서 관리 API가 열리지 않도록, 값이 없으면 항상 거절한다.
    expected = os.getenv("ADMIN_API_TOKEN", "").strip()
    if not expected or not secrets.compare_digest(
        x_admin_token.encode(), expected.encode()
    ):
        raise AppError("ADMIN_TOKEN_REQUIRED", "Admin token is missing or invalid", 403)


SessionServiceDep = Annotated[SessionService, Depends(_session_svc)]
MessageServiceDep = Annotated[MessageService, Depends(_message_svc)]
ResponseServiceDep = Annotated[ResponseService, Depends(_response_svc)]
KnowledgeServiceDep = Annotated[KnowledgeService, Depends(_knowledge_svc)]
