from fastapi import FastAPI, UploadFile, File
import shutil
import os

from backend.pipeline import process_video

app = FastAPI()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.post("/process-video")
async def process(video: UploadFile = File(...)):

    video_path = os.path.join(UPLOAD_FOLDER, video.filename)

    # save video
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(video.file, buffer)

    print(f"Video saved at {video_path}")

    # run pipeline
    result = process_video(video_path)

    return result


@app.get("/health")
def health():
    return {"status": "ok"}