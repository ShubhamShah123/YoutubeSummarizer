from setup_functions import setup_credentials, setup_model
from FAISS_functions import create_summary_prompt, create_summary_chain

def generate_video_summary(transcript: list):
    """
    Generates a summary from the process YouTube Transcript.
    """
    if not transcript: 
        raise ValueError("Transcscript Missing.")

    model_id = setup_credentials()
    llm = setup_model(model_id)

    prompt = create_summary_prompt()
    summary_chain = create_summary_chain(llm, prompt)

    transcript_text = "\n".join(segment["text"] for segment in transcript)
    summary = summary_chain.invoke({
        "transcript": transcript_text
    })

    return summary