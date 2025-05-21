import logging
from celery.exceptions import MaxRetriesExceededError
from src.config.celery_app import app
from src.services.audio_service import AudioService
from src.utils.dependenes.chroma_service_fabric import topic_service_fabric, subtopic_service_fabric
from src.utils.dependenes.user_word_fabric import user_word_service_fabric
from src.utils.dependenes.word_service_fabric import word_service_fabric

logger = logging.getLogger("[CELERY TASKS WORDS]")
logging.basicConfig(level=logging.INFO)


@app.task(bind=True, name="upload_audio", max_retries=2)
def upload_audio_task(self, path: str, user_id: str):
    user_word_service = user_word_service_fabric()
    word_service = word_service_fabric()
    topic_service = topic_service_fabric()
    subtopic_service = subtopic_service_fabric()
    try:
        result = AudioService.upload_audio(path, user_id, user_word_service, word_service, topic_service,
                                           subtopic_service)

        if not result:
            raise self.retry(countdown=5)

        return 'Загрузка аудио окончена'

    except MaxRetriesExceededError:
        return 'Возникла ошибка загрузки аудио'
