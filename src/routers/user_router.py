import logging
from typing import Annotated
from fastapi import APIRouter, Depends
from src.database.models import  User
from src.schemes.schemas import UserCreateSchema, UserUpdateSchema
from src.services.user_service import UserService
from src.utils.dependenes.user_service_fabric import user_service_fabric
from src.utils.dependenes.user_word_fabric import user_word_service_fabric
from src.services.user_word_service import UserWordService

user_router_v1 = APIRouter(prefix="/api/v1/user")

logger = logging.getLogger("[ROUTER USER]")
logging.basicConfig(level=logging.INFO)


@user_router_v1.post("/add_user", tags=["User"])
async def add_user(user: UserCreateSchema,
                   user_service: Annotated[UserService, Depends(user_service_fabric)]):
    user: [User] = await user_service.add_user(user.model_dump())
    return user


@user_router_v1.get("/get_user_profile", tags=["User"])
async def get_user(chat_id: int,
                   user_service: Annotated[UserService, Depends(user_service_fabric)]):
    user: [User] = await user_service.get_user(chat_id)
    return user


@user_router_v1.get("/get_stats", tags=["User"])
async def get_user_stats(chat_id: int,
                         user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)]):
    stats: [User] = await user_words_service.get_stats(chat_id)
    return stats


@user_router_v1.post("/update_user", tags=["User"])
async def update_user_settings(chat_id: int, user_settings: UserUpdateSchema,
                               user_service: Annotated[UserService, Depends(user_service_fabric)]):
    settings: [User] = await user_service.update_settings(chat_id, user_settings)
    return settings


@user_router_v1.delete("/delete_user_profile", tags=["User"])
async def delete_user(chat_id: int,
                      user_service: Annotated[UserService, Depends(user_service_fabric)]):
    user: [User] = await user_service.gel_user(chat_id)
    return user