import hmac
from fastapi import Header, HTTPException, status

from app.config import settings


def verify_widget_token(x_widget_token: str | None = Header(default=None)) -> None:
    if not x_widget_token or not hmac.compare_digest(x_widget_token, settings.widget_token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Widget-Token",
        )