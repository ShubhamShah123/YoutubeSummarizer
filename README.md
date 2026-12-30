# 🎬 YTBot — YouTube Video Summarizer & AI Knowledge Assistant

YTBot is an AI-powered YouTube video summarization and question-answering application. It combines transcript processing, semantic retrieval, and Google Gemini to generate video summaries and answer questions grounded in video content, with clickable timestamp references.

The project has evolved from an initial Gradio prototype into a full-stack application built with **FastAPI, React, and TypeScript**.

The core application functionality is implemented. Current development is focused on improving RAG retrieval quality, answer completeness, detailed explanations, and multilingual capabilities.

## ✨ Features

### Core Application

- **YouTube Video Processing:** Accept YouTube URLs and extract video metadata, including title, channel, and thumbnail.
- **Video Summarization:** Generate concise summaries using Google Gemini.
- **Transcript-Grounded Q&A:** Ask questions about video content using Retrieval-Augmented Generation (RAG).
- **Timestamp-Aware Answers:** Preserve transcript timestamps and provide clickable references that navigate directly to the corresponding position in the YouTube video.
- **Semantic Search:** Generate embeddings for transcript chunks and retrieve relevant passages using FAISS.
- **Persistent Caching:** Cache transcripts, chunks, and FAISS indexes to avoid repeated processing.
- **Chat History:** Maintain conversation history for individual videos across application restarts.
- **Video History:** Persist previously processed videos.
- **Video Overview:** Display video metadata and processing-related statistics.
- **Markdown Rendering:** Support formatted answers, including paragraphs, headings, lists, and bold text.
- **Responsive Interface:** Provide a responsive interface for different screen sizes.
- **Parallel Processing:** Generate video summaries and initialize vector stores concurrently.
- **Loading and Error States:** Provide feedback during video processing and question answering.

### Current Development Status

| Capability | Status |
|---|---|
| English video summarization | Implemented |
| English RAG question answering | Implemented |
| Timestamp-aware retrieval and navigation | Implemented |
| Video and chat history persistence | Implemented |
| Transcript, chunk, and FAISS caching | Implemented |
| Video overview and statistics | Implemented |
| Responsive frontend | Implemented |
| Hindi transcript and multilingual RAG | Needs improvement |
| Comprehensive information extraction | Planned |
| Detailed, adaptive explanations | Planned |

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | React 19, TypeScript |
| Frontend Build Tool | Vite |
| Backend | FastAPI |
| LLM | Google Gemini 2.5 Flash-Lite |
| LLM Framework | LangChain / LCEL |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` |
| Vector Database | FAISS (CPU) |
| Transcript Retrieval | YouTube Transcript API |
| Video Player | YouTube IFrame Player |
| Data Storage | JSON and local filesystem |
| Styling and Icons | CSS, Lucide React |
| Configuration | python-dotenv |
| Development Server | Uvicorn |

## 🏗️ Application Architecture

YTBot follows a frontend-backend architecture.

```text
                  USER
                   |
                   v
        React + TypeScript Frontend
                   |
                   v
              FastAPI Backend
                   |
          +--------+--------+
          |                 |
          v                 v
    Video Processing    Chat / Q&A
          |                 |
          v                 v
    YouTube Transcript   FAISS Retrieval
          |                 |
          v                 v
    Transcript Cache    Relevant Chunks
          |                 |
          v                 v
      Chunking           Gemini LLM
          |                 |
          v                 v
    Embeddings          Grounded Answer
          |                 |
          v                 v
         FAISS          Timestamp Links
          |                 |
          +--------+--------+
                   |
                   v
             Frontend UI
