from __future__ import annotations
from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import PlainTextResponse, Response
from starlette.types import ASGIApp, Message, Receive, Scope, Send
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

from src.services.user_service import verify_token

class HttpMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        try:
            if scope["type"] != "http":
                await self.app(scope, receive, send)
                return
            
            method = scope["method"]
            headers = MutableHeaders(scope=scope)

            if method != "OPTIONS":
                requested_token = headers.get("Authorization")
                is_token_valid, email = await verify_token(requested_token.__str__())
                
                if is_token_valid:
                    headers["email"] = str(email)
                else:
                    response = PlainTextResponse(
                        status_code = 401,
                        content = "Invalid credentials",
                        media_type = "text/pain")
                    await response(scope, receive, send)
                    return
                
            await self.app(scope, receive, send)
            
        except Exception as e:
            print(e)
