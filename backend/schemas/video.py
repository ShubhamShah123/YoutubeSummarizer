from pydantic import BaseModel
from typing import Literal

class VideoRequest(BaseModel):
    url: str

class VideoResponse(BaseModel):
    id: str
    status: Literal["processing", "ready", "failed"]
    title: str = ""
    channel: str = ""
    duration: int = 0
    upload_date: str = ""
    thumbnail: str = ""
    summary: str = ""
    error: str = ""