```

### Backend

The FastAPI backend handles:

- YouTube metadata extraction.
- Transcript retrieval and processing.
- Chunk generation and caching.
- Embedding generation and FAISS indexing.
- Video summarization.
- RAG-based question answering.
- Video and conversation history persistence.

### Frontend

The React application provides:

- YouTube URL input and video generation.
- Video history and selection.
- Summary and chat interfaces.
- Markdown-rendered assistant responses.
- Clickable timestamp navigation.
- Video details and statistics.
- Responsive layouts.

## 🔍 How It Works

1. **Video Input:** The user provides a YouTube URL.
2. **Video Identification:** Extract the YouTube video ID to identify and organize video-specific data.
3. **Metadata Extraction:** Retrieve the title, channel, thumbnail, and other available metadata.
4. **Transcript Extraction:** Retrieve an available transcript using the YouTube Transcript API.
5. **Transcript Caching:** Store the processed transcript locally to avoid repeated retrieval.
6. **Chunking:** Divide the transcript into smaller, timestamp-aware chunks.
7. **Summarization:** Send the transcript to Gemini to generate a concise summary.
8. **Embedding Generation:** Convert transcript chunks into vector embeddings using Hugging Face sentence-transformer embeddings.
9. **Vector Indexing:** Store embeddings in a FAISS index associated with the video.
10. **Question Answering:** Embed the user's question, retrieve relevant transcript chunks, and pass the context to Gemini.
11. **Answer Generation:** Generate a response grounded in the retrieved transcript passages.
12. **Timestamp Navigation:** Convert timestamp references into clickable controls that navigate the embedded YouTube player.

Summary generation and vector-store initialization are performed concurrently to improve processing efficiency.

## 🧠 RAG Pipeline Configuration

Current configuration:

| Parameter | Configuration |
|---|---|
| Embedding Model | `all-MiniLM-L6-v2` |
| Chunk Size | 200 |
| Chunk Overlap | 20 |
| Vector Store | FAISS |
| Retrieval Strategy | Similarity Search |
| Retrieval Count | Top 7 chunks |
| LLM | Gemini 2.5 Flash-Lite |
| Temperature | 0.5 |
| Maximum Output Tokens | 900 |

The chunking configuration was selected through experiments using different chunk sizes and overlap values.

These settings represent the current working baseline and may change as retrieval improvements are evaluated.

## 📊 Retrieval Evaluation

The retrieval pipeline was experimentally evaluated using AWS and System Design video datasets.

The evaluation focused on retrieval effectiveness rather than generated-answer factual accuracy.

| Metric | Result |
|---|---:|
| Precision@3 | 51.11% |
| Recall@5 | 70.33% |
| MRR@5 | 74.67% |

The evaluation also examined different chunk sizes, overlap configurations, and retrieval depths.

The results provide a baseline for future retrieval improvements, not a guarantee of performance across all videos.

## ⚡ Performance Optimization and Caching

YTBot uses local caching to reduce redundant processing.

| Component | Storage Location | Purpose |
|---|---|---|
| Video Metadata | `backend/data/videos.json` | Persist processed video information |
| Transcripts | `backend/data/transcripts/` | Reuse previously retrieved transcripts |
| Chunks | `backend/data/chunks/` | Reuse previously generated chunks |
| FAISS Indexes | `backend/data/faiss_indexes/` | Avoid rebuilding vector indexes |
| Chat Messages | `backend/data/messages/` | Persist conversations per video |
| LLM and Embeddings | In-memory singleton | Reuse initialized model components |

**Measured performance improvement:** Earlier caching experiments reduced repeat-request latency from approximately 15–20 seconds to under 5 seconds, representing roughly a 75% reduction in the measured workflow.

Actual performance depends on video length, cache state, hardware, and network conditions.

The current implementation uses local JSON and filesystem persistence. PostgreSQL and Redis are being considered for a future production architecture.

## 📁 Project Structure

### Backend

```text
YoutubeSummarizer/
│
├── backend/
│   ├── routes/
│   │   ├── videos.py
│   │   └── messages.py
│   │
│   ├── schemas/
│   │   ├── video.py
│   │   └── message.py
│   │
│   ├── services/
│   │   ├── metadata_service.py
│   │   ├── transcript_service.py
│   │   ├── chunk_service.py
│   │   ├── vector_store_service.py
│   │   ├── summary_service.py
│   │   └── qa_service.py
│   │
│   ├── data/
│   │   ├── videos.json
│   │   ├── transcripts/
│   │   ├── chunks/
│   │   ├── faiss_indexes/
│   │   └── messages/
│   │
│   └── main.py
│
├── setup_functions.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

*This illustrates the backend's main organization; individual filenames may vary as the project evolves.*

### Frontend

The frontend is maintained in a separate Vite React + TypeScript project.

```text
youtubesummarize-website/
│
├── src/
│   ├── components/
│   │   ├── Chat.tsx
│   │   ├── Details.tsx
│   │   ├── Sidebar.tsx
│   │   └── TopBar.tsx
│   │
│   ├── api.ts
│   ├── types.ts
│   ├── App.tsx
│   └── App.css
│
├── public/
├── package.json
└── vite.config.ts
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or later.
- Node.js and npm.
- A Google Gemini API key.
- A YouTube video with an available transcript.

### 1. Clone the Backend Repository

```bash
git clone <your-backend-repository-url>
cd YoutubeSummarizer
```

### 2. Create a Python Virtual Environment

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

### 3. Install Backend Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the backend project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Get your API key from [Google AI Studio](https://aistudio.google.com/).

Never commit API keys or other secrets to GitHub.

### 5. Start the FastAPI Backend

From the backend project root:

```bash
uvicorn backend.main:app --reload
```

The backend will be available at:

`http://localhost:8000`

FastAPI interactive documentation:

`http://localhost:8000/docs`

### 6. Start the Frontend

Open a separate terminal and navigate to the frontend project:

```bash
cd youtubesummarize-website
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local URL displayed by Vite, typically:

`http://localhost:5173`

Make sure the backend is running before using the frontend.

## 💬 How to Use

