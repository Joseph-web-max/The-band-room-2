from __future__ import annotations
import os, shutil, subprocess, uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

ROOT = Path(__file__).resolve().parent
WORK = ROOT / "work"
OUTPUTS = ROOT / "outputs"
WORK.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

app = FastAPI(title="Seben Groove Local Stem Engine", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=False,
    allow_methods=["*"], allow_headers=["*"],
)
app.mount("/outputs", StaticFiles(directory=str(OUTPUTS)), name="outputs")

@app.get("/")
def root():
    return {"service": "Seben Groove Local Stem Engine", "health": "/api/health", "docs": "/docs"}

@app.get("/api/health")
def health():
    try:
        import torch  # noqa
        import demucs  # noqa
        deps = True
    except Exception:
        deps = False
    ffmpeg = shutil.which("ffmpeg") is not None
    # Weights download on first separation; this check confirms software readiness.
    return {"ok": True, "ready": deps and ffmpeg, "model": "Demucs htdemucs_6s", "torch_demucs": deps, "ffmpeg": ffmpeg,
            "message": "Ready" if deps and ffmpeg else "Install requirements and FFmpeg; see README."}


def extract_audio(source: Path, destination: Path):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed or not available in PATH.")
    cmd = [ffmpeg, "-y", "-i", str(source), "-vn", "-ac", "2", "-ar", "44100", str(destination)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("Could not read this audio/video file. FFmpeg says: " + (p.stderr[-1200:] or "unknown error"))

@app.post("/api/separate")
async def separate(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "No filename supplied.")
    suffix = Path(file.filename).suffix.lower()
    allowed = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus", ".mp4", ".mov", ".mkv", ".webm", ".avi"}
    if suffix not in allowed:
        raise HTTPException(415, "Unsupported file type. Use MP3, WAV, M4A, FLAC, OGG, MP4, MOV, MKV or WebM.")
    job = uuid.uuid4().hex
    job_dir = WORK / job
    job_dir.mkdir(parents=True, exist_ok=True)
    source = job_dir / ("upload" + suffix)
    audio = job_dir / "input.wav"
    try:
        size = 0
        with source.open("wb") as out:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > 500 * 1024 * 1024:
                    raise HTTPException(413, "File exceeds 500 MB limit.")
                out.write(chunk)
        extract_audio(source, audio)
        try:
            from demucs.separate import main as demucs_main
        except Exception as e:
            raise RuntimeError("Demucs is not installed. Run the supplied start script first. " + str(e))
        # Demucs CLI writes: output/<model>/<track>/<stem>.wav
        demucs_out = job_dir / "demucs_out"
        import sys
        old_argv = sys.argv[:]
        try:
            sys.argv = ["demucs", "-n", "htdemucs_6s", "--device", "cpu", "--out", str(demucs_out), str(audio)]
            demucs_main()
        finally:
            sys.argv = old_argv
        track_dir = demucs_out / "htdemucs_6s" / audio.stem
        if not track_dir.exists():
            raise RuntimeError("Demucs completed but no stem output folder was found.")
        names = ["drums", "bass", "guitar", "piano", "vocals", "other"]
        stems: list[dict[str, str]] = []
        for name in names:
            candidate = track_dir / f"{name}.wav"
            if candidate.exists():
                dest = OUTPUTS / f"{job}_{name}.wav"
                shutil.copy2(candidate, dest)
                stems.append({"name": name.title() if name != "piano" else "Piano / Keys", "url": f"/outputs/{dest.name}"})
        if not stems:
            raise RuntimeError("No WAV stems were generated.")
        return {"ok": True, "model": "Demucs htdemucs_6s", "stems": stems}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))
    finally:
        await file.close()
        shutil.rmtree(job_dir, ignore_errors=True)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
