from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.routers.card_router import card_router_v1
from src.routers.topic_router import topic_router_v1
from src.routers.user_router import user_router_v1
from src.routers.user_word_router import user_word_router_v1

app = FastAPI()

origins = [
    "http://localhost:5173",
    "https://localhost:5173",
    "http://localhost",
    "http://localhost:8001",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router_v1)
app.include_router(topic_router_v1)
app.include_router(user_word_router_v1)
app.include_router(card_router_v1)
