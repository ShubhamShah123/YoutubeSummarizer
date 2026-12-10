import gradio as gr
from preprocess_functions import *
from setup_functions import *
from FAISS_functions import *


# def summarize_video(video_url):
# 	print("[+] Summarize Video...")
# 	global fetched_transcript, processed_transcript

# 	if video_url:
# 		fetched_transcript = get_transcript(video_url)
# 		processed_transcript = process(fetched_transcript)
# 	else:
# 		return "[-] Please provide a valid YouTube URL."

# 	if processed_transcript:
# 		model_id = setup_credentials()
# 		llm = setup_model(model_id)
# 		summary_prompt = create_summary_prompt()
# 		summary_chain = create_summary_chain(llm, summary_prompt)

# 		summary = summary_chain.invoke(
# 			{
# 				"transcript": processed_transcript
# 			}
# 		)
# 		return summary
# 	else:
# 		return "[-] No Summary Available. Please fetch the transcripts first."
	
def summarize_video(video_url, transcript_state):
    print("[+] Summarize Video...")

    # Validate YouTube URL
    if not video_url or not video_url.strip():
        return "Please provide a YouTube URL.", transcript_state

    video_id = get_video_id(video_url)

    if not video_id:
        return "Invalid YouTube URL.", transcript_state

    # Fetch and process transcript
    try:
        fetched_transcript = get_transcript(video_url)

        if not fetched_transcript:
            return "Unable to fetch the video transcript.", transcript_state

        processed_transcript = process(fetched_transcript)

        if not processed_transcript:
            return "Unable to process the video transcript.", transcript_state

    except Exception as e:
        print(f"[-] Transcript Error: {e}")
        return f"Error fetching or processing transcript: {e}", transcript_state

    # Store transcript data in session state
    transcript_state = {
        "video_id": video_id,
        "fetched_transcript": fetched_transcript,
        "processed_transcript": processed_transcript
    }

    # Generate summary
    try:
        model_id = setup_credentials()
        llm = setup_model(model_id)

        summary_prompt = create_summary_prompt()
        summary_chain = create_summary_chain(llm, summary_prompt)

        transcript_text = "\n".join(
            segment["text"] for segment in processed_transcript
        )

        summary = summary_chain.invoke({
            "transcript": transcript_text
        })

        return summary, transcript_state

    except Exception as e:
        print(f"[-] Summary Error: {e}")
        return f"Error generating summary: {e}", transcript_state
	

# def answer_question(video_url, user_question):
# 	global fetched_transcript, processed_transcript
# 	video_id = get_video_id(video_url)
# 	if not processed_transcript:
# 		if video_url:
			# fetched_transcript = get_transcript(video_url)
			# processed_transcript = process(fetched_transcript)
# 		else:
# 			return "[-] Please provide a valid YouTube URL."
	
# 	if processed_transcript and user_question:
# 		chunks = chunk_transcript(processed_transcript)
# 		model_id = setup_credentials()
# 		llm = setup_model(model_id)
# 		embedding_model = setup_embedding()
# 		faiss_index = create_faiss_index(chunks, embedding_model,video_id=video_id)

# 		qa_prompt = create_qa_prompt_template()
# 		qa_chain = create_qa_chain(llm, qa_prompt)

# 		answer = generate_answer(user_question, faiss_index, qa_chain)

# 		return answer
# 	else:
# 		return "[-] Please provide a valid question and ensure the transcript is fetched."

def answer_question(video_url, user_question, transcript_state):
    print("[+] Answer Question...")

    # Validate inputs
    if not video_url or not video_url.strip():
        return "Please provide a YouTube URL.", transcript_state

    if not user_question or not user_question.strip():
        return "Please enter a question.", transcript_state

    video_id = get_video_id(video_url)

    if not video_id:
        return "Invalid YouTube URL.", transcript_state

    # Check whether the requested video is already in session state
    if not transcript_state or transcript_state.get("video_id") != video_id:

        print("[+] Fetching new video transcript...")

        try:
            fetched_transcript = get_transcript(video_url)

            if not fetched_transcript:
                return "Unable to fetch the video transcript.", transcript_state

            processed_transcript = process(fetched_transcript)

            if not processed_transcript:
                return "Unable to process the video transcript.", transcript_state

            # Update session state with the new video
            transcript_state = {
                "video_id": video_id,
                "fetched_transcript": fetched_transcript,
                "processed_transcript": processed_transcript
            }

        except Exception as e:
            print(f"[-] Transcript Error: {e}")
            return f"Error fetching or processing transcript: {e}", transcript_state

    else:
        print("[+] Reusing transcript from session state...")

        # Reuse the already processed transcript
        processed_transcript = transcript_state.get("processed_transcript")

    if not processed_transcript:
        return "Unable to process the video transcript.", transcript_state

    # Create chunks and generate embeddings
    try:
        chunks = chunk_transcript(processed_transcript)

        model_id = setup_credentials()
        llm = setup_model(model_id)
        embedding_model = setup_embedding()

        # Create or load FAISS index
        faiss_index = create_faiss_index(
            chunks,
            embedding_model,
            video_id=video_id
        )

        # Create QA chain
        qa_prompt = create_qa_prompt_template()
        qa_chain = create_qa_chain(llm, qa_prompt)

        # Generate answer
        answer = generate_answer(
            user_question,
            faiss_index,
            qa_chain
        )

        return answer, transcript_state

    except Exception as e:
        print(f"[-] Question Answering Error: {e}")
        return f"Error generating answer: {e}", transcript_state


with gr.Blocks() as interface:
	# Transcript State
	transcript_state = gr.State({
		"video_id": None,
		"fetched_transcript": None,
		"processed_transcript": None
	})

	gr.Markdown("# Youtube Summarizer and Q&A.")

	# Input field for YouTube URL
	video_url = gr.Textbox(label="YouTube Video URL", placeholder="Enter the YouTube Video URL")
	
	# Summary Section
	summary_output = gr.Textbox(label="Video Summary", lines=5)
	summarize_btn = gr.Button("Summarize Video")

	# Question and Answer section
	question_input = gr.Textbox(label="Ask a Question About the Video", placeholder="Ask your question")
	answer_output = gr.Textbox(label="Answer to Your Question", lines=5)

	question_btn = gr.Button("Ask a Question")

	# Display status message for transcript fetch
	transcript_status = gr.Textbox(label="Transcript Status", interactive=False)

	# Question-answering call back.
	summarize_btn.click(
		fn=summarize_video,
		inputs=[video_url, transcript_state],
		outputs=[summary_output, transcript_state]
	)
	# question_btn.click(answer_question, inputs=[video_url, question_input], outputs=answer_output)
	question_btn.click(
		answer_question,
		inputs=[video_url, question_input, transcript_state],
		outputs=[answer_output, transcript_state]
	)

# Launch the app with specified server name and port
interface.launch(server_name="0.0.0.0", server_port=7860)
