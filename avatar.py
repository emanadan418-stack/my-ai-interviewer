"""Beyond Presence avatar creation and transcript calls."""

import json
import os
import asyncio
import time
import urllib.parse
import uuid
from datetime import timedelta

import requests
from livekit import api

from interview_logic import build_interview_instructions
from interview_store import get_transcript
from utils import get_key

BASE_URL = "https://api.bey.dev"


def request_headers():
    # Build the required Beyond Presence API header.
    return {"x-api-key": get_key("BEY_API_KEY")}


def get_minutes_left():
    # Check free avatar minutes; unknown means allowed to try.
    try:
        response = requests.get(
            f"{BASE_URL}/v1/usage",
            headers=request_headers(),
            timeout=20,
        )
        if response.status_code == 401:
            return None
        response.raise_for_status()
        data = response.json()
        remaining = data.get("remaining_seconds")
        if isinstance(remaining, (int, float)):
            return int(remaining) // 60
    except Exception:
        return None
    return None


def create_interviewer(name, role, questions, language="en"):
    """Create an opaque LiveKit room with explicit Beyond Presence worker dispatch."""
    required = (
        "BEY_API_KEY",
        "BEY_AVATAR_ID",
        "LIVEKIT_URL",
        "LIVEKIT_API_KEY",
        "LIVEKIT_API_SECRET",
    )
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise Exception(
            "Video interview configuration is incomplete. "
            f"Add {', '.join(missing)} to the .env file and restart."
        )

    instructions = build_interview_instructions(name, role, questions, language=language)
    room_name = f"interview-{uuid.uuid4().hex}"
    participant_identity = f"candidate-{uuid.uuid4().hex}"

    metadata = json.dumps({"instructions": instructions, "language": language})

    async def dispatch_agent():
        lk = api.LiveKitAPI(
            os.environ["LIVEKIT_URL"],
            os.environ["LIVEKIT_API_KEY"],
            os.environ["LIVEKIT_API_SECRET"],
        )
        await lk.agent_dispatch.create_dispatch(
            api.CreateAgentDispatchRequest(
                agent_name="ai-interviewer",
                room=room_name,
                metadata=metadata,
            )
        )
        await lk.aclose()

    asyncio.run(dispatch_agent())

    token = (
        api.AccessToken(
            os.environ["LIVEKIT_API_KEY"],
            os.environ["LIVEKIT_API_SECRET"],
        )
        .with_identity(participant_identity)
        .with_name("Candidate")
        .with_grants(api.VideoGrants(room_join=True, room=room_name))
        .with_ttl(timedelta(minutes=10))
        .to_jwt()
    )

    params = urllib.parse.urlencode(
        {
            "livekit_url": os.environ["LIVEKIT_URL"],
            "token": token,
        }
    )
    return {
        "room_name": room_name,
        "participant_identity": participant_identity,
        "client_url": f"{os.environ.get('LIVEKIT_CLIENT_URL', 'http://127.0.0.1:8502')}/?{params}",
    }


def get_conversation_text(room_name):
    """Read the LiveKit worker's transcript with a short retry window."""
    for attempt in range(4):
        transcript = get_transcript(room_name)
        if transcript:
            if "Candidate:" not in transcript:
                raise Exception(
                    "I didn't hear any answers in the interview. "
                    "You can try the video interview again or use Text mode."
                )
            return transcript
        if attempt < 3:
            time.sleep(4)
    raise Exception(
        "I couldn't get the interview transcript yet. "
        "Please wait a few seconds and click Try again, or use Text mode."
    )
