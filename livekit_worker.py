"""LiveKit Agents worker for the Beyond Presence Speech-to-Video interviewer."""

import asyncio
import json
import logging
import os
import time

from dotenv import load_dotenv

from livekit import agents, rtc
from livekit.agents import Agent, AgentServer, AgentSession, JobContext
from livekit.plugins import bey, groq, silero

from interview_store import save_transcript, save_speech_data, save_body_data
from body_language_analysis import BodyLanguageAnalyser, compile_body_report

logger = logging.getLogger(__name__)

load_dotenv()

server = AgentServer()


@server.rtc_session(agent_name="ai-interviewer")
async def run_interviewer(ctx: JobContext):
    metadata = json.loads(ctx.job.metadata or "{}")
    instructions = str(metadata.get("instructions", "You are a friendly interview assistant."))
    language = str(metadata.get("language", "en")).lower().strip()

    # Groq TTS only supports English and Arabic (Saudi dialect).
    # Any other language must be blocked in the UI before reaching this worker.
    if language == "ar":
        tts = groq.TTS(model="canopylabs/orpheus-arabic-saudi")
    else:
        # Default to English; the UI prevents other languages from reaching here.
        tts = groq.TTS(model="canopylabs/orpheus-v1-english", voice="troy")

    session = AgentSession(
        vad=silero.VAD.load(),
        stt=groq.STT(model="whisper-large-v3-turbo", language=language),
        llm=groq.LLM(model="openai/gpt-oss-120b", temperature=0.3, reasoning_effort="low"),
        tts=tts,
        transcription_timeout=5.0,
        user_away_timeout=20.0,
    )

    transcript_lines = []
    utterances = []  # [{text, timestamp, word_count}] for speech timing analysis
    body_frames = []
    analyser = BodyLanguageAnalyser()
    _frame_task_holder: list = []  # mutable container so closures can share the task ref

    async def _sample_video_frames(video_stream: rtc.VideoStream):
        """Sample one frame every ~2.5 s and run MediaPipe analysis."""
        frame_interval = 2.5
        last_sample = 0.0
        try:
            async for frame_event in video_stream:
                now = time.time()
                if now - last_sample < frame_interval:
                    continue
                last_sample = now
                try:
                    frame = frame_event.frame
                    rgb_frame = frame.convert(rtc.VideoBufferType.RGB24)
                    result = analyser.analyse_frame(
                        bytes(rgb_frame.data), rgb_frame.width, rgb_frame.height, now
                    )
                    if result is not None:
                        body_frames.append(result)
                except Exception as exc:
                    logger.warning("Body language frame error: %s", exc)
        except asyncio.CancelledError:
            pass

    @ctx.room.on("track_subscribed")
    def on_track_subscribed(track, publication, participant):
        if track.kind == rtc.TrackKind.KIND_VIDEO and not _frame_task_holder:
            stream = rtc.VideoStream(track)
            task = asyncio.ensure_future(_sample_video_frames(stream))
            _frame_task_holder.append(task)

    @session.on("user_input_transcribed")
    def on_user_input(event):
        if event.is_final:
            text = str(event.transcript).strip()
            if text:
                transcript_lines.append(f"Candidate: {text}")
                utterances.append({
                    "text": text,
                    "timestamp": time.time(),
                    "word_count": len(text.split()),
                })

    @session.on("conversation_item_added")
    def on_conversation_item(event):
        item = getattr(event, "item", None)
        if item is None:
            return
        role = getattr(item, "role", None)
        text = getattr(item, "text_content", None)
        if callable(text):
            text = text()
        text = str(text or "").strip()
        if role == "assistant" and text:
            transcript_lines.append(f"Interviewer: {text}")

    @session.on("close")
    def on_close(_event):
        save_transcript(ctx.room.name, "\n".join(transcript_lines))
        if utterances:
            save_speech_data(ctx.room.name, utterances)
        # Cancel frame sampling and persist body language report
        for task in _frame_task_holder:
            if not task.done():
                task.cancel()
        try:
            report = compile_body_report(body_frames)
            save_body_data(ctx.room.name, report)
        except Exception as exc:
            logger.error("Body language report failed: %s", exc)
        finally:
            analyser.close()

    await session.start(
        room=ctx.room,
        agent=Agent(instructions=instructions),
    )

    avatar = bey.AvatarSession(avatar_id=os.environ["BEY_AVATAR_ID"])
    await avatar.start(session, room=ctx.room)

    await session.generate_reply(
        instructions="Welcome the candidate briefly, then begin with question 1 exactly as provided in your instructions."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)
