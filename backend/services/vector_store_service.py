import json
from pathlib import Path

from langchain_community.vectorstores import FAISS

from backend.services.chunk_service import get_or_create_chunks, CHUNK_SIZE, CHUNK_OVERLAP

from setup_functions import setup_embedding

# Storage configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
FAISS_DIR = PROJECT_ROOT / "data" / "faiss_indexes"

FAISS_DIR.mkdir(parents=True, exist_ok=True)

# Vector store cache
vector_store_cache = {}

# Embedding configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

INDEX_VERSION = 1

def get_index_directory(video_id: str) -> Path:
	return FAISS_DIR / video_id

def get_metadata_path(video_id: str) -> Path:
	return get_index_directory(video_id) / "metadata.json"

def load_index_metadata(video_id: str) -> dict | None:
	metadata_path = get_metadata_path(video_id)
	
	if not metadata_path.exists(): return None
	
	with open(metadata_path, "r", encoding="utf-8") as file:
		return json.load(file)

def save_index_metadata(video_id: str):
	index_directory = get_index_directory(video_id)
	index_directory.mkdir(parents=True, exist_ok=True)

	metadata = {
		"video_id": video_id,
		"embedding_model": EMBEDDING_MODEL,
		"chunk_size": CHUNK_SIZE,
		"chunk_overlap": CHUNK_OVERLAP,
		"index_version": INDEX_VERSION,
	}

	metadata_path = get_metadata_path(video_id)

	with open(metadata_path, "w", encoding="utf-8") as file:
		json.dump(metadata, file, indent=4)

def is_index_compatible(video_id: str) -> bool:
	index_directory = get_index_directory(video_id)

	# Both FAISS Files must be present in the directory.
	if not (index_directory / "index.faiss").exists() or not (index_directory / "index.pkl").exists():
		return False

	stored_metadata = load_index_metadata(video_id)

	if stored_metadata is None:
		return False

	current_metadata = {
		"video_id": video_id,
		"embedding_model": EMBEDDING_MODEL,
		"chunk_size": CHUNK_SIZE,
		"chunk_overlap": CHUNK_OVERLAP,
		"index_version": INDEX_VERSION,
	}

	return stored_metadata == current_metadata

def load_faiss_index(video_id: str):
	if not is_index_compatible(video_id): return None
	print(f"[+] Loading FIASS index from cache: ./data/faiss_index/{video_id}")
	
	embedding_model = setup_embedding()
	index_directory = get_index_directory(video_id)

	return FAISS.load_local(str(index_directory), embedding_model, allow_dangerous_deserialization=True)

def create_and_save_faiss_index(video_id: str, chunks: list):
	print(f"[+] Creating FAISS Index...")

	embedding_model = setup_embedding()

	faiss_index = FAISS.from_documents(chunks, embedding_model)	

	index_directory = get_index_directory(video_id)
	index_directory.mkdir(parents=True, exist_ok=True)

	faiss_index.save_local(str(index_directory))

	save_index_metadata(video_id)

	print(f"[+] FAISS Index saved to: ./data/faiss_indexes/{video_id}")
	return faiss_index

def get_or_create_faiss_index(video_id: str, chunks: list):
	"""
	Loads a compatible FAISS index if available. Otherwise, creates and saves a new one.
	"""
	if video_id in vector_store_cache:
		print("[+] Reusing FAISS index from the memory cache...")
		return vector_store_cache[video_id]

	faiss_index = load_faiss_index(video_id)

	if faiss_index is not None:
		print("[+] Reusing existing FAISS Index...")
		return faiss_index
	else:
		print(f"[+] No compatible FAISS Index found. Creating a new one...")
		faiss_index = create_and_save_faiss_index(video_id, chunks)

	vector_store_cache[video_id] = faiss_index
	return faiss_index

def get_or_create_video_vector_store(video_id: str, transcript: list):
	"""
	Get a compatible FAISS Index or create one.
	If creation is necessary, it first gets or create transcript chunks.
	"""
	chunks = get_or_create_chunks(
		video_id,
		transcript,
		CHUNK_SIZE,
		CHUNK_OVERLAP
	)

	return get_or_create_faiss_index(video_id, chunks)