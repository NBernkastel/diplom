from src.database.models import User
from src.schemes.schemas import UserCreateSchema, UserUpdateSchema
from src.utils.repository import AbstractRepository


class UserService:
    def __init__(self, repo: AbstractRepository):
        self.repo = repo

    async def add_user(self, user: UserCreateSchema):
        return await self.repo.add_one(user)

    async def get_user(self, chat_id: int):
        return await self.repo.get_one([User.chat_id == chat_id])

    async def gel_user(self, chat_id: int):
        return await self.repo.delete_one([User.chat_id == chat_id])

    async def update_settings(self, chat_id: int, update_val:UserUpdateSchema):
        return await self.repo.update_one([User.chat_id == chat_id], update_val.model_dump())