"""Speech and vocal delivery analysis for the AI Interviewer.

Provides three analysis paths:
  - Transcript-based: filler words, repetition, sentence structure, fluency
  - Timing-based: WPM, pauses (from utterance timestamps)
  - Signal-based: volume RMS, pitch variation (from raw audio frames via numpy)
"""

import re
import time
from collections import Counter
from typing import List, Dict, Any, Optional

try:
    import numpy as np
    _NUMPY_AVAILABLE = True
except ImportError:
    _NUMPY_AVAILABLE = False

# ---------------------------------------------------------------------------
# Language-specific filler word lists
# ---------------------------------------------------------------------------

_FILLER_WORDS: Dict[str, List[str]] = {
    "en": ["um", "uh", "like", "basically", "you know", "sort of", "kind of",
           "right", "actually", "literally", "i mean", "so", "well", "anyway",
           "just", "okay so", "alright"],
    "ar": ["يعني", "اممم", "اهه", "كيفما", "صراحة", "بصراحة", "يلا", "اا",
           "مم", "والله", "بس كده", "يعني كده"],
    "fr": ["euh", "ben", "bah", "voilà", "genre", "du coup", "enfin",
           "c'est à dire", "quoi"],
    "es": ["este", "eh", "o sea", "bueno", "pues", "o bueno", "básicamente",
           "en realidad", "tipo"],
    "de": ["ähm", "äh", "also", "quasi", "sozusagen", "halt", "irgendwie",
           "naja", "genau"],
    "it": ["ehm", "cioè", "praticamente", "tipo", "insomma", "allora",
           "diciamo", "boh"],
    "pt": ["é", "então", "tipo", "né", "sei lá", "basicamente", "cara"],
    "zh": ["那个", "就是", "然后", "对吧", "嗯"],
    "ja": ["えー", "あのー", "まあ", "えっと", "なんか"],
    "ko": ["음", "어", "그러니까", "뭐", "이제"],
    "tr": ["yani", "şey", "hani", "işte", "aslında"],
    "ru": ["эм", "ну", "вот", "как бы", "значит", "короче", "типа"],
    "nl": ["uh", "uhm", "eigenlijk", "zeg maar", "nou"],
    "pl": ["eee", "no", "jakby", "znaczy", "właśnie"],
    "sv": ["eh", "alltså", "liksom", "typ", "asså"],
}


def _get_fillers(language: str) -> List[str]:
    lang = str(language).lower().strip()[:2]
    return _FILLER_WORDS.get(lang, _FILLER_WORDS["en"])


# ---------------------------------------------------------------------------
# Transcript-based analysis
# ---------------------------------------------------------------------------

def _extract_candidate_text(full_transcript: str) -> str:
    """Pull only the candidate's lines from a combined transcript."""
    lines = []
    for line in full_transcript.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("candidate:"):
            text = stripped[len("candidate:"):].strip()
            if text:
                lines.append(text)
    if not lines:
        return full_transcript.strip()
    return " ".join(lines)


def _count_fillers(text: str, fillers: List[str]) -> Dict[str, int]:
    text_lower = text.lower()
    counts: Dict[str, int] = {}
    for filler in fillers:
        # Match whole-word occurrences for single-word fillers
        if " " in filler:
            count = text_lower.count(filler)
        else:
            count = len(re.findall(r'\b' + re.escape(filler) + r'\b', text_lower))
        if count:
            counts[filler] = count
    return counts


def _detect_repetition(text: str) -> List[str]:
    """Find repeated 2-4 word phrases used more than once."""
    words = re.findall(r'\b\w+\b', text.lower())
    repeated = []
    for n in (2, 3, 4):
        ngrams = [" ".join(words[i:i + n]) for i in range(len(words) - n + 1)]
        counts = Counter(ngrams)
        for phrase, count in counts.items():
            if count >= 2 and phrase not in repeated:
                # Skip purely functional phrases
                skip = {"in the", "at the", "of the", "and the", "to the",
                        "a lot", "as well", "i think", "i have"}
                if phrase not in skip:
                    repeated.append(f'"{phrase}" (×{count})')
    return repeated[:8]


