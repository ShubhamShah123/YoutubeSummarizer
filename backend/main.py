from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware


from backend.routes.videos import router as video_router
from backend.routes.messages import router as message_router

app = FastAPI(
    title="YtBot API",
    description="Youtube summarization and question answering.",
    version="1.0.0"
)

# Allow requests from the React frontend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(video_router)
app.include_router(message_router)



# -------------- ROUTES --------------------
@app.get("/")
def root():
	print("---- Root API ----")
	return JSONResponse(
		status_code=status.HTTP_200_OK,
		content={"status": "Success"}
	)

@app.get("/health")
def health_check():
	print("---- Health Check ----")
	return JSONResponse(
		status_code=status.HTTP_200_OK,
		content={"status": "Healthy"}
	)