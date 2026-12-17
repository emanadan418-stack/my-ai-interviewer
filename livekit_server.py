"""Local static host for the LiveKit Speech-to-Video browser client."""

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse

load_dotenv()

app = FastAPI()
CLIENT_FILE = Path(__file__).with_name("livekit_client.html")


@app.get("/")
def client():
    return FileResponse(CLIENT_FILE, media_type="text/html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8502)
