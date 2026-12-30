import json

from pathlib import Path

from langchain_core.documents import Document

from preprocess_functions import chunk_transcript

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CHUNKS_DIR = PROJECT_ROOT / "data" / "chunks"

CHUNKS_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 200
CHUNK_OVERLAP = 20
CHUNK_VERSION = 1

# Get Chunks
def get_chunks_path(video_id: str) -> Path:
	return CHUNKS_DIR / f"{video_id}.json"

# Chunks Metadata
def get_chunk_metadata_path(video_id: str) -> Path:
	return CHUNKS_DIR / f"{video_id}_metadata.json"


def load_chunk_metadata(video_id: str) -> dict | None:
	metadata_file = get_chunk_metadata_path(video_id)

	if not metadata_file.exists():
		return None

	with open(metadata_file, "r", encoding="utf-8") as file:
		return json.load(file)

def save_chunk_metadata(video_id: str):
	metadata = {
		"video_id": video_id,
		"chunk_size": CHUNK_SIZE,
		"chunk_overlap": CHUNK_OVERLAP,
		"chunk_version": CHUNK_VERSION
	}

	metadata_file = get_chunk_metadata_path(video_id)
	temp_file = metadata_file.with_suffix(".tmp")
	with open(temp_file, "w",encoding="utf-8") as file:
		json.dump(metadata, file, indent=4)

	temp_file.replace(metadata_file)


def are_chunks_compatible(video_id: str) -> bool:
	stored_metadata = load_chunk_metadata(video_id)
	if stored_metadata is None: return False
	current_metadata = {
		"video_id": video_id,
		"chunk_size": CHUNK_SIZE,
		"chunk_overlap": CHUNK_OVERLAP,
		"chunk_version": CHUNK_VERSION
	}

	return stored_metadata == current_metadata

# Load the previously generated chunks
def load_chunks(video_id: str) -> list[Document]:
	chunk_file = get_chunks_path(video_id)
	
	if not chunk_file.exists(): return []

	with open(chunk_file, "r", encoding="utf-8") as file:
		stored_chunks = json.load(file)

	return [
		Document(page_content=chunk["page_content"], metadata=chunk["metadata"])
		for chunk in stored_chunks
	]

# Save the chunks to json
def save_chunks(video_id: str, chunks: list[Document]):
	chunks_data = [
		{
			"page_content": chunk.page_content,
			"metadata": chunk.metadata
		}
		for chunk in chunks
	]

	chunks_file = get_chunks_path(video_id)
	temp_file = chunks_file.with_suffix(".tmp")

	with open(temp_file, "w", encoding="utf-8") as file:
		json.dump(chunks_data, file, indent=4, ensure_ascii=False)

	temp_file.replace(chunks_file)

# Loading the existing chunk or creating the new chunks.
def get_or_create_chunks(
	video_id: str,
	transcript: list,
	chunk_size: int = 200,
	chunk_overlap: int = 20        
) -> list[Document]:

	if (chunk_size == CHUNK_SIZE and chunk_overlap == CHUNK_OVERLAP and are_chunks_compatible(video_id)):
		existing_chunks = load_chunks(video_id)
		if existing_chunks:
			print(f"[+] Loading chunks from cache: ./data/chunks/{video_id}.json")
			return existing_chunks
	
	print("[+] Creating transcript chunks...")

	chunks = chunk_transcript(transcript, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
	if not chunks:
		raise ValueError("Unable to create the chunks from transcripts.")
	save_chunks(video_id, chunks)
	save_chunk_metadata(video_id)

	print(f"[+] Saved chunks to: ./data/chunks/{video_id}.json")
	return chunks
	