def _detect_incomplete_sentences(text: str) -> int:
    """Count sentences that look unfinished (very short or ending mid-clause)."""
    sentences = re.split(r'[.!?]+', text)
    incomplete = 0
    for s in sentences:
        s = s.strip()
        word_count = len(s.split())
        if 0 < word_count < 4:
            incomplete += 1
    return incomplete


def analyse_transcript(text: str, language: str = "en") -> Dict[str, Any]:
    """Analyse transcript text for verbal quality signals."""
    candidate_text = _extract_candidate_text(text)
    if not candidate_text:
        return {}

    words = candidate_text.split()
    total_words = len(words)
    fillers = _get_fillers(language)
    filler_counts = _count_fillers(candidate_text, fillers)
    total_fillers = sum(filler_counts.values())
    filler_rate = round(total_fillers / max(total_words, 1) * 100, 1)

    repeated_phrases = _detect_repetition(candidate_text)
    incomplete_count = _detect_incomplete_sentences(candidate_text)

    # Simple fluency score: start at 10, deduct for fillers and structure issues
    fluency = 10.0
    if filler_rate > 15:
        fluency -= 3
    elif filler_rate > 8:
        fluency -= 2
    elif filler_rate > 3:
        fluency -= 1
    if len(repeated_phrases) > 4:
        fluency -= 2
    elif len(repeated_phrases) > 1:
        fluency -= 1
    if incomplete_count > 5:
        fluency -= 2
    elif incomplete_count > 2:
        fluency -= 1
    fluency = max(1.0, min(10.0, fluency))

    return {
        "total_words": total_words,
        "filler_counts": filler_counts,
        "total_fillers": total_fillers,
        "filler_rate_percent": filler_rate,
        "repeated_phrases": repeated_phrases,
        "incomplete_sentences": incomplete_count,
        "fluency_score": round(fluency, 1),
    }


# ---------------------------------------------------------------------------
# Timing-based analysis
# ---------------------------------------------------------------------------

