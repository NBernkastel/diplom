from typing import Annotated

from fastapi import APIRouter, Depends

from src.schemes.schemas import CardData
from src.services.topic_service import TopicService
from src.services.user_word_service import UserWordService
from src.services.word_service import WordService
from src.utils.dependenes.chroma_service_fabric import topic_service_fabric, subtopic_service_fabric
from src.utils.dependenes.user_word_fabric import user_word_service_fabric
from src.utils.dependenes.word_service_fabric import word_service_fabric

card_router_v1 = APIRouter(prefix="/api/v1/card")


@card_router_v1.post("/card/add_card", tags=["Cards"])
async def add_card(card_data: CardData,
                   user_words_service: Annotated[UserWordService, Depends(user_word_service_fabric)],
                   words_service: Annotated[WordService, Depends(word_service_fabric)],
                   topic_service: Annotated[TopicService, Depends(topic_service_fabric)],
                   subtopic_service: Annotated[TopicService, Depends(subtopic_service_fabric)]):
    card = await user_words_service.upload_user_word(card_data.new_word, card_data.user_id, words_service,
                                                     topic_service, subtopic_service)
    return card
