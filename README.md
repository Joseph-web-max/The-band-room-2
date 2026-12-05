# Seben Groove Studio

Offline-first practice mixer and A–B loop player, with an optional **real local AI stem-separation backend**. This is an independent project; it does not include Sebenify's proprietary recordings, branding, or paid catalogue.

## Browser features

- Drum beats, Congas, Shakers, Bass, Keyboards, Rhythm guitar, Solo guitar, and Mi-solo guitar lanes.
- Original synthesized practice groove, tempo/key controls, lane volume/pan/mute/solo.
- Upload audio or video, mark A and B points, and loop the selected section.

## AI stem separation — important

The AI separator is not hosted by GitHub Pages. It requires the included Python backend to be running on the **same device as the browser** at `http://127.0.0.1:8000`. The address `127.0.0.1` always means “this device”. A backend running on a different computer needs that computer's reachable LAN address and suitable network/CORS/security configuration. A GitHub Pages URL by itself cannot run Demucs.

The included backend uses Demucs `htdemucs_6s` to produce drums, bass, one combined guitar stem, piano, vocals, and other. It uses FFmpeg to extract audio from video. The model's first installation downloads packages and model weights (large); subsequent runs can work offline if those files remain cached.

### Windows setup

1. Install Python 3.10 or 3.11 and FFmpeg. Confirm `ffmpeg -version` works in Command Prompt.
2. Extract the ZIP to a normal folder.
3. Double-click `backend/start_backend.bat` and leave its terminal window open. It creates a virtual environment, installs the required packages, then starts the API.
4. Wait until the terminal says Uvicorn is running on `http://0.0.0.0:8000`.
5. In the app, set engine URL to `http://127.0.0.1:8000`, press **Check local engine**, then upload a song and press **Separate uploaded song**.
6. You can test the service by opening `http://127.0.0.1:8000/api/health`. It must show JSON containing `"ready": true`.

### macOS / Linux setup

Install Python 3.10/3.11 and FFmpeg, then run `backend/start_backend.sh` in a terminal. Leave it running. Test `http://127.0.0.1:8000/api/health` and then check from the app.

## Fix for “Unexpected token '<'”

That error means the browser received HTML (usually a web page or 404 page) when it expected JSON from `/api/health`. It usually means another server is using port 8000 or the wrong folder/server was started. Stop the other server, run the supplied backend start script, and check the exact `/api/health` URL above. The backend's `/` route also returns JSON, not the app's HTML.

## Android / Pydroid limitation

The mixer and A–B playback work in a phone browser. This Demucs/PyTorch backend is designed for a desktop/laptop; ordinary Android/Pydroid installations are not a supported or reliable way to run it. Also, if you open the GitHub Pages website on your phone, `127.0.0.1` points to your phone, not your laptop. To use separation from a phone, you would need a backend running on a reachable server or computer; this ZIP does not pretend that GitHub Pages provides that service.

## Model limitations

Demucs 6-stem produces one combined guitar stem, not separate solo and rhythm guitar stems. Piano is experimental and can contain bleed/artifacts. Separation is compute- and memory-intensive; long songs can take several minutes. Use only recordings you own or have permission to process.

## Files

- `index.html` — self-contained front end.
- `backend/main.py` — FastAPI + Demucs service with `/api/health` and `/api/separate`.
- `backend/requirements.txt` — Python dependencies.
- `backend/start_backend.bat` / `backend/start_backend.sh` — setup and launch scripts.
