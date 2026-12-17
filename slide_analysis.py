"""Structured PPTX extraction and AI-powered slide-by-slide analysis."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import Any

from ai_helpers import _call_groq, _lang_instruction


# ---------------------------------------------------------------------------
# Structured extraction
# ---------------------------------------------------------------------------

@dataclass
class SlideData:
    slide_number: int
    title: str
    body_text: str
    word_count: int
    bullet_count: int
    has_images: bool
    has_tables: bool
    has_charts: bool
    font_sizes: list[int]


def _resolve_font_size_pt(run, para) -> int | None:
    """Return font size in points, falling back to paragraph-level default run properties."""
    size = run.font.size
    if size is not None:
        return int(size / 12700)
    try:
        # paragraph-level defRPr — most common inheritance source
        _ADML = "http://schemas.openxmlformats.org/drawingml/2006/main"
        pPr = para._p.find(f"{{{_ADML}}}pPr")
        if pPr is not None:
            defRPr = pPr.find(f"{{{_ADML}}}defRPr")
            if defRPr is not None:
                sz = defRPr.get("sz")
                if sz:
                    return int(sz) // 100  # hundredths of a pt → pt
    except Exception:
        pass
    return None


def extract_slides(file_obj) -> list[SlideData]:
    """Extract per-slide structured data from a PPTX file object."""
    try:
        from pptx import Presentation
        from pptx.util import Pt
        from pptx.enum.shapes import MSO_SHAPE_TYPE
    except ImportError:
        raise RuntimeError("python-pptx is required for slide analysis.")

    # Reject legacy .ppt binary format — python-pptx cannot parse it
    name = getattr(file_obj, "name", "") or ""
    if name.lower().endswith(".ppt") and not name.lower().endswith(".pptx"):
        raise RuntimeError(
            f"'{name}' is a legacy .ppt file, which is not supported. "
            "Please convert it to .pptx using Microsoft PowerPoint "
            "(File → Save As → PowerPoint Presentation .pptx) or LibreOffice Impress."
        )

    file_obj.seek(0)
    prs = Presentation(io.BytesIO(file_obj.read()))
    slides: list[SlideData] = []

    for idx, slide in enumerate(prs.slides, start=1):
        title = ""
        body_parts: list[str] = []
        bullet_count = 0
        font_sizes: list[int] = []
        has_images = False
        has_tables = False
        has_charts = False

        for shape in slide.shapes:
            # Detect non-text shapes
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                has_images = True
            if shape.has_table:
                has_tables = True
            # Chart detection: use has_chart and OLE-embedded objects only;
            # do NOT treat all GROUP shapes as charts — they almost never are.
            try:
                if shape.has_chart:
                    has_charts = True
            except AttributeError:
                pass
            try:
                if shape.shape_type == MSO_SHAPE_TYPE.EMBEDDED_OLE_OBJECT:
                    has_charts = True
            except AttributeError:
                pass

            if not shape.has_text_frame:
                continue

            tf = shape.text_frame
            shape_text_parts: list[str] = []

            for para in tf.paragraphs:
                para_text = para.text.strip()
                if not para_text:
                    continue
                shape_text_parts.append(para_text)
                if para.runs:
                    bullet_count += 1
                for run in para.runs:
                    try:
                        pt = _resolve_font_size_pt(run, para)
                        if pt is not None:
                            font_sizes.append(pt)
                    except Exception:
                        pass

            shape_text = "\n".join(shape_text_parts).strip()
            if not shape_text:
                continue

            # First text shape with the word "title" in its placeholder name → title
            ph = shape.placeholder_format
            if ph is not None and ph.type is not None and str(ph.type) in ("CENTER_TITLE (3)", "TITLE (15)", "SUBTITLE (4)"):
                if not title:
                    title = shape_text
                    continue

            body_parts.append(shape_text)

        # Fallback: use the first text as title if none detected
        if not title and body_parts:
            title = body_parts.pop(0)

        body_text = "\n".join(body_parts).strip()
        words = (title + " " + body_text).split()

        slides.append(SlideData(
            slide_number=idx,
            title=title,
            body_text=body_text,
            word_count=len(words),
            bullet_count=bullet_count,
            has_images=has_images,
            has_tables=has_tables,
            has_charts=has_charts,
            font_sizes=sorted(set(font_sizes), reverse=True),
        ))

    return slides


# ---------------------------------------------------------------------------
# LLM analysis helpers
# ---------------------------------------------------------------------------

_SLIDE_ISSUE_SCHEMA = {
    "type": "object",
    "properties": {
        "slide_number": {"type": "integer"},
        "problem": {"type": "string"},
        "why_it_matters": {"type": "string"},
        "improvement": {"type": "string"},
        "example": {"type": "string"},
    },
    "required": ["slide_number", "problem", "why_it_matters", "improvement", "example"],
    "additionalProperties": False,
}

_PER_SLIDE_SCHEMA = {
    "type": "object",
    "properties": {
        "issues": {
            "type": "array",
            "items": _SLIDE_ISSUE_SCHEMA,
        },
        "slide_scores": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "slide_number": {"type": "integer"},
                    "score": {"type": "number"},
                    "summary": {"type": "string"},
                },
                "required": ["slide_number", "score", "summary"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["issues", "slide_scores"],
    "additionalProperties": False,
}

_OVERALL_SCHEMA = {
    "type": "object",
    "properties": {
        "overall_score": {"type": "number"},
        "opening_quality": {"type": "string"},
        "logical_flow": {"type": "string"},
        "conclusion_strength": {"type": "string"},
        "audience_suitability": {"type": "string"},
        "repetitions_or_gaps": {"type": "string"},
        "objective_achievement": {"type": "string"},
        "top_strengths": {"type": "array", "items": {"type": "string"}},
        "top_improvements": {"type": "array", "items": {"type": "string"}},
    },
    "required": [
        "overall_score", "opening_quality", "logical_flow", "conclusion_strength",
        "audience_suitability", "repetitions_or_gaps", "objective_achievement",
        "top_strengths", "top_improvements",
    ],
    "additionalProperties": False,
}


def _slides_summary_text(slides: list[SlideData]) -> str:
    """Format slides into a compact text block for the LLM prompt."""
    parts = []
    for s in slides:
        flags = []
        if s.has_images:
            # Note for LLM: image content is not available (text-only model)
            flags.append("image(structural-only)")
        if s.has_tables:
            flags.append("table")
        if s.has_charts:
            flags.append("chart")
        flag_str = f" [{', '.join(flags)}]" if flags else ""
        parts.append(
            f"[Slide {s.slide_number}]{flag_str}\n"
            f"Title: {s.title or '(no title)'}\n"
            f"Words: {s.word_count}  Bullets: {s.bullet_count}\n"
            f"Content: {s.body_text[:400] or '(no text)'}"
        )
    return "\n\n".join(parts)


BATCH_SIZE = 20  # max slides per LLM call; keeps token usage within Groq limits


def _run_per_slide_batch(
    slides_batch: list[SlideData], role: str, lang_instr: str
) -> dict[str, Any]:
    """Run per-slide analysis on a single batch of slides."""
    summary = _slides_summary_text(slides_batch)
    messages = [
        {
            "role": "system",
            "content": (
                f"You are an expert presentation coach evaluating a presentation for the role of {role}. "
                f"{lang_instr} "
                "Analyse each slide for: title clarity, text density (too much or too little), "
                "readability, content hierarchy, font size issues, visual support (images/charts/tables), "
                "alignment consistency, and whether the content is self-explanatory. "
                "Report up to 2 issues per slide where you find genuine problems. "
                "Score each slide 1–10. Do NOT invent content that is not shown. "
                "Image content cannot be read — only note that images are present."
            ),
        },
        {
            "role": "user",
            "content": f"Presentation slides:\n\n{summary}",
        },
    ]
    return _call_groq(messages, "per_slide_analysis", _PER_SLIDE_SCHEMA)


def analyse_slides(slides: list[SlideData], role: str, language: str = "en") -> dict[str, Any]:
    """
    Run per-slide and whole-deck LLM analysis.

    Returns a dict with keys:
      per_slide_issues, slide_scores, overall_score, opening_quality,
      logical_flow, conclusion_strength, audience_suitability,
      repetitions_or_gaps, objective_achievement, top_strengths, top_improvements,
      slide_count, [analysis_warnings], [image_analysis_note]
    """
    if not slides:
        return {"slide_count": 0, "per_slide_issues": [], "slide_scores": []}

    lang_instr = _lang_instruction(language)

    # --- Per-slide analysis — batched to stay within token limits ---
    all_issues: list = []
    all_slide_scores: list = []
    failed_ranges: list[tuple[int, int]] = []

    for batch_start in range(0, len(slides), BATCH_SIZE):
        batch = slides[batch_start: batch_start + BATCH_SIZE]
        try:
            result = _run_per_slide_batch(batch, role, lang_instr)
            all_issues.extend(result.get("issues", []))
            all_slide_scores.extend(result.get("slide_scores", []))
        except Exception:
            failed_ranges.append((batch[0].slide_number, batch[-1].slide_number))

    # --- Whole-deck analysis on titles only (never batched) ---
    titles_only = "\n".join(
        f"Slide {s.slide_number}: {s.title or '(no title)'}" for s in slides
    )
    full_summary = _slides_summary_text(slides)
    overall_messages = [
        {
            "role": "system",
            "content": (
                f"You are an expert presentation coach evaluating a full presentation for the role of {role}. "
                f"{lang_instr} "
                "Evaluate: opening/intro quality, logical sequence and narrative flow, "
                "repetitions or information gaps, conclusion strength, objective achievement, "
                "and audience suitability. Score the whole deck 1–10."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Slide titles (outline):\n{titles_only}\n\n"
                f"Full slide content:\n\n{full_summary}"
            ),
        },
    ]
    overall_result = _call_groq(overall_messages, "overall_presentation_analysis", _OVERALL_SCHEMA)

    output: dict[str, Any] = {
        "slide_count": len(slides),
        "per_slide_issues": all_issues,
        "slide_scores": all_slide_scores,
        **overall_result,
    }

    if failed_ranges:
        output["analysis_warnings"] = [
            f"Slides {s}–{e} could not be analysed due to a processing error."
            for s, e in failed_ranges
        ]

    if any(s.has_images for s in slides):
        output["image_analysis_note"] = (
            "Image content analysis is not available — the current model is text-only. "
            "Slides with images are flagged structurally, but image content was not evaluated."
        )

    return output
