import re
import os
import json
from youtube_transcript_api import YouTubeTranscriptApi
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

from pathlib import Path

print("[+] Preprocess Libraries imported!")

ytt_api = YouTubeTranscriptApi()

PROJECT_ROOT = Path(__file__).resolve().parent
TRANSCRIPT_CACHE_DIR = PROJECT_ROOT / "data" / "transcripts"

TRANSCRIPT_CACHE_DIR.mkdir(parents=True, exist_ok=True)


def get_video_id(url):
	print("[+] get_video_url()")
	pattern = r'https:\/\/www\.youtube\.com\/watch\?v=([a-zA-Z0-9_-]{11})'
	match = re.search(pattern, url)
	return match.group(1) if match else None


# def get_transcript(url):
# 	print("[+] get_transcript()")
# 	video_id = get_video_id(url)
# 	if not video_id:
# 		return None

# 	# --- Cache check ---
# 	cache_path = os.path.join(CACHE_DIR, f"{video_id}_transcript.txt")
# 	if os.path.exists(cache_path):
# 		print(f"[+] Loading transcript from cache: {cache_path}")
# 		with open(cache_path, "r", encoding="utf-8") as f:
# 			return f.read()  # returns already-processed text string

# 	# --- Fetch from YouTube ---
# 	transcripts = ytt_api.list(video_id)
# 	transcript = ""
# 	for t in transcripts:
# 		if t.language_code in ['en', 'hi']:
# 			if t.is_generated:
# 				if len(transcript) == 0:
# 					transcript = t.fetch()
# 		else:
# 			transcript = t.fetch()
# 			break

# 	if not transcript:
# 		return None

# 	# Process and save to cache
# 	processed = process(transcript)
# 	with open(cache_path, "w", encoding="utf-8") as f:
# 		f.write(processed)
# 	print(f"[+] Transcript cached at: {cache_path}")
# 	return processed


def get_transcript(url):
	print("[+] get_transcript()")

	video_id = get_video_id(url)

	if not video_id:
		return None

	# --- Cache check ---
	# cache_path = os.path.join(CACHE_DIR, f"{video_id}_transcript.json")
	cache_path = TRANSCRIPT_CACHE_DIR / f"{video_id}.json"

	if os.path.exists(cache_path):
		print(f"[+] Loading transcript from cache: ./{cache_path.relative_to(PROJECT_ROOT).as_posix()}")

		with open(cache_path, "r", encoding="utf-8") as f:
			return json.load(f)

	# --- Fetch available transcripts ---
	try:
		transcripts = ytt_api.list(video_id)

		selected_transcript = None

		# Language priority: English first, then Hindi
		for language in ["en", "hi"]:

			# First preference: manually created transcript
			for t in transcripts:
				if t.language_code == language and not t.is_generated:
					selected_transcript = t
					break

			if selected_transcript:
				break

			# Second preference: auto-generated transcript
			for t in transcripts:
				if t.language_code == language and t.is_generated:
					selected_transcript = t
					break

			if selected_transcript:
				break

		# Fallback: use another available language
		if not selected_transcript:
			selected_transcript = next(iter(transcripts), None)

		if not selected_transcript:
			print("[-] No transcript available.")
			return None

		print("Selected language:", selected_transcript.language_code)
		print("Auto-generated:", selected_transcript.is_generated)

		transcript = selected_transcript.fetch()

		if not transcript:
			return None

		# Process and save transcript
		processed = process(transcript)


		with open(cache_path, "w", encoding="utf-8") as f:
			json.dump(processed, f, ensure_ascii=False, indent=2)
			# f.write(processed)

		print(f"[+] Transcript cached at: ./{cache_path.relative_to(PROJECT_ROOT).as_posix()}")

		return processed

	except Exception as e:
		print(f"[-] Error fetching transcript: {e}")
		return None



# def process(transcript):
# 	"""Converts raw transcript list to text. Skipped if loading from cache."""
# 	print("[+] process()")
# 	# If transcript is already a string (loaded from cache), return as-is
# 	if isinstance(transcript, str):
# 		return transcript
# 	txt = ""
# 	for i in transcript:
# 		try:
# 			txt += f"Text: {i.text}. Start: {i.start}\n"
# 		except KeyError as e:
# 			print(f"[-] Error: {e}")
# 	return txt


def process(transcript):
    """Converts raw YouTube transcript entries into structured data."""
    print("[+] process()...")

    if not transcript:
        return []

    processed_transcript = []

    for segment in transcript:
        try:
            # Handle dictionary transcript entries
            if isinstance(segment, dict):
                processed_transcript.append({
                    "text": segment["text"],
                    "start": segment["start"],
                    "duration": segment["duration"]
                })

            # Handle YouTube Transcript API objects
            else:
                processed_transcript.append({
                    "text": segment.text,
                    "start": segment.start,
                    "duration": segment.duration
                })

        except (AttributeError, KeyError, TypeError) as e:
            print(f"[-] Error processing transcript segment: {e}")

    return processed_transcript



# def chunk_transcript(processed_transcript, chunk_size=200, chunk_overlap=20):
# 	print("[+] chunk_transcript()")
# 	text_splitter = RecursiveCharacterTextSplitter(
# 		chunk_size=chunk_size,
# 		chunk_overlap=chunk_overlap
# 	)
# 	chunks = text_splitter.split_text(processed_transcript)
# 	return chunks

def chunk_transcript(processed_transcript, chunk_size=200, chunk_overlap=20):
    print("[+] chunk_transcript()")

    chunks = []
    current_segments = []
    current_length = 0

    for segment in processed_transcript:

        text = segment["text"].strip()

        if not text:
            continue

        # Check whether adding this segment exceeds chunk_size
        if current_segments and current_length + len(text) + 1 > chunk_size:

            # Combine the current segments into one text chunk
            chunk_text = " ".join(
                item["text"].strip() for item in current_segments
            )

            # Get the timestamp range
            start_time = current_segments[0]["start"]
            last_segment = current_segments[-1]
            end_time = last_segment["start"] + last_segment["duration"]

            # Create a LangChain Document
            chunks.append(
                Document(
                    page_content=chunk_text,
                    metadata={
						"start": round(start_time, 2),
						"end": round(end_time, 2)
					}
                )
            )

            # Preserve trailing segments for overlap
            overlap_segments = []
            overlap_length = 0

            for item in reversed(current_segments):
                item_length = len(item["text"].strip())

                if overlap_length + item_length > chunk_overlap:
                    break

                overlap_segments.insert(0, item)
                overlap_length += item_length + 1

            current_segments = overlap_segments
            current_length = overlap_length

        # Add the current segment
        current_segments.append(segment)
        current_length += len(text) + 1

    # Add the remaining segments
    if current_segments:

        chunk_text = " ".join(
            item["text"].strip() for item in current_segments
        )

        start_time = current_segments[0]["start"]
        last_segment = current_segments[-1]
        end_time = last_segment["start"] + last_segment["duration"]

        chunks.append(
            Document(
                page_content=chunk_text,
                metadata={
                    "start": start_time,
                    "end": end_time
                }
            )
        )

    return chunks