1. Open the YTBot frontend.
2. Paste a YouTube video URL.
3. Click **Generate**.
4. Wait for transcript processing, summary generation, and vector-store initialization.
5. View the generated summary and video information.
6. Ask questions about the video using the chat interface.
7. Explore formatted, transcript-grounded responses.
8. Click timestamps in assistant responses to jump directly to the corresponding video position.
9. Switch between previously processed videos and continue their conversations.

The first request for a video may take longer because the transcript, chunks, and FAISS index need to be prepared. Subsequent requests can reuse cached data.

## 🔧 Current Limitations

- The application currently works primarily with English transcripts and English question answering.
- Hindi and cross-language RAG support are not yet functioning reliably.
- The current embedding model is primarily English-oriented and may not retrieve Hindi content effectively.
- Comprehensive questions asking for every service, technology, or concept discussed may return incomplete results because the current retrieval strategy uses a limited number of chunks.
- Detailed explanations may require improved context retrieval and adaptive answer generation.
- Answers are grounded in retrieved transcript passages and cannot guarantee coverage of every detail in the video.
- Videos without accessible transcripts are not supported.
- Gemini API usage is subject to Google's quotas and rate limits.
- Data is currently persisted locally rather than in a centralized production database.
- The application is currently intended for local development and experimentation, not production deployment.

## 🛣️ Roadmap — Upcoming Improvements

The core application functionality is implemented. The next development phase focuses on **RAG Quality, Retrieval Reliability, and Multilingual Intelligence**.

### Phase 1: Baseline Evaluation

- Establish a repeatable RAG evaluation dataset.
- Evaluate retrieval quality independently of answer generation.
- Measure Precision, Recall, and MRR.
- Inspect retrieved chunks and timestamp relevance.
- Track answer quality, latency, and API consumption.
- Develop offline retrieval evaluation scripts to minimize Gemini API calls.

### Phase 2: Comprehensive Information Extraction

Improve the ability to answer questions that require information from across an entire video.

Examples:

- List all AWS services discussed in the video.
- Identify every technology and framework mentioned.
- Extract all concepts covered by the speaker.
- List all tools and platforms discussed.

Planned improvements:

- Detect comprehensive extraction intent.
- Introduce transcript-wide or multi-batch retrieval.
- Extract information from multiple chunks.
- Aggregate and deduplicate results.
- Preserve supporting timestamps.
- Avoid unsupported or invented entries.

### Phase 3: Detailed and Adaptive Explanations

Improve the depth and structure of generated answers based on the user's request.

Examples:

- Explain a concept.
- Explain a concept in detail.
- Explain an architecture step by step.
- Explain everything the speaker discusses about a particular topic.

Planned improvements:

- Detect answer-depth intent.
- Adapt retrieval context to the requested depth.
- Generate structured, detailed explanations.
- Preserve transcript grounding and timestamps.
- Clearly distinguish video-supported information from additional explanatory context.

### Phase 4: Multilingual RAG

Introduce reliable Hindi-English cross-language retrieval and question answering.

Target scenarios:

| Transcript Language | Question Language | Expected Answer |
|---|---|---|
| English | English | English |
| Hindi | Hindi | Hindi |
| Hindi | English | English |
| English | Hindi | Hindi |

Planned improvements:

- Investigate Hindi transcript extraction and processing.
- Evaluate multilingual embedding models.
- Benchmark `intfloat/multilingual-e5-base` and `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- Implement cross-language semantic retrieval.
- Rebuild FAISS indexes using the selected embedding model.
- Configure appropriate embedding prefixes where required.
- Ensure responses follow the user's question language.
- Preserve timestamp-aware retrieval.

### Phase 5: Final Evaluation and Optimization

- Compare the improved pipeline against the existing baseline.
- Evaluate comprehensive extraction coverage.
- Measure answer correctness and completeness.
- Evaluate cross-language retrieval quality.
- Optimize retrieval depth and context selection.
- Monitor response latency and Gemini API consumption.

## 🏭 Future Production Improvements

These are deliberately deferred until the RAG quality improvements and local-development work are complete.

- PostgreSQL for persistent application data.
- Redis for caching and other performance-related workloads where appropriate.
- User authentication and conversation management.
- Cloud deployment and infrastructure.
- API rate limiting and quota management.
- Improved error recovery and atomic FAISS index writes.
- Production monitoring, logging, and observability.

## 📌 Development Philosophy

The project follows an incremental development approach:

1. Preserve working functionality.
2. Establish measurable baselines before changing the pipeline.
3. Make one improvement at a time.
4. Evaluate changes against existing datasets.
5. Avoid unnecessary API consumption.
6. Prefer measurable improvements over assumptions.

The objective is to build more than a basic YouTube summarizer: an intelligent, reliable knowledge assistant capable of extracting, understanding, and explaining information from long-form video content.

## 📄 License

MIT License