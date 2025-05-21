from pathlib import Path
from typing import Optional, Union, List
from datetime import datetime
from pydantic import BaseModel, Field


class Audio(BaseModel):
    filename: str
    extension: str
    filepath: Union[str, Path]
    uploaded_at: datetime


class UserCreateSchema(BaseModel):
    chat_id: int


class UserUpdateSchema(BaseModel):
    difficulty: int
    new_card_per_day: int


class WordIdSchema(BaseModel):
    word_id: List[int]


class WordDumpSchema(BaseModel):
    id: int
    enValue: str
    ruValue: str
    subtopic: Optional[str]
    audioLink: Optional[str]
    pictureLink: Optional[str]

    class Config:
        from_attributes = True


class UserWordDumpSchema(BaseModel):
    word: WordDumpSchema
    user_id: int
    progress: int
    study_day: datetime
    id: int

    class Config:
        from_attributes = True


class Topic(BaseModel):
    id: int = Field(examples=[1])
    title: str = Field(examples=["Animal"])

    class Config:
        from_attributes = True


class CardData(BaseModel):
    new_word: dict[str,str] = Field(examples=[{"enValue": "home", "ruValue": "gggg"}])
    user_id: int
