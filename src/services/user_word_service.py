import logging
from datetime import datetime, date, timedelta
from typing import Dict, List, Tuple

from sqlalchemy import cast, Date

from src.config.instance import MINIO_BUCKET_VOICEOVER, MINIO_BUCKET_PICTURE
from src.database.models import UserWord
from src.services.minio_uploader import MinioUploader
from src.services.services_config import mc
from src.services.topic_service import TopicService
from src.services.word_service import WordService
from src.utils.repository import AbstractRepository

logger = logging.getLogger("[SERVICES WORDS]")
logging.basicConfig(level=logging.INFO)


class UserWordService:
    def __init__(self, repo: AbstractRepository):
        self.repo = repo

    async def get_user_words(self, user_id: int):
        return await self.repo.get_all_by_filter([UserWord.user_id == user_id], UserWord.progress.desc())

    async def get_user_word(self, user_id: int, word_id: int) -> UserWord:
        try:
            user_word: UserWord = await self.repo.get_one([UserWord.user_id == user_id, UserWord.word_id == word_id])
            return user_word

        except BaseException as e:
            logger.info(f'[GET USER WORD] ERROR: {e}')

    async def get_user_words_for_study(self, user_id: int, topic_name: str | None):
        try:
            if not topic_name:
                user_words = await self.repo.get_all_by_filter(
                    [UserWord.user_id == user_id, cast(UserWord.study_day, Date) <= date.today()],
                    UserWord.latest_study.desc())
            else:
                user_words = await self.repo.get_all_by_filter(
                    [UserWord.user_id == user_id, cast(UserWord.study_day, Date) <= date.today()], UserWord.progress.desc())
                user_words = [user_word for user_word in user_words if user_word.word.subtopic == topic_name]
            return user_words[0]
        except BaseException as e:
            logger.info(f'[GET USER WORDS FOR STUDY] ERROR: {e}')

    async def update_progress_word(self, user_id: int, word_id: List[int]):
        try:
            time_now = datetime.now()
            user_word = await self.repo.get_one([UserWord.user_id == user_id, UserWord.id == word_id[0]])
            print(word_id)
            if user_word.progress != 0:
                next_progress = user_word.progress * word_id[1]
            else:
                next_progress = word_id[1]
            await self.repo.update_one([UserWord.user_id == user_id, UserWord.id == word_id[0]],
                                       {'latest_study': time_now, 'progress': next_progress,
                                        'study_day': time_now + timedelta(days=next_progress)})
        except BaseException as e:
            logger.info(f'[UPLOAD USER WORD] ERROR: {e}')

    async def upload_user_word(self, new_word: dict, user_id: int, word_service: WordService,
                               topic_service: TopicService, subtopic_service: TopicService) -> bool:
        try:
            en_value = new_word.get('enValue', None)
            ru_value = new_word.get('ruValue', None)

            is_new = False

            word = await word_service.get_word(en_value=en_value)

            if not word:
                topic_title = await topic_service.check_word(en_value)
                logger.info('cheked')
                logger.info(f"[UPLOAD USER WORD] topic_title: {topic_title}")

                subtopic_title = await subtopic_service.check_word(en_value)
                logger.info(f"[UPLOAD USER WORD] subtopic_title: {subtopic_title}")
                word = await word_service.upload_new_word(en_value=en_value, ru_value=ru_value, topic_title=topic_title,
                                                          subtopic_title=subtopic_title)
                is_new = True
            user_word = await self.get_user_word(user_id=user_id, word_id=word.id)
            if not user_word:
                await self.repo.add_one({'word_id': word.id, 'user_id': user_id})

            return is_new
        except BaseException as e:
            logger.info(f'[UPLOAD USER WORD] ERROR: {e}')

    async def upload_user_words(self, user_words: list[dict], user_id: int, word_service: WordService,
                                topic_service: TopicService, subtopic_service: TopicService) -> bool:
        try:
            found_voiceover_bucket = mc.bucket_exists(MINIO_BUCKET_VOICEOVER)
            if not found_voiceover_bucket:
                MinioUploader.create_bucket(MINIO_BUCKET_VOICEOVER)

            found_picture_bucket = mc.bucket_exists(MINIO_BUCKET_PICTURE)
            if not found_picture_bucket:
                MinioUploader.create_bucket(MINIO_BUCKET_PICTURE)

            new_words = 0
            all_words = len(user_words)

            for user_word in user_words:
                is_new = await self.upload_user_word(user_word, user_id, word_service, topic_service, subtopic_service)
                if is_new:
                    new_words += 1

            return True

        except BaseException as e:
            logger.info(f'[UPLOAD USER WORDS] ERROR: {e}')

    async def delete_user_word(self, word_id: int):
        return await self.repo.delete_one([UserWord.word_id == word_id])

    async def get_stats(self, chat_id: int):
        user_words: List[UserWord] = await self.repo.get_all_by_filter([UserWord.user_id == chat_id],
                                                                       UserWord.latest_study.desc())
        known_words = [user_word for user_word in user_words if user_word.progress > 30]
        return {
            "words": len(user_words),
            "known_words": len(known_words)
        }
