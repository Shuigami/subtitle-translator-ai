from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import shutil
import os

from backend.pipeline import process_video

app = FastAPI()

# pour faire foncitonner avec le js
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.post("/process-video")
async def process(
    video: UploadFile = File(...),
    target_language: str = Form("en")
):

    video_path = os.path.join(UPLOAD_FOLDER, video.filename)

    # save video
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(video.file, buffer)

    print(f"Video saved at {video_path}")

    # run pipeline
    result = process_video(video_path, target_language=target_language)

    return result


@app.get("/health")
def health():
    return {"status": "ok"}

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")