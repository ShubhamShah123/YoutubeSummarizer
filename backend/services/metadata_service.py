from fastapi import status
from fastapi.responses import JSONResponse

import yt_dlp


def extract_video_metadata(video_url: str):
    """
    Extracts the metadata of the video url.
    """
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "no_playlist": True
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        info = ydl.extract_info(video_url, download=False)

    if not info:
        raise ValueError("Unable to retrieve the video metadata")

    to_send_data = {
        "id": info.get("id", ""),
        "title": info.get("title", ""),
        "channel": info.get("channel") or info.get("uploader", ""),
        "duration": int(info.get("duration") or 0),
        "upload_date": info.get("upload_date", ""),
        "thumbnail": info.get("thumbnail", ""),
    }

    return to_send_data