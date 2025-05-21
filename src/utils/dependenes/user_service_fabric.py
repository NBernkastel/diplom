from src.repositories.repositories import UserRepository
from src.services.user_service import UserService


def user_service_fabric():
    return UserService(UserRepository())