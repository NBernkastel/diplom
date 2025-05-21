import os
import uuid
import logging
from pydub import AudioSegment
from datetime import datetime
from typing import Annotated, List
from fastapi import APIRouter, File, UploadFile, Depends
from src.config.instance import UPLOAD_DIR
from src.database.models import UserWord, User
from src.schemes.schemas import Audio, UserWordDumpSchema, WordIdSchema, UserCreateSchema, UserUpdateSchema
from src.services.user_service import UserService
from src.utils.dependenes.file_service_fabric import file_service_fabric
from src.utils.dependenes.user_service_fabric import user_service_fabric
from src.utils.dependenes.user_word_fabric import user_word_service_fabric
from src.services.audio_service import AudioService
from src.services.file_service import FileService
from src.services.user_word_service import UserWordService
from src.celery.tasks import upload_audio_task

user_router_v1 = APIRouter(prefix="/api/v1/user")

logger = logging.getLogger("[ROUTER WORDS]")
logging.basicConfig(level=logging.INFO)


@user_router_v1.post("/words/add_user", tags=["User"])
async def add_user(user: UserCreateSchema,
                   user_service: Annotated[UserService, Depends(user_service_fabric)]):
    user: [User] = await user_service.add_user(user.model_dump())
    return user


@user_router_v1.get("/words/get_user_profile", tags=["User"])
async def get_user(chat_id: int,
                   user_service: Annotated[UserService, Depends(user_service_fabric)]):
    user: [User] = await user_service.get_user(chat_id)
    return user


@user_router_v1.get("/words/get_stats", tags=["User"])
async def get_user_stats(chat_id: int,
                         user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)]):
    stats: [User] = await user_words_service.get_stats(chat_id)
    return stats


@user_router_v1.post("/words/update_user", tags=["User"])
async def update_user_settings(chat_id: int, user_settings: UserUpdateSchema,
                               user_service: Annotated[UserService, Depends(user_service_fabric)]):
    settings: [User] = await user_service.update_settings(chat_id, user_settings)
    return settings


@user_router_v1.delete("/words/delete_user_profile", tags=["User"])
async def delete_user(chat_id: int,
                      user_service: Annotated[UserService, Depends(user_service_fabric)]):
    user: [User] = await user_service.gel_user(chat_id)
    return user


@user_router_v1.get("/words/get_words", tags=["User Words"])
async def get_user_words(user_id: int,
                         user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)]):
    user_words: [UserWord] = await user_words_service.get_user_words(user_id)
    return user_words


@user_router_v1.delete("/words/delete_word", tags=["User Words"])
async def delete_user_word(word_id: int,
                           user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)]):
    user_words: [UserWord] = await user_words_service.delete_user_word(word_id)
    return user_words


@user_router_v1.get("/words/study", response_model=UserWordDumpSchema | None, tags=["User Words"])
async def get_user_words_for_study(user_id: int,
                                   user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)],
                                   topic_name: str | None = None):
    words_for_study = await user_words_service.get_user_words_for_study(user_id=user_id, topic_name=topic_name)
    if not words_for_study:
        return None
    return words_for_study


@user_router_v1.post("/words/study", response_model=WordIdSchema, tags=["User Words"])
async def complete_user_words_learning(user_id: int, schema: WordIdSchema, user_words_service: Annotated[
    UserWordService, Depends(user_word_service_fabric)]):
    await user_words_service.update_progress_word(user_id=user_id, word_id=schema.word_id)
    return schema


@user_router_v1.post("/audio", response_model=Audio, tags=["User Words"])
async def upload_audio(
        user_id: int,
        file: Annotated[UploadFile, File(description="A file read as UploadFile")],
        file_service: Annotated[FileService, Depends(file_service_fabric)]
) -> Audio:
    filename = file.filename
    _, extension = os.path.splitext(filename)
    uploaded_at = datetime.now()

    filedata = await file.read()

    audio_name = f'audio_{uuid.uuid4()}{extension}'
    destination = UPLOAD_DIR / audio_name

    try:
        await file_service.add_file(destination, filedata)

        duration = int(len(AudioSegment.from_file(file=destination)) / 1000)

        logger.info(f'DURATION: {duration}')

    except Exception as e:
        logger.info(e)

    if extension != ".wav":
        title = f'{os.path.splitext(audio_name)[0]}_converted.wav'
        filepath = AudioService.convert_audio(path=destination, title=title)
        await file_service.delete_file(destination)

    else:
        filepath = destination

    response = Audio(
        filename=filename,
        extension=extension,
        filepath=filepath,
        uploaded_at=uploaded_at,
    )

    upload_audio_task.apply_async((filepath, user_id), countdown=1)

    return response
