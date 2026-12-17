"""Temporary local handoff for transcripts produced by the LiveKit worker."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path


DATABASE_PATH = Path(__file__).with_name("interviews.db")


def _initialize(connection):
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS interview_transcripts (
            room_name TEXT PRIMARY KEY,
            transcript TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS interview_speech_data (
            room_name TEXT PRIMARY KEY,
            utterances TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS interview_body_data (
            room_name TEXT PRIMARY KEY,
            report TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS interview_slide_data (
            session_id TEXT PRIMARY KEY,
            analysis TEXT NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS interview_audience_data (
            session_id TEXT PRIMARY KEY,
            audience_type TEXT NOT NULL,
            evaluations TEXT NOT NULL
        )
        """
    )


def save_transcript(room_name, transcript, database_path=DATABASE_PATH):
    """Store the worker transcript until Streamlit finishes scoring it."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            connection.execute(
                """
                INSERT INTO interview_transcripts (room_name, transcript)
                VALUES (?, ?)
                ON CONFLICT(room_name) DO UPDATE SET transcript = excluded.transcript
                """,
                (room_name, transcript),
            )


def get_transcript(room_name, database_path=DATABASE_PATH, consume=False):
    """Read a transcript, optionally deleting it after successful scoring."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            row = connection.execute(
                "SELECT transcript FROM interview_transcripts WHERE room_name = ?",
                (room_name,),
            ).fetchone()
            if row and consume:
                connection.execute(
                    "DELETE FROM interview_transcripts WHERE room_name = ?",
                    (room_name,),
                )
    return row[0] if row else None


def save_speech_data(room_name, utterances, database_path=DATABASE_PATH):
    """Store utterance timing records until Streamlit retrieves them for analysis."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            connection.execute(
                """
                INSERT INTO interview_speech_data (room_name, utterances)
                VALUES (?, ?)
                ON CONFLICT(room_name) DO UPDATE SET utterances = excluded.utterances
                """,
                (room_name, json.dumps(utterances)),
            )


def get_speech_data(room_name, database_path=DATABASE_PATH, consume=False):
    """Read utterance timing records, optionally deleting them after retrieval."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            row = connection.execute(
                "SELECT utterances FROM interview_speech_data WHERE room_name = ?",
                (room_name,),
            ).fetchone()
            if row and consume:
                connection.execute(
                    "DELETE FROM interview_speech_data WHERE room_name = ?",
                    (room_name,),
                )
    return json.loads(row[0]) if row else None


def save_body_data(room_name, report, database_path=DATABASE_PATH):
    """Store body language analysis report until Streamlit retrieves it for scoring."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            connection.execute(
                """
                INSERT INTO interview_body_data (room_name, report)
                VALUES (?, ?)
                ON CONFLICT(room_name) DO UPDATE SET report = excluded.report
                """,
                (room_name, json.dumps(report)),
            )


def get_body_data(room_name, database_path=DATABASE_PATH, consume=False):
    """Read body language report, optionally deleting it after retrieval."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            row = connection.execute(
                "SELECT report FROM interview_body_data WHERE room_name = ?",
                (room_name,),
            ).fetchone()
            if row and consume:
                connection.execute(
                    "DELETE FROM interview_body_data WHERE room_name = ?",
                    (room_name,),
                )
    return json.loads(row[0]) if row else None


def save_slide_analysis(session_id, analysis, database_path=DATABASE_PATH):
    """Store slide analysis result keyed by session_id."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            connection.execute(
                """
                INSERT INTO interview_slide_data (session_id, analysis)
                VALUES (?, ?)
                ON CONFLICT(session_id) DO UPDATE SET analysis = excluded.analysis
                """,
                (session_id, json.dumps(analysis)),
            )


def get_slide_analysis(session_id, database_path=DATABASE_PATH):
    """Read slide analysis for a session, or None if not present."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            row = connection.execute(
                "SELECT analysis FROM interview_slide_data WHERE session_id = ?",
                (session_id,),
            ).fetchone()
    return json.loads(row[0]) if row else None


def save_audience_data(session_id, audience_type, evaluations, database_path=DATABASE_PATH):
    """Store audience simulation evaluations keyed by session_id."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            connection.execute(
                """
                INSERT INTO interview_audience_data (session_id, audience_type, evaluations)
                VALUES (?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    audience_type = excluded.audience_type,
                    evaluations = excluded.evaluations
                """,
                (session_id, audience_type, json.dumps(evaluations)),
            )


def get_audience_data(session_id, database_path=DATABASE_PATH):
    """Read audience simulation data for a session, or None if not present."""
    with closing(sqlite3.connect(database_path)) as connection:
        with connection:
            _initialize(connection)
            row = connection.execute(
                "SELECT audience_type, evaluations FROM interview_audience_data WHERE session_id = ?",
                (session_id,),
            ).fetchone()
    if row:
        return {"audience_type": row[0], "evaluations": json.loads(row[1])}
    return None