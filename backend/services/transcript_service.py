from preprocess_functions import get_transcript, get_video_id

def fetch_video_transcript(video_url: str):
    """
    Extracts the Youtube Video ID and fetches its transcript.
    Reuses the exists transcript from cache if available if not then creates a new one.
    """
    video_id = get_video_id(video_url)

    if not video_id:
        raise ValueError("Invalid YouTube URL.")

    transcript = get_transcript(video_url)

    if not transcript:
        raise ValueError("Transcript not avaible for this video.")

    return video_id, transcript