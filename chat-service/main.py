from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from dotenv import load_dotenv
import os

from src.routers import chat_router
from src.middlewares.http_middleware import HttpMiddleware
from src.dependency_injection.containers import Container

load_dotenv()
origins = os.environ["CORS_ALLOWED_HOSTS"].split(',') if os.environ["CORS_ALLOWED_HOSTS"] else []

@asynccontextmanager
async def lifespan(app: FastAPI):
    await start()
    yield
    await shutdown()

async def start():
    print("Website is starting!")

async def shutdown():
    print("Website is shutting down!")

app = FastAPI(lifespan=lifespan)
container = Container()

app.add_middleware(
    CORSMiddleware,
    allow_origins = origins,
    allow_methods = ["*"],
    allow_headers = ["*"])
app.add_middleware(HttpMiddleware)
app.include_router(chat_router.router)

#Root route
@app.get("/")
async def main():
    return { "message": "Learning python" }

#Health route
@app.get("/health")
async def health():
    return datetime.now()
