from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from aiogram import Bot, Dispatcher, types

from app.core.config import settings
from app.bot.handlers import start, quiz, payment

from app.core.tunnel import tunnel_manager

# Bot va Dispatcher antimalarial
bot = Bot(token=settings.BOT_TOKEN)
dp = Dispatcher()

dp.include_router(start.router)
dp.include_router(quiz.router)
dp.include_router(payment.router)

@asynccontextmanager
async def lifespan(_app: FastAPI):
    if settings.IS_LOCAL:
        tunnel_manager.start_tunnel()
    await bot.set_webhook(
        url=settings.WEBHOOK_URL,
        drop_pending_updates=True,
        secret_token=settings.WEBHOOK_SECRET_KEY
    )
    yield
    if settings.IS_LOCAL:
        tunnel_manager.stop_tunnel()

app = FastAPI(lifespan=lifespan)

@app.post("/gipsofila/bot/webhook/")
async def bot_webhook(request: Request):
    update = types.Update.model_validate(await request.json(), context={"bot": bot})
    await dp.feed_update(bot, update)
    return {"ok": True}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
