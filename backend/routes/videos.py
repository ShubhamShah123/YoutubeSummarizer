from fastapi import APIRouter, BackgroundTasks, HTTPException


from backend.schemas.video import VideoRequest, VideoResponse
from backend.services.metadata_service import extract_video_metadata
from backend.services.transcript_service import fetch_video_transcript
from backend.services.summary_service import generate_video_summary
from backend.services.vector_store_service import get_or_create_video_vector_store

from backend.store import videos, save_videos

# This import is for parellal execution of the summary and rag pipeline execution.
from concurrent.futures import ThreadPoolExecutor

router = APIRouter(prefix="/api/videos", tags=["Videos"])

# Helper functions

def process_video_in_background(video_id: str, video_url: str):
	"""
	Extracts the transcript, generates summary and updates the processing status.
	"""
	try:
		_, transcript = fetch_video_transcript(video_url)

		with ThreadPoolExecutor(max_workers=2) as executor:
			summary_future = executor.submit(
				generate_video_summary, transcript
			)

			rag_future = executor.submit(
				get_or_create_video_vector_store, video_id, transcript
			)
			summary = summary_future.result()
			rag_future.result()

		# summary = generate_video_summary(transcript)

		videos[video_id].summary = summary
		videos[video_id].status = 'ready'

		save_videos(videos)

		print(f"[+] Video processing complete: {video_id}")

	except Exception as error:
		videos[video_id].status = 'failed'
		videos[video_id].error = str(error)
		
		save_videos(videos)
		print(f"[-] Video processing failed: {video_id}")

# ROUTES

@router.get("", response_model=list[VideoResponse])
def get_videos():
	return list(videos.values())

@router.post("", response_model=VideoResponse)
def create_video(
        request: VideoRequest,
        background_tasks: BackgroundTasks
    ):
    try:
        metadata = extract_video_metadata(request.url)
        video_id = metadata["id"]

        # Check whether this video already exists
        if video_id in videos:
            existing_video = videos[video_id]

            if existing_video.status in ("processing", "ready"):
                print(f"[+] Video already exists: {video_id}")
                return existing_video

        # Create a new video or retry a failed video
        video = VideoResponse(
            id=video_id,
            status="processing",
            title=metadata["title"],
            channel=metadata["channel"],
            duration=metadata["duration"],
            upload_date=metadata["upload_date"],
            thumbnail=metadata["thumbnail"],
        )

        videos[video.id] = video
        save_videos(videos)

        # Start background processing
        background_tasks.add_task(
            process_video_in_background,
            video.id,
            request.url
        )

        return video

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )