import json
from pathlib import Path

from backend.schemas.video import VideoResponse
from backend.schemas.message import MessageResponse

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"


VIDEOS_FILE = DATA_DIR / "videos.json"
MESSAGES_DIR = DATA_DIR / "messages"

DATA_DIR.mkdir(parents=True, exist_ok=True)
MESSAGES_DIR.mkdir(parents=True, exist_ok=True)

# Video persistent.
def load_videos() -> dict [str, VideoResponse]:
    """
    Loads videos records from videos.json
    """
    if not VIDEOS_FILE.exists(): return {}

    with open(VIDEOS_FILE, "r", encoding="utf-8") as file:
        stored_videos = json.load(file)

    return { video["id"]: VideoResponse(**video) for video in stored_videos }

def save_videos(videos: dict[str, VideoResponse]):
    """
    Saves videos to videos.json
    """
    video_data = [video.model_dump() for video in videos.values()]
    temp_file = VIDEOS_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(video_data, file, indent=4, ensure_ascii=False)

    temp_file.replace(VIDEOS_FILE)


# Message Persistent.
def load_messages(video_id: str) -> list[MessageResponse]:
    """
    Loading the message history for a particular video id
    """
    message_file = MESSAGES_DIR / f"{video_id}.json"

    if not message_file.exists(): return []

    with open(message_file, "r", encoding="utf-8") as file:
        content = file.read().strip()

    if not content: return []

    stored_message = json.loads(content)

    return [MessageResponse(**message) for message in stored_message]

def save_messages(video_id: str, messages: list[MessageResponse]):
    """
    Saving the messages for the particular video.
    """
    message_data = [message.model_dump() for message in messages]
    message_file = MESSAGES_DIR / f"{video_id}.json"
    temp_file = message_file.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(message_data, file, indent=4, ensure_ascii=False)

    temp_file.replace(message_file)


videos: dict[str, VideoResponse] = load_videos()