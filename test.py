from preprocess_functions import *

def average_chunk_length(chunks):
    return sum(len(chunk.page_content) for chunk in chunks) / len(chunks)


video_url = "https://www.youtube.com/watch?v=ujeEIbu_JxE"

video_id = get_video_id(video_url)
print(f"Video URL: {video_url} | Video ID: {video_id}")

transcript = get_transcript(video_url)

processed_transcript = process(transcript)

# Experiment A: Small chunks
chunks_small = chunk_transcript(
    processed_transcript,
    chunk_size=100,
    chunk_overlap=10
)

# Experiment B: Current baseline
chunks_medium = chunk_transcript(
    processed_transcript,
    chunk_size=200,
    chunk_overlap=20
)

# Experiment C: Large chunks
chunks_large = chunk_transcript(
    processed_transcript,
    chunk_size=500,
    chunk_overlap=50
)

print("Small chunks:", len(chunks_small))
print("Medium chunks:", len(chunks_medium))
print("Large chunks:", len(chunks_large))

print("Average Small:", average_chunk_length(chunks_small))
print("Average Medium:", average_chunk_length(chunks_medium))
print("Average Large:", average_chunk_length(chunks_large))