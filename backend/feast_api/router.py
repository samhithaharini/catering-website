import hmac

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import JSONResponse

from . import config
from .chat_agent import ChatAgent
from .schemas import ChatInput, QuoteInput
from .services import QuoteService, QuoteStorageError


def create_router(service: QuoteService):
    router = APIRouter()
    chat_agent = ChatAgent()

    @router.get("/api/cron/notifications")
    def retry_notifications(authorization: str | None = Header(default=None)):
        expected = f"Bearer {config.CRON_SECRET}" if config.CRON_SECRET else ""
        if not expected or not hmac.compare_digest((authorization or "").encode(), expected.encode()):
            raise HTTPException(status_code=401, detail="Not authorized.")
        return {"processed": service.process_pending_notifications()}

    @router.get("/api/quotes")
    def quotes_get():
        raise HTTPException(status_code=405, detail="Use POST to submit a quote request.", headers={"Allow": "POST"})

    @router.post("/api/quotes", status_code=201)
    def create_quote(payload: QuoteInput):
        if payload.website:
            return JSONResponse({"accepted": True}, status_code=202)
        try:
            quote_id = service.create_quote(payload)
        except QuoteStorageError:
            raise HTTPException(status_code=500, detail="The enquiry could not be saved. Please try again.") from None
        if config.IS_VERCEL:
            try:
                service.send_notification_for_quote(quote_id)
            except Exception:
                config.logger.exception("Could not process notification for saved quote %s", quote_id)
        return {"id": quote_id, "accepted": True}

    @router.post("/api/chat")
    async def chat_reply(payload: ChatInput):
        history = [item.model_dump() for item in payload.history]
        return await chat_agent.reply(payload.message, history)

    return router
