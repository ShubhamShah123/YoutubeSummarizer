from uuid import uuid4
from fastapi import APIRouter, HTTPException

from backend.store import videos, load_messages, save_messages
from backend.schemas.message import MessageResponse, MessageRequest
from backend.services.qa_service import answer_video_question


router = APIRouter(
    prefix="/api/videos/{video_id}/messages",
    tags=["Messages"]
)

@router.get("", response_model=list[MessageResponse])
def get_messages(video_id: str):
    if video_id not in videos:
        raise HTTPException(status_code=404, detail="Video Not Found.")

    return load_messages(video_id)

@router.post("", response_model=MessageResponse)
def create_message(video_id: str, request: MessageRequest):
    if video_id not in videos:
        raise HTTPException(status_code=404, detail="Video Not Found.")

    video = videos[video_id]

    if video.status != "ready":
        raise HTTPException(
            status_code=400,
            detail="Video not ready for quesitons yet."
        )

    question = request.message.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    # Generating answer
    try:
        answer = answer_video_question(video_id, question)
    except Exception as error:
        print(f"[-] Failed to generate the answer: {error}")
        raise HTTPException(
            status_code=500,
            detail="Unable to generate the answer please try again."
        )

    user_message = MessageResponse(
        id=str(uuid4()),
        video_id=video_id,
        role="user",
        content=question
    )

    assistant_message = MessageResponse(
        id=str(uuid4()),
        video_id=video_id,
        role="assistant",
        content=answer
    )

    conversation = load_messages(video_id)
    conversation.append(user_message)
    conversation.append(assistant_message)

    save_messages(video_id, conversation)
    print("[+] Converstaion saved for the video: ", video_id)

    return assistant_message