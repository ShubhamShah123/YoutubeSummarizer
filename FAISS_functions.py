import os

from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
print("[+] FAISS Functions libraries imported!")

processed_transcript = ""

PROJECT_ROOT = Path(__file__).resolve().parent
FAISS_CACHE_DIR = PROJECT_ROOT / "data" / "faiss_indexes"

FAISS_CACHE_DIR.mkdir(parents=True, exist_ok=True)

def get_faiss_index_path(video_id, size=None):
	return str(FAISS_CACHE_DIR / f"{video_id}_{size}_chunks") if size else str(FAISS_CACHE_DIR / video_id)

def create_faiss_index(chunks, embedding_model, video_id=None, size=None):
	"""Creates a FAISS index from chunks. Saves to disk if video_id is given.
	   Loads from disk on subsequent calls for the same video."""
	if video_id:
		if size:
			index_path = get_faiss_index_path(video_id, size)
		else:
			index_path = get_faiss_index_path(video_id)
		if os.path.exists(index_path):
			print(f"[+] Loading FAISS index from cache: {index_path}")
			return FAISS.load_local(index_path, embedding_model, allow_dangerous_deserialization=True)

	print("[+] Creating FAISS Index...")
	# faiss_index = FAISS.from_texts(chunks, embedding_model)
	faiss_index = FAISS.from_documents(chunks, embedding_model)

	if video_id:
		faiss_index.save_local(index_path)
		print(f"[+] FAISS index saved to: {index_path}")

	return faiss_index


def perform_similarity_search(faiss_index, query, k=3):
	print("[+] Performing Similarity Search ...")
	results = faiss_index.similarity_search(query, k=k)
	return results


def create_summary_prompt():
	print("[+] Creating summary prompt ...")
	template = """
	<|begin_of_text|><|start_header_id|>system<|end_header_id|>
	You are an AI assistant tasked with summarizing YouTube video transcripts. Provide concise, informative summaries that capture the main points of the video content.

	Instructions:
	1. Summarize the transcript in a single concise paragraph.
	2. Ignore any timestamps in your summary.
	3. Focus on the spoken content (Text) of the video.

	Note: In the transcript, "Text" refers to the spoken words in the video, and "start" indicates the timestamp when that part begins in the video.<|eot_id|><|start_header_id|>user<|end_header_id|>
	Please summarize the following YouTube video transcript:

	{transcript}<|eot_id|><|start_header_id|>assistant<|end_header_id|>
	"""
	prompt = PromptTemplate(
		input_variables=["transcript"],
		template=template
	)
	return prompt


def create_summary_chain(llm, prompt):
	print("[+] Creating Summary Chain...")
	return prompt | llm | StrOutputParser()


# def retrieve(query, faiss_index, k=7):
# 	print("[+] Retrieve Function...")
# 	relevant_context = faiss_index.similarity_search(query, k=k)
# 	return relevant_context

def retrieve_evaluation_context(question, faiss_index, k=5):
    print("[+] Retrieve evaluation context ...")
    results = faiss_index.similarity_search_with_score(question, k=k)

    context_parts = []
    retrieved_metadata = []

    for rank, (doc, score) in enumerate(results, start=1):
        start = doc.metadata["start"]
        end = doc.metadata["end"]

        context_parts.append(
            f"[Timestamp: {format_timestamp(start)} - "
    		f"{format_timestamp(end)}]\n"
    		f"{doc.page_content}"
        )

        retrieved_metadata.append({
            "rank": rank,
            "score": float(score),
            "start": start,
            "end": end,
            "content": doc.page_content
        })

    context = "\n\n".join(context_parts)

    return context, retrieved_metadata
    
def retrieve(query, faiss_index, k=7):
	print("[+] Retrieve function...")
	results = faiss_index.similarity_search_with_score(query, k=k)
	for doc, score in results:
		print(f"\nScore: {score}\nContent: {doc.page_content}\nMetadat: {doc.metadata}")
	return [doc for doc, score in results]


def create_qa_prompt_template():
	print("[+] Creating QA Prompt Template...")
	qa_template = """
	You are an expert assistant answering questions about YouTube videos.
	
	You will receive relevant video context containing timestamps and transcript text.

	Instructions:
	1. Answer the user's question using the provided context.
	2. Include relevant timestamps in your answer.
	3. Only use timestamps provided in the context. Never invent timestamps.
	4. If multiple sections are relevant, include their respective timestamps.
	5. If the answer cannot be found in the provided context, clearly say so.
	6. Keep your answer clear, accurate and informative.
	7. Presnet timestamps in format [MM:SS] or [HH:MM:SS] for videos over one hour.

	Relevant Video Context:
	{context}

	Question:
	{question}

	Answer:
	"""
	prompt_template = PromptTemplate(
		input_variables=["context", "question"],
		template=qa_template
	)
	return prompt_template


def create_qa_chain(llm, prompt_template, verbose=True):
	print("[+] Creating QA Chain ...")
	return prompt_template | llm | StrOutputParser()


def generate_answer(question, faiss_index, qa_chain, k=7):
	print("[+] Generate Answer ...")
	relevant_context = retrieve(question, faiss_index, k=k)
	context = "\n\n".join(
		f"[Timestamp: {format_timestamp(doc.metadata['start'])} - "
		f"{format_timestamp(doc.metadata['end'])}]\n"
		f"{doc.page_content}"
		for doc in relevant_context
	)
	answer = qa_chain.invoke({
		"context": context, 
		"question": question
	})
	return answer

def generate_evaluation_answer(question, faiss_index, qa_chain, k=5):
    print("[+] Generate evaluation answer...")
    context, retrieved_metadata = retrieve_evaluation_context(
        question=question,
        faiss_index=faiss_index,
        k=k
    )

    answer = qa_chain.invoke({
        "context": context,
        "question": question
    })

    return answer, context, retrieved_metadata

def format_timestamp(seconds):
	total_seconds = int(seconds)

	hours, remainder = divmod(total_seconds, 3600)
	minutes, secs = divmod(remainder, 60)

	if hours:
		return f"{hours:02d}:{minutes:02d}:{secs:02d}"

	return f"{minutes:02d}:{secs:02d}"


def retrieve_evaluation_context(question, faiss_index, k=5):
    print("[+] Retrieve evaluation context ...")

    results = faiss_index.similarity_search_with_score(question, k=k)

    context_parts = []
    retrieved_metadata = []

    for rank, (doc, score) in enumerate(results, start=1):
        start = doc.metadata["start"]
        end = doc.metadata["end"]

        context_parts.append(
            f"[Timestamp: {format_timestamp(start)} - "
            f"{format_timestamp(end)}]\n"
            f"{doc.page_content}"
        )

        retrieved_metadata.append({
            "rank": rank,
            "score": float(score),
            "start": start,
            "end": end,
            "content": doc.page_content
        })

    context = "\n\n".join(context_parts)

    return context, retrieved_metadata
