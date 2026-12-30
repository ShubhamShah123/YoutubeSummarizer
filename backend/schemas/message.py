from pydantic import BaseModel
from typing import Literal

class MessageRequest(BaseModel):
    message: str

class MessageResponse(BaseModel):
    id: str
    video_id: str
    role: Literal["user", "assistant"]
    content: str