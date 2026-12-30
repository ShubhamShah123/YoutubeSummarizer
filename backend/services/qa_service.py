from setup_functions import setup_credentials, setup_model

from FAISS_functions import create_qa_prompt_template, create_qa_chain, generate_answer

from backend.services.vector_store_service import get_or_create_faiss_index

# Caching the chian so laoded only once

_qa_chain = None

def get_qa_chain():
    global _qa_chain

    if _qa_chain is None:
        print("[+] Initializing QA Chain")
        model_id = setup_credentials()
        llm = setup_model(model_id)

        prompt_template = create_qa_prompt_template()
        _qa_chain = create_qa_chain(llm, prompt_template)

    return _qa_chain

def answer_video_question(video_id: str, question:str):
    """
    Generating the answer using the FAISS Index.
    """
    print(f"[+] Answering the question for {video_id}")

    faiss_index = get_or_create_faiss_index(video_id, chunks=[])

    qa_chain = get_qa_chain()

    answer = generate_answer(
        question=question,
        faiss_index=faiss_index,
        qa_chain=qa_chain,
        k=5
    )

    return answer
