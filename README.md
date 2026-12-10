# 🎬 YTBot — YouTube Video Summarizer & Q&A

YTBot is an AI-powered application that summarizes YouTube videos and answers questions about their content. It combines transcript processing, semantic retrieval, and Google Gemini to provide timestamp-aware answers grounded in a video's transcript.

The application uses **Gradio** for its interface, **LangChain** to orchestrate the retrieval and question-answering workflow, **Hugging Face sentence-transformer embeddings** to represent transcript chunks, and **FAISS** for vector similarity search.

## Features

- **Video Summarization:** Generate concise summaries from available YouTube transcripts.
- **Transcript-Grounded Q&A:** Ask questions about video content using Retrieval-Augmented Generation (RAG).
- **Timestamp-Aware Retrieval:** Preserve transcript timestamps in retrieved passages to help identify relevant sections of a video.
- **Semantic Search:** Generate embeddings for transcript chunks and retrieve relevant content using FAISS.
- **Persistent Caching:** Store processed transcripts and FAISS indexes locally to avoid repeated processing.
- **Multilingual Support:** Supports videos with available English and Hindi transcripts.
- **Model Reusability:** Initialize and reuse LLM and embedding components during an application session.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Interface | Gradio |
| LLM | Google Gemini (`gemini-2.5-flash-lite`) |
| LLM Framework | LangChain / LCEL |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector Database | FAISS (CPU) |
| Transcript Retrieval | YouTube Transcript API |
| Configuration | python-dotenv |

## How It Works

1. **Video Input:** The user provides a YouTube URL.
2. **Video Identification:** Extract the video ID to identify and organize cached data.
3. **Transcript Extraction:** Retrieve the available transcript using the YouTube Transcript API.
4. **Preprocessing:** Process the transcript and divide it into smaller chunks for efficient retrieval.
5. **Summarization:** Pass the transcript to Gemini to generate a concise summary.
6. **Embedding Generation:** Convert transcript chunks into vector embeddings using the Hugging Face embedding model.
7. **Vector Indexing:** Store the embeddings in a FAISS index for semantic similarity search.
8. **Question Answering:** Retrieve relevant transcript chunks based on the user's question and pass the retrieved context to Gemini to generate an answer.
9. **Timestamp Preservation:** Retain transcript timing metadata so retrieved passages can be associated with their corresponding video timestamps.

## Retrieval Evaluation

The retrieval pipeline was evaluated using ranking and relevance metrics to measure how effectively the system retrieves useful transcript chunks.

| Metric | Result |
|---|---:|
| Precision@3 | 51.11% |
| Recall@5 | 70.33% |
| MRR@5 | 74.67% |

These metrics evaluate retrieval effectiveness rather than the factual accuracy of generated answers or the quality of summaries.

## Performance Optimization and Caching

YTBot implements local caching to minimize redundant processing for previously accessed videos.

| Component | Storage Location | Purpose |
|---|---|---|
| Processed Transcript | `cache/<video_id>_transcript.txt` | Reuse previously fetched and processed transcripts |
| FAISS Index | `cache/<video_id>_faiss_index/` | Avoid rebuilding vector indexes |
| LLM and Embedding Models | In-memory singleton | Avoid repeated model initialization during a session |

**Performance Improvement:** Local caching reduced repeat-request latency by approximately **75%** in the measured workflow.

Actual performance depends on the video, cache state, hardware, and network conditions.

To force a refresh, delete the corresponding video's transcript and FAISS index from the `cache/` directory.

## Project Structure

```text
YoutubeSummarizer/
├── ytbot.py                  # Main application and Gradio interface
├── preprocess_functions.py   # Transcript retrieval, preprocessing, and chunking
├── setup_functions.py        # LLM and embedding model initialization
├── FAISS_functions.py        # FAISS indexing, retrieval, and QA workflow
├── .env                      # Local API key configuration (not committed)
├── requirements.txt          # Python dependencies
├── cache/                    # Locally generated transcript and FAISS cache
│   ├── <video_id>_transcript.txt
│   └── <video_id>_faiss_index/
└── README.md
```

## Getting Started

### Prerequisites

- Python installed on your system.
- A Google Gemini API key.
- A YouTube video with an available English or Hindi transcript.

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd YoutubeSummarizer
```

Replace `<your-repository-url>` with your Git repository URL.

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get your API key from [Google AI Studio](https://aistudio.google.com/).

Keep your `.env` file private and never commit API keys to version control.

### 5. Run the Application

```bash
python ytbot.py
```

Open the local Gradio URL displayed in your terminal (typically `http://localhost:7860`).

## How to Use

1. Paste a YouTube URL into the video URL field.
2. Click **Summarize Video** to generate a summary.
3. Enter a question related to the video.
4. Click **Ask a Question** to retrieve relevant transcript passages and generate an answer using Gemini.

The first run may take longer because the transcript needs to be fetched and the FAISS index may need to be created. Subsequent requests can reuse cached data.

## Limitations and Notes

- Only videos with available transcripts are supported.
- English and Hindi transcripts are supported.
- The application does not independently transcribe audio when a transcript is unavailable.
- Gemini API access requires a valid API key and is subject to Google's usage limits.
- The embedding model is downloaded from Hugging Face if it is not already available locally.
- FAISS indexes and processed transcripts are stored locally in the `cache/` directory.

## Git Ignore

The following generated or sensitive files should generally remain outside version control:

```gitignore
.env
.venv/
__pycache__/
*.py[cod]
cache/
```

## License

MIT