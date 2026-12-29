# Nisme AI — Full-Stack Video Translation

[O‘zbekcha](README.md)

Nisme AI is an open-source video dubbing and translation pipeline. Its goal is to make videos accessible in languages that commercial dubbing tools often overlook, starting with Uzbek. This is an early MVP and contributions are welcome.

The browser interface (`frontend/index.html`) and FastAPI backend run together. Upload a video or supply a URL supported by `yt-dlp`, such as a YouTube or TikTok link. Whisper transcribes the audio, the text is translated, and speech is timed to each segment. You can also burn subtitles into the output video.

## Features

- Segment-synchronized dubbing, inspired by VideoLingo
- Whisper models: `tiny`, `base`, `small`
- Voice selection with ElevenLabs and support for VoiceLab for Uzbek
- Live progress over WebSocket with a polling fallback
- In-memory or Redis job storage, rate limiting and optional API key authentication
- Docker, Railway and Render deployment

## Local quick start

Install FFmpeg and make sure `ffmpeg` is on your PATH. From the repository root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
# Set ELEVENLABS_API_KEY in .env before starting the server.
python main.py
```

Open [http://localhost:8000](http://localhost:8000). The first transcription needs internet access to download the Whisper model. Never commit `.env`.

## API at a glance

| Method | Path | Purpose |
| --- | --- | --- |
| POST | `/api/translate` | Start a job. The HTTP 202 response includes `job_id`. |
| GET | `/api/jobs/{job_id}` | Poll status and progress. |
| WS | `/ws/jobs/{job_id}` | Receive live progress updates. |
| GET | `/api/jobs/{job_id}/download` | Download the completed MP4. |
| GET | `/api/health` | Check service health and active jobs. |
| GET | `/api/languages`, `/api/voices`, `/api/models` | List the available options. |

Send multipart form data with either a `video` file or a `video_url`, never both. Other fields are `source_language` (default `auto`), `target_language` (default `uz`), `burn_subtitles`, `model_size` and `voice`.

If `NISME_API_KEY` is set, include it in the `X-API-Key` header when creating, polling or downloading a job.

## Redis for multiple workers

To share job state between workers, set this in `backend/.env`:

```dotenv
REDIS_URL=redis://localhost:6379/0
```

Without `REDIS_URL`, the backend uses an in-memory store suitable for a single worker.

## Deployment

### Docker (local)

Run these commands from the **repository root** after setting up `backend/.env`:

```bash
docker build -t nisme-ai .
docker run --rm -p 8000:8000 --env-file backend/.env nisme-ai
```

### Railway

1. Create a project on [Railway](https://railway.app) from the GitHub repository.
2. Use the directory containing `Dockerfile` and `railway.toml` as the root.
3. Set `ELEVENLABS_API_KEY` for ElevenLabs, `NISME_API_KEY` for optional API authentication and `REDIS_URL` if you provision Redis.
4. Deploy and check `/api/health`.

### Render

On [Render](https://render.com), create a Blueprint using `render.yaml` or add a Docker web service. Configure the same environment variables as for Railway. Allow time for cold starts and the first Whisper model download.

### Cloud notes

- CPU transcription can be slow. Try short videos with `tiny` or `base` first.
- Monitor ElevenLabs credits: dubbing calls the speech provider for individual segments.
- Download results before they expire. Local files on ephemeral storage can also disappear on restart.
- Enable `NISME_API_KEY` and use Redis in production.

## Project layout

```text
Dockerfile, railway.toml, render.yaml   Deployment configuration
backend/
  main.py                              FastAPI routes, WebSocket and workers
  jobs.py                              In-memory and Redis job stores
  downloader.py                        URL downloads with yt-dlp
  audio.py, ffmpeg_utils.py            Media processing
  transcription.py, translate.py       Speech recognition and translation
  dubbing.py, tts_providers.py         Segment timing and speech generation
  subtitles.py                         Subtitles
  requirements.txt, .env.example       Dependencies and configuration
frontend/index.html                    Browser interface
```

## Development milestones

1. File cleanup, upload limits and safety checks
2. Model and voice selection, clearer errors
3. Background jobs, rate limits and API keys
4. WebSocket progress, Redis, URL downloads and cloud deployment

## License and attribution

[MIT](LICENSE). The segment dubbing architecture was inspired by [VideoLingo](https://github.com/Huanshere/VideoLingo) (Apache-2.0). The implementation was rewritten.
