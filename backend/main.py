from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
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

OUTPUT_FOLDER = "outputs"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)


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

    srt_filename = os.path.basename(result["srt_path"])
    result["download_url"] = f"/download-srt/{srt_filename}"

    return result


@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/download-srt/{filename}")
def download_srt(filename: str):
    safe_filename = os.path.basename(filename)
    file_path = os.path.join(OUTPUT_FOLDER, safe_filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="SRT file not found.")

    return FileResponse(
        path=file_path,
        media_type="application/x-subrip",
        filename=safe_filename
    )

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")