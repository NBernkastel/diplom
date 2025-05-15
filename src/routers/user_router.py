import os
import uuid
import logging
from pydub import AudioSegment
from datetime import datetime
from typing import Annotated, List
from fastapi import APIRouter, File, UploadFile, Depends
from src.config.instance import UPLOAD_DIR
from src.database.models import UserWord
from src.schemes.schemas import Audio, UserWordDumpSchema, YoutubeLink, WordIdSchema
from src.utils.dependenes.file_service_fabric import file_service_fabric
from src.utils.dependenes.user_word_fabric import user_word_service_fabric
from src.services.audio_service import AudioService
from src.services.file_service import FileService
from src.services.user_word_service import UserWordService
from src.celery.tasks import upload_audio_task, upload_youtube_task

user_router_v1 = APIRouter(prefix="/api/v1/user")

logger = logging.getLogger("[ROUTER WORDS]")
logging.basicConfig(level=logging.INFO)


# response_model=List[UserWordDumpSchema]
@user_router_v1.get("/words/get_words", tags=["User Words"])
async def get_user_words(user_id: str,
                         user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)]):
    user_words: [UserWord] = await user_words_service.get_user_words(user_id)
    return user_words


@user_router_v1.get("/words/study", response_model=UserWordDumpSchema | None, tags=["User Words"])
async def get_user_words_for_study(user_id: str,
                                   user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)],
                                   topic_id: int | None = None):
    words_for_study = await user_words_service.get_user_words_for_study(user_id=user_id, topic_id=topic_id)
    if not words_for_study:
        return None
    return words_for_study


@user_router_v1.post("/words/study", response_model=WordIdSchema, tags=["User Words"])
async def complete_user_words_learning(user_id: str, schema: WordIdSchema, user_words_service: Annotated[
    UserWordService, Depends(user_word_service_fabric)]):
    await user_words_service.update_progress_word(user_id=user_id, word_id=schema.word_id)
    return schema


@user_router_v1.post("/audio", response_model=Audio, tags=["User Words"])
async def upload_audio(
        user_id: str,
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


@user_router_v1.post("/youtube", response_model=YoutubeLink, tags=["User Words"])
async def upload_youtube_video(user_id: str, schema: YoutubeLink):
    upload_youtube_task.apply_async((schema.link, user_id,), countdown=1)
    return schema
