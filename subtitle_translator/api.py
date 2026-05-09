import os
import shutil

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from subtitle_translator.paths import FRONTEND_DIR, OUTPUT_DIR, UPLOAD_DIR
from subtitle_translator.pipeline import process_video

app = FastAPI(title="Subtitle Translator", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


@app.post("/process-video")
async def process(
    video: UploadFile = File(...),
    target_language: str = Form("en"),
):
    safe_name = os.path.basename(video.filename or "upload")
    video_path = UPLOAD_DIR / safe_name

    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(video.file, buffer)

    result = process_video(str(video_path), target_language=target_language)

    srt_filename = os.path.basename(result["srt_path"])
    result["download_url"] = f"/download-srt/{srt_filename}"

    return result


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/download-srt/{filename}")
def download_srt(filename: str):
    safe_filename = os.path.basename(filename)
    file_path = OUTPUT_DIR / safe_filename

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="SRT file not found.")

    return FileResponse(
        path=file_path,
        media_type="application/x-subrip",
        filename=safe_filename,
    )


app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