def analyse_timing(utterances: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Compute WPM and pause durations from utterance timestamp records.

    Each utterance dict must have:
      - "text": str
      - "timestamp": float  (unix time when the utterance ended / was finalised)
      - "word_count": int
    """
    if not utterances:
        return {}

    total_words = sum(u.get("word_count", 0) for u in utterances)
    timestamps = [u["timestamp"] for u in utterances if "timestamp" in u]
    if len(timestamps) < 2:
        return {"total_words": total_words}

    total_duration_seconds = timestamps[-1] - timestamps[0]
    if total_duration_seconds <= 0:
        return {"total_words": total_words}

    overall_wpm = round(total_words / (total_duration_seconds / 60), 1)

    # Per-utterance WPM estimate using gap between consecutive timestamps
    per_utterance_wpm = []
    for i, utt in enumerate(utterances):
        if i == 0:
            continue
        gap = utterances[i]["timestamp"] - utterances[i - 1]["timestamp"]
        wc = utt.get("word_count", 0)
        if gap > 0 and wc > 0:
            per_utterance_wpm.append(round(wc / (gap / 60), 1))

    # Pauses: gaps between consecutive utterances above threshold
    pause_threshold = 2.0  # seconds
    pauses = []
    for i in range(1, len(utterances)):
        gap = utterances[i]["timestamp"] - utterances[i - 1]["timestamp"]
        # Subtract estimated speaking time for the utterance itself
        wc = utterances[i].get("word_count", 0)
        estimated_speech = wc / 2.5  # ~150 wpm = 2.5 words/sec
        actual_pause = gap - estimated_speech
        if actual_pause >= pause_threshold:
            pauses.append(round(actual_pause, 1))

    pace_label = "good"
    if overall_wpm < 100:
        pace_label = "too slow"
    elif overall_wpm > 180:
        pace_label = "too fast"

    wpm_values = per_utterance_wpm if per_utterance_wpm else [overall_wpm]
    wpm_range = (min(wpm_values), max(wpm_values)) if wpm_values else (overall_wpm, overall_wpm)

    return {
        "overall_wpm": overall_wpm,
        "pace_label": pace_label,
        "wpm_range": wpm_range,
        "total_duration_seconds": round(total_duration_seconds, 1),
        "pause_count": len(pauses),
        "pause_durations_seconds": pauses,
        "long_pause_count": sum(1 for p in pauses if p >= 5.0),
    }


# ---------------------------------------------------------------------------
# Audio signal analysis (requires numpy)
# ---------------------------------------------------------------------------

def analyse_audio_frames(
    frames: List[Any],
    sample_rate: int = 16000,
    num_channels: int = 1,
) -> Dict[str, Any]:
    """Analyse a list of raw PCM audio frames for volume and pitch variation.

    frames: list of bytes-like objects (int16 PCM samples).
    Returns empty dict if numpy is unavailable or no frames supplied.
    """
    if not _NUMPY_AVAILABLE or not frames:
        return {}

    try:
        raw = b"".join(bytes(f) for f in frames)
        samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        if num_channels > 1:
            samples = samples[::num_channels]  # take first channel
        if len(samples) == 0:
            return {}

        # Normalise to [-1, 1]
        samples = samples / 32768.0

        # --- Volume (RMS) ---
        chunk_size = sample_rate  # 1 second chunks
        chunks = [samples[i:i + chunk_size] for i in range(0, len(samples), chunk_size)]
        rms_values = [float(np.sqrt(np.mean(c ** 2))) for c in chunks if len(c) > 0]
        mean_rms = float(np.mean(rms_values)) if rms_values else 0.0
        rms_std = float(np.std(rms_values)) if rms_values else 0.0

        volume_label = "good"
        if mean_rms < 0.01:
            volume_label = "too quiet"
        elif mean_rms > 0.5:
            volume_label = "too loud"
        volume_consistency = "consistent" if rms_std < 0.05 else "variable"

        # --- Pitch variation via zero-crossing rate as a proxy ---
        # True F0 extraction requires dedicated libraries; ZCR gives a rough
        # indication of voiced vs unvoiced activity and tonal variation.
        zcr_values = []
        for chunk in chunks:
            if len(chunk) > 1:
                crossings = np.where(np.diff(np.sign(chunk)))[0]
                zcr = len(crossings) / (2.0 * len(chunk) / sample_rate)
                zcr_values.append(float(zcr))

        zcr_std = float(np.std(zcr_values)) if zcr_values else 0.0
        mean_zcr = float(np.mean(zcr_values)) if zcr_values else 0.0

        # Classify vocal variation from ZCR spread
        # Higher std relative to mean = more variation
        relative_variation = zcr_std / max(mean_zcr, 1.0)
        if relative_variation < 0.05:
            vocal_variation = "monotone"
        elif relative_variation < 0.15:
            vocal_variation = "moderate variation"
        else:
            vocal_variation = "good variation"

        return {
            "mean_rms": round(mean_rms, 4),
            "rms_std": round(rms_std, 4),
            "volume_label": volume_label,
            "volume_consistency": volume_consistency,
            "mean_zcr": round(mean_zcr, 1),
            "zcr_std": round(zcr_std, 1),
            "vocal_variation": vocal_variation,
            "analysis_method": "numpy_pcm",
        }
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Unified report compiler
# ---------------------------------------------------------------------------

def compile_speech_report(
    transcript_text: str,
    utterances: Optional[List[Dict[str, Any]]] = None,
    audio_frames: Optional[List[Any]] = None,
    sample_rate: int = 16000,
    language: str = "en",
) -> Dict[str, Any]:
    """Compile a complete speech analysis report from available data sources."""
    report: Dict[str, Any] = {
        "language": language,
        "generated_at": time.time(),
        "sources": [],
    }

    transcript_analysis = analyse_transcript(transcript_text, language)
    if transcript_analysis:
        report["transcript"] = transcript_analysis
        report["sources"].append("transcript")

    if utterances:
        timing_analysis = analyse_timing(utterances)
        if timing_analysis:
            report["timing"] = timing_analysis
            report["sources"].append("timing")

    if audio_frames:
        signal_analysis = analyse_audio_frames(audio_frames, sample_rate)
        if signal_analysis:
            report["signal"] = signal_analysis
            report["sources"].append("signal")

    return report
