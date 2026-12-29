"""
Autenticación de los webhooks (Apple Shortcuts).

El atajo no puede renovar un JWT, así que usa un token fijo en el header
X-Webhook-Token. Las transacciones se asignan al usuario WEBHOOK_USER_EMAIL.
"""
import os
import secrets
from typing import Optional

from fastapi import Depends, Header, HTTPException
from sqlmodel import Session, select

from app.db.models import Usuario
from app.db.session import get_session


def get_webhook_user(
    x_webhook_token: Optional[str] = Header(default=None),
    session: Session = Depends(get_session),
) -> Usuario:
    esperado = os.getenv("WEBHOOK_TOKEN", "")
    correo = os.getenv("WEBHOOK_USER_EMAIL", "")
    if len(esperado) < 32 or not correo:
        raise HTTPException(status_code=503, detail="Webhooks no configurados")
    if not x_webhook_token or not secrets.compare_digest(x_webhook_token.encode(), esperado.encode()):
        raise HTTPException(status_code=401, detail="Token de webhook inválido")
    usuario = session.exec(select(Usuario).where(Usuario.correo == correo)).first()
    if not usuario:
        raise HTTPException(status_code=503, detail="El usuario del webhook no existe")
    return usuario
