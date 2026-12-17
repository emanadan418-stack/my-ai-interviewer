"""AI Interviewer — Streamlit application."""

import html
import time
import uuid

import streamlit as st

from ai_helpers import evaluate_answer, evaluate_audience_answer, make_followup, make_questions, score_interview, teach_material, answer_teach_question, AUDIENCE_TYPES
from avatar import create_interviewer, get_conversation_text, get_minutes_left
from auth import render_login, render_signup
from utils import clean_one_line, read_resume
from document_processor import extract_multiple_documents
from landing import render_landing
from interview_store import get_speech_data, save_slide_analysis, get_slide_analysis, save_audience_data, get_audience_data
from speech_analysis import compile_speech_report
from slide_analysis import extract_slides, analyse_slides

st.set_page_config(
    page_title="AI Interviewer",
    layout="wide",
)

view = st.query_params.get("view")
if view == "login":
    render_login()
    st.stop()
if view == "signup":
    render_signup()
    st.stop()
if view != "interview":
    render_landing()
    st.stop()
if (
    st.query_params.get("demo") != "1"
    and not st.session_state.get("authenticated_email")
):
    render_login()
    st.stop()


USER_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
    '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-5 4-7 8-7s7 2 8 7"/></svg>'
)

SLIDES_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    '<rect x="2" y="3" width="20" height="14" rx="2"/>'
    '<path d="M8 21h8M12 17v4"/>'
    '<path d="M7 8h10M7 11h7"/>'
    '</svg>'
)


def apply_styles():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
        :root {
            --charcoal: #1b2a19;
            --charcoal-mid: #2d4028;
            --sage: #4a6e38;
            --sage-light: #6b9455;
            --lime: #6fa12e;
            --lime-soft: #c0dc96;
            --ivory: #f4efe6;
            --ivory-dark: #ebe5d8;
            --bronze: #9e7340;
            --bronze-light: #c9a56a;
            --ink: #0f1a0d;
            --muted: #5b6b4a;
            --line: #cdd5be;
            --soft: #f8f5ef;
            --white: #ffffff;
            --success: #2a7a2a;
            --warning: #c27a1a;
            --danger: #c43030;
        }
        html, body, [class*="st-"], button, input, textarea, select {
            font-family: "Manrope", Arial, sans-serif;
        }

        /* ── Page background ── */
        [data-testid="stAppViewContainer"] {
            background: linear-gradient(160deg, #f0f4ea 0%, var(--ivory-dark) 100%);
            color: var(--ink);
        }
        [data-testid="stSidebar"] { display: none; }
        [data-testid="stHeader"] { background: transparent; height: 0 !important; }
        [data-testid="stToolbar"], [data-testid="stStatusWidget"],
        [data-testid="stDecoration"], [data-testid="stAppDeployButton"] { display: none !important; }

        /* ── Remove Streamlit default padding ── */
        [data-testid="stMainBlockContainer"] {
            padding: 0 !important;
            max-width: 100% !important;
            margin: 0 !important;
        }
        [data-testid="stMain"] { padding: 0 !important; }
        section[data-testid="stMain"] > div { padding: 0 !important; }

        /* ── Full-width sticky topbar ── */
        .topbar {
            position: sticky; top: 0; z-index: 100;
            display: flex; align-items: center; justify-content: space-between;
            padding: 0 36px; height: 64px;
            background: var(--charcoal);
            border-bottom: 1px solid rgba(255,255,255,.08);
            box-shadow: 0 2px 16px rgba(0,0,0,.18);
        }
        .topbar-brand { display: flex; align-items: center; gap: 12px; }
        .topbar-brand-mark {
            display: grid; width: 38px; height: 38px; place-items: center;
            border-radius: 10px; background: var(--sage);
            box-shadow: 0 4px 12px rgba(74,110,56,.4);
        }
        .topbar-brand-mark svg { width: 22px; height: 22px; }
        .topbar-title { color: #fff; font-size: 15px; font-weight: 800; letter-spacing: -.01em; }
        .topbar-subtitle { color: rgba(255,255,255,.5); font-size: 10px; font-weight: 700; letter-spacing: .1em; }
        .topbar-right { display: flex; align-items: center; gap: 12px; }
        .topbar-user {
            display: flex; align-items: center; gap: 8px;
            padding: 6px 14px; border-radius: 999px;
            background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.12);
            color: rgba(255,255,255,.85); font-size: 12.5px; font-weight: 600;
        }
        .topbar-dot { width: 7px; height: 7px; border-radius: 50%; background: #5cb030; flex-shrink: 0; }

        /* ── Page content wrapper ── */
        .page-wrap {
            max-width: 1200px; margin: 0 auto;
            padding: 36px 36px 60px;
        }
        .page-wrap-narrow {
            max-width: 760px; margin: 0 auto;
            padding: 36px 36px 60px;
        }
        .page-wrap-mid {
            max-width: 980px; margin: 0 auto;
            padding: 36px 36px 60px;
        }

        /* ── Dashboard layout ── */
        .dash-layout { display: grid; grid-template-columns: 1fr 380px; gap: 36px; align-items: start; }
        .dash-hero-title {
            font-size: 38px; font-weight: 800; letter-spacing: -.8px;
            color: var(--ink); line-height: 1.15; margin: 0 0 14px;
        }
        .dash-hero-title span { color: var(--sage); }
        .dash-hero-sub {
            color: var(--muted); font-size: 16px; line-height: 1.65;
            margin: 0 0 28px; max-width: 540px;
        }
        .how-steps { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 32px 0 0; }
        .how-step {
            text-align: center; padding: 18px 12px;
            border: 1px solid var(--line); border-radius: 14px;
            background: var(--white); transition: .2s ease;
        }
        .how-step:hover { border-color: #a0c880; transform: translateY(-2px); }
        .how-step-num {
            width: 32px; height: 32px; border-radius: 50%;
            background: var(--charcoal); color: white;
            font-size: 12px; font-weight: 800;
            display: grid; place-items: center; margin: 0 auto 10px;
        }
        .how-step small { display: block; color: var(--sage); font-size: 10px; font-weight: 800; letter-spacing: .06em; margin-bottom: 4px; }
        .how-step span { font-size: 12.5px; font-weight: 700; color: var(--ink); line-height: 1.4; }

        /* ── Coach panel (dashboard right) ── */
        .coach-panel {
            border: 1px solid var(--line); border-radius: 20px;
            overflow: hidden; background: var(--white);
            box-shadow: 0 8px 32px rgba(27,42,25,.08);
        }
        .coach-panel-head {
            background: linear-gradient(135deg, var(--charcoal), var(--charcoal-mid));
            padding: 28px 24px 24px;
            color: white;
        }
        .coach-avatar-ring {
            width: 72px; height: 72px; border-radius: 50%;
            background: linear-gradient(135deg, var(--sage), var(--lime));
            display: grid; place-items: center;
            font-size: 28px; font-weight: 800; color: white;
            margin: 0 0 14px;
            box-shadow: 0 6px 20px rgba(74,110,56,.4);
        }
        .coach-name { font-size: 20px; font-weight: 800; margin: 0 0 4px; }
        .coach-role { font-size: 12px; font-weight: 600; opacity: .6; letter-spacing: .06em; text-transform: uppercase; }
        .coach-panel-body { padding: 20px 24px 24px; }
        .coach-feat { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 14px; }
        .coach-feat-icon { font-size: 18px; flex-shrink: 0; margin-top: 1px; }
        .coach-feat-title { font-size: 13px; font-weight: 800; color: var(--ink); margin: 0 0 2px; }
        .coach-feat-desc { font-size: 12px; color: var(--muted); line-height: 1.45; margin: 0; }
        .coach-feat-desc a, .coach-feat-desc a:visited { color: var(--muted); text-decoration: none; }

        /* ── Section label ── */
        .section-label {
            font-size: 11px; font-weight: 800; letter-spacing: .07em; color: var(--charcoal);
            text-transform: uppercase; margin: 20px 0 8px; display: block;
        }

        /* ── Practice chat / messages ── */
        .msg { display: flex; align-items: flex-end; gap: 10px; margin: 6px 0; }
        .msg.me { flex-direction: row-reverse; }
        .av {
            display: grid; flex: 0 0 36px; width: 36px; height: 36px; place-items: center;
            border-radius: 50%; color: #fff; font-size: 15px; font-weight: 800;
            background: var(--sage);
            box-shadow: 0 4px 12px rgba(74,110,56,.28);
            flex-shrink: 0;
        }
        .av.user { background: #f0f5eb; border: 1px solid #c8ddb8; box-shadow: none; }
        .av.user svg { width: 18px; height: 18px; stroke: var(--sage); }
        .bubble {
            max-width: 80%; padding: 12px 16px; border-radius: 16px; border-bottom-left-radius: 4px;
            background: #eef4e8; border: 1px solid #d4e8c4; color: var(--ink);
            font-size: 14.5px; line-height: 1.6;
        }
        .msg.me .bubble {
            border-radius: 16px; border-bottom-right-radius: 4px;
            color: #fff; font-weight: 600; border: 0;
            background: linear-gradient(180deg, var(--charcoal-mid) 0%, var(--charcoal) 100%);
            box-shadow: 0 6px 14px -3px rgba(27,42,25,.4);
        }
        .who { display: block; color: var(--charcoal); font-size: 10px; font-weight: 800; letter-spacing: .08em; margin-bottom: 4px; opacity: .7; }
        .typing { display: inline-flex; align-items: center; gap: 4px; height: 18px; }
        .typing i { width: 5px; height: 5px; border-radius: 50%; background: #94a378; animation: pulse 1.4s ease-in-out infinite; }
        .typing i:nth-child(2) { animation-delay: .2s; }
        .typing i:nth-child(3) { animation-delay: .4s; }
        @keyframes pulse { 0%, 100% { opacity: .3; transform: scale(.85); } 50% { opacity: 1; transform: scale(1); } }

        /* ── Teaching workspace ── */
        .teach-layout { display: grid; grid-template-columns: 320px 1fr; gap: 28px; align-items: start; }
        .teach-outline {
            background: var(--white); border: 1px solid var(--line);
            border-radius: 16px; padding: 22px; position: sticky; top: 84px;
        }
        .teach-outline-title { font-size: 13px; font-weight: 800; color: var(--charcoal); margin: 0 0 14px; text-transform: uppercase; letter-spacing: .06em; }
        .key-point {
            display: flex; align-items: flex-start; gap: 10px;
            padding: 10px 0; border-bottom: 1px solid var(--line);
        }
        .key-point:last-child { border-bottom: 0; }
        .key-point-num {
            width: 22px; height: 22px; border-radius: 50%; background: var(--charcoal);
            color: white; font-size: 10px; font-weight: 800;
            display: grid; place-items: center; flex-shrink: 0; margin-top: 1px;
        }
        .key-point-text { font-size: 13px; color: var(--ink); line-height: 1.5; }
        .teach-main {
            background: var(--white); border: 1px solid var(--line);
            border-radius: 16px; padding: 28px;
        }
        .teach-section-title { font-size: 11px; font-weight: 800; letter-spacing: .08em; color: var(--muted); text-transform: uppercase; margin: 0 0 16px; }

        /* ── Video workspace ── */
        .video-layout { display: grid; grid-template-columns: 280px 1fr; gap: 24px; align-items: start; }
        .video-info-panel {
            background: var(--charcoal); border-radius: 16px; padding: 24px; color: white;
        }
        .video-info-label { font-size: 10px; font-weight: 800; letter-spacing: .08em; opacity: .5; text-transform: uppercase; margin-bottom: 6px; }
        .video-info-value { font-size: 15px; font-weight: 700; margin-bottom: 20px; color: white; }
        .video-frame-wrap { border-radius: 16px; overflow: hidden; background: #0d1117; }

        /* ── Setup / onboarding card ── */
        .form-card {
            background: var(--white); border: 1px solid var(--line);
            border-radius: 20px; padding: 32px;
            box-shadow: 0 4px 24px rgba(27,42,25,.05);
        }
        .page-title { font-size: 28px; font-weight: 800; letter-spacing: -.5px; color: var(--ink); margin: 0 0 6px; }
        .page-sub { color: var(--muted); font-size: 15px; line-height: 1.6; margin: 0 0 28px; }

        /* ── Shared Streamlit overrides ── */
        [data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
        [data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3,
        [data-testid="stMain"] [data-testid="stWidgetLabel"],
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] { color: var(--ink); }
        /* Suppress Streamlit's automatic hyperlink/span coloring inside content */
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] a:not([href]) { color: inherit !important; text-decoration: none; }
        /* Radio and checkbox label links/spans should not be colored */
        [data-testid="stMain"] [data-testid="stRadio"] label a,
        [data-testid="stMain"] [data-testid="stRadio"] label span,
        [data-testid="stMain"] [data-testid="stCheckbox"] label a,
        [data-testid="stMain"] [data-testid="stCheckbox"] label span { color: var(--ink) !important; }
        /* Bubble text should always be ink, suppress any link or span coloring */
        .bubble, .bubble p, .bubble span, .bubble a { color: var(--ink) !important; }
        .msg.me .bubble, .msg.me .bubble p, .msg.me .bubble span, .msg.me .bubble a { color: #fff !important; }
        [data-testid="stMain"] h1 { font-size: 24px; font-weight: 800; letter-spacing: -.4px; padding: 0; }
        [data-testid="stMain"] h2, [data-testid="stMain"] h3 { font-size: 16px; font-weight: 800; letter-spacing: -.2px; margin-top: .4rem; padding: 0; }
        [data-testid="stCaptionContainer"], [data-testid="stMain"] [data-testid="stCaptionContainer"] p { color: var(--muted); }
        [data-testid="stHorizontalBlock"] { align-items: center; }
        [data-testid="stMain"] button {
            min-height: 40px; border-radius: 10px; border: 1px solid var(--line);
            color: var(--ink); background: var(--white); font-weight: 700; font-size: 13.5px;
            transition: border-color .18s, box-shadow .18s, transform .18s, color .18s;
        }
        [data-testid="stMain"] button:hover { border-color: #a0c880; box-shadow: 0 6px 16px rgba(27,42,25,.07); color: var(--sage); transform: translateY(-1px); }
        [data-testid="stMain"] button[kind="primary"],
        [data-testid="stBaseButton-primary"] { border-color: var(--charcoal); color: #fff !important; background: var(--charcoal); box-shadow: 0 6px 16px rgba(27,42,25,.20); }
        [data-testid="stMain"] button[kind="primary"]:hover,
        [data-testid="stBaseButton-primary"]:hover { border-color: var(--charcoal-mid); background: var(--charcoal-mid); color: #fff !important; }
        [data-testid="stMain"] button[kind="primary"] p,
        [data-testid="stMain"] button[kind="primary"] span,
        [data-testid="stBaseButton-primary"] p,
        [data-testid="stBaseButton-primary"] span { color: #fff !important; }
        [data-testid="stFileUploader"] section { border: 1px dashed #a8c888; border-radius: 12px; background: #f5f9f0; padding: 1rem; }
        [data-testid="stFileUploader"] { margin-top: 6px; }
        [data-testid="stFileUploader"] section * { color: var(--ink); }
        [data-testid="stFileUploader"] section small, [data-testid="stFileUploader"] section span { color: var(--muted); }
        [data-testid="stFileUploader"] button [data-testid="stIconMaterial"] { display: none !important; }
        [data-testid="stAlert"] { border: 1px solid var(--line); border-radius: 11px; background: var(--soft); color: var(--ink); }
        [data-testid="stAlert"] * { color: var(--ink); }
        [data-testid="stMetric"] { padding: 14px 16px; border: 1px solid var(--line); border-radius: 14px; background: var(--white); }
        [data-testid="stMetricLabel"] p { color: var(--muted); font-size: 11.5px; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; }
        [data-testid="stMetricValue"] { color: var(--charcoal); font-weight: 800; letter-spacing: -.5px; }
        [data-testid="stExpander"], [data-testid="stExpander"] details { border: 1px solid var(--line) !important; border-radius: 13px; background: var(--white); }
        [data-testid="stExpander"] summary { padding: .7rem 1rem; font-weight: 700; }
        [data-testid="stExpander"] summary:hover { color: var(--sage); }
        [data-testid="stMain"] [data-testid="stWidgetLabel"] p { font-weight: 700; font-size: 13.5px; }
        [data-testid="stMain"] [data-testid="stTextArea"] textarea { border-radius: 11px; font-size: 14.5px; line-height: 1.6; }
        [data-testid="stMain"] [data-testid="stSpinner"] { color: var(--muted); }
        [data-testid="stLinkButton"] a { border-radius: 10px; border: 1px solid var(--line); color: var(--ink); font-weight: 700; background: var(--white); }
        [data-testid="stMain"] [data-testid="stTextInput"] input { border-radius: 10px; color: var(--ink); background: var(--white); border-color: var(--line); }
        [data-testid="stMain"] input::placeholder, [data-testid="stMain"] textarea::placeholder { color: var(--muted) !important; opacity: .7; }
        [data-testid="stMain"] [data-testid="stTextInput"] input::placeholder { color: var(--muted) !important; opacity: .7; }
        [data-testid="stProgress"] > div { background: var(--sage) !important; }
        /* Ensure checkbox and radio labels are always readable */
        [data-testid="stMain"] [data-testid="stCheckbox"] label p,
        [data-testid="stMain"] [data-testid="stCheckbox"] label span,
        [data-testid="stMain"] [data-testid="stRadio"] label p { color: var(--ink) !important; }
        /* Goal option labels */
        [data-testid="stMain"] [data-testid="stCheckbox"] [data-testid="stMarkdownContainer"] p { color: var(--ink) !important; font-weight: 600; }
        /* Section labels inside form groups must not duplicate widget labels */
        [data-testid="stMain"] [data-testid="stWidgetLabel"] { margin-bottom: 0; }
        /* Ensure no overlapping from section-label spans preceding widgets */
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] span.section-label { margin-top: 0; }
        @media (max-width: 900px) {
            .dash-layout, .teach-layout, .video-layout { grid-template-columns: 1fr; }
            .how-steps { grid-template-columns: 1fr 1fr; }
            .page-wrap, .page-wrap-narrow, .page-wrap-mid { padding: 20px 16px 40px; }
            .topbar { padding: 0 16px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def clear_session():
    account_email = st.session_state.get("authenticated_email")
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    if account_email:
        st.session_state.authenticated_email = account_email
    st.session_state.step = "dashboard"
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.language = "en"
    st.session_state.audience_type = "general"
    st.session_state.audience_evaluations = []
    st.session_state.minutes_left = None
    st.session_state.minutes_checked = False
    st.session_state.name = ""
    st.session_state.goals = ["practise"]
    st.session_state.comm_level = "familiar"
    st.session_state.n_questions = 5


def initialise_session():
    if "step" not in st.session_state:
        clear_session()


def show_topbar():
    account_email = st.session_state.get("authenticated_email")
    user_display = html.escape(account_email) if account_email else "Guest demo"
    st.markdown(
        f"""
        <div class="topbar">
            <div class="topbar-brand">
                <span class="topbar-brand-mark">{SLIDES_ICON}</span>
                <div>
                    <div class="topbar-title">AI Interviewer</div>
                    <div class="topbar-subtitle">POWERED BY PRIYA</div>
                </div>
            </div>
            <div class="topbar-right">
                <div class="topbar-user">
                    <span class="topbar-dot"></span>
                    {user_display}
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if account_email:
        _, logout = st.columns([6, 1])
        with logout:
            if st.button("Log out", use_container_width=True, key="topbar_logout"):
                clear_session()
                st.session_state.pop("authenticated_email", None)
                st.query_params.clear()
                st.query_params["view"] = "login"
                st.rerun()


def _check_free_minutes():
    if not st.session_state.get("minutes_checked", False):
        with st.spinner("Checking avatar availability..."):
            st.session_state.minutes_left = get_minutes_left()
        st.session_state.minutes_checked = True


def show_dashboard():
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 0 0 80px !important;
            max-width: 100% !important;
            margin: 0 !important;
        }
        /* ── Landing page layout ── */
        .lp-hero {
            text-align: center;
            padding: 72px 24px 40px;
            max-width: 680px;
            margin: 0 auto;
        }
        .lp-eyebrow {
            display: inline-block;
            font-size: 11px; font-weight: 800;
            letter-spacing: .1em; text-transform: uppercase;
            color: var(--sage);
            border: 1px solid var(--line);
            border-radius: 999px;
            padding: 5px 16px;
            margin-bottom: 24px;
        }
        .lp-headline {
            font-size: 54px; font-weight: 900;
            letter-spacing: -2.5px; line-height: 1.07;
            color: var(--ink); margin: 0 0 18px;
        }
        .lp-sub {
            font-size: 17px; color: var(--muted);
            line-height: 1.65; margin: 0 auto;
            max-width: 460px;
        }
        .lp-cta-wrap {
            display: flex; gap: 10px;
            justify-content: center;
            margin: 32px auto 0;
            max-width: 400px;
        }
        /* Stats strip */
        .lp-stats {
            display: flex; align-items: center; justify-content: center;
            border-top: 1px solid var(--line);
            border-bottom: 1px solid var(--line);
            margin: 24px 0 0; padding: 20px 0;
        }
        .lp-stat {
            display: flex; flex-direction: column;
            align-items: center; gap: 3px;
            padding: 0 52px;
        }
        .lp-stat-n {
            font-size: 20px; font-weight: 900;
            color: var(--ink); letter-spacing: -.5px;
        }
        .lp-stat-l {
            font-size: 11px; font-weight: 600;
            color: var(--muted); text-transform: uppercase; letter-spacing: .06em;
        }
        .lp-divider { width: 1px; height: 28px; background: var(--line); }
        /* Process strip */
        .lp-section {
            max-width: 1080px; margin: 0 auto; padding: 56px 32px;
        }
        .lp-section-label {
            font-size: 11px; font-weight: 800;
            letter-spacing: .1em; text-transform: uppercase;
            color: var(--muted); text-align: center; margin-bottom: 36px;
        }
        .lp-steps {
            display: flex; align-items: flex-start;
            justify-content: center; gap: 0;
        }
        .lp-step { flex: 1; text-align: center; padding: 0 20px; }
        .lp-step-n {
            font-size: 11px; font-weight: 900; letter-spacing: .08em;
            color: var(--sage); margin-bottom: 10px;
        }
        .lp-step-title {
            font-size: 15px; font-weight: 800;
            color: var(--ink); margin-bottom: 8px;
        }
        .lp-step-desc { font-size: 13px; color: var(--muted); line-height: 1.55; }
        .lp-step-arr {
            font-size: 18px; color: var(--line);
            padding-top: 8px; flex-shrink: 0; line-height: 1;
        }
        /* Feature grid */
        .lp-feat-section {
            max-width: 1080px; margin: 0 auto; padding: 0 32px 60px;
            border-top: 1px solid var(--line);
            padding-top: 56px;
        }
        .lp-feat-grid {
            display: grid; grid-template-columns: repeat(4, 1fr);
            border: 1px solid var(--line); border-radius: 16px;
            overflow: hidden; background: var(--line); gap: 1px;
            margin-top: 36px;
        }
        .lp-feat-card {
            background: var(--white); padding: 28px 22px;
        }
        .lp-feat-mark {
            font-size: 22px; color: var(--charcoal);
            margin-bottom: 14px; line-height: 1;
            font-weight: 900;
        }
        .lp-feat-title {
            font-size: 14px; font-weight: 800;
            color: var(--ink); margin-bottom: 8px;
        }
        .lp-feat-body {
            font-size: 13px; color: var(--muted); line-height: 1.55;
        }
        @media (max-width: 900px) {
            .lp-headline { font-size: 36px; letter-spacing: -1.5px; }
            .lp-feat-grid { grid-template-columns: repeat(2, 1fr); }
            .lp-steps { flex-direction: column; align-items: center; }
            .lp-step-arr { transform: rotate(90deg); padding: 8px 0; }
            .lp-stat { padding: 0 24px; }
        }
        </style>""",
        unsafe_allow_html=True,
    )

    # ── Hero ──
    st.markdown(
        """
        <div class="lp-hero">
            <div class="lp-eyebrow">AI Presentation Coaching</div>
            <h1 class="lp-headline">Become a confident<br>presenter.</h1>
            <p class="lp-sub">Upload your slides. Practice with Priya.
            Walk into any room ready.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── CTA buttons — centred via columns ──
    _gap, cta_col, _gap2 = st.columns([2, 3, 2])
    with cta_col:
        bl, br = st.columns([1, 1])
        with bl:
            if st.button("▶  Start session", type="primary", use_container_width=True):
                st.session_state.step = "onboarding"
                st.rerun()
        with br:
            if st.button("Continue session", use_container_width=True,
                         disabled=not st.session_state.get("questions")):
                st.session_state.step = "practice_choose"
                st.rerun()

    # ── Stats strip ──
    st.markdown(
        """
        <div class="lp-stats">
            <div class="lp-stat">
                <span class="lp-stat-n">4</span>
                <span class="lp-stat-l">Coaching steps</span>
            </div>
            <div class="lp-divider"></div>
            <div class="lp-stat">
                <span class="lp-stat-n">Real-time</span>
                <span class="lp-stat-l">AI feedback</span>
            </div>
            <div class="lp-divider"></div>
            <div class="lp-stat">
                <span class="lp-stat-n">Video</span>
                <span class="lp-stat-l">Live avatar coach</span>
            </div>
            <div class="lp-divider"></div>
            <div class="lp-stat">
                <span class="lp-stat-n">Scored</span>
                <span class="lp-stat-l">Full report</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Process strip ──
    st.markdown(
        """
        <div class="lp-section">
            <div class="lp-section-label">How it works</div>
            <div class="lp-steps">
                <div class="lp-step">
                    <div class="lp-step-n">01</div>
                    <div class="lp-step-title">Upload</div>
                    <div class="lp-step-desc">PDF, PPTX, or DOCX — any presentation format works</div>
                </div>
                <div class="lp-step-arr">→</div>
                <div class="lp-step">
                    <div class="lp-step-n">02</div>
                    <div class="lp-step-title">Configure</div>
                    <div class="lp-step-desc">Set your audience, goal, and experience level</div>
                </div>
                <div class="lp-step-arr">→</div>
                <div class="lp-step">
                    <div class="lp-step-n">03</div>
                    <div class="lp-step-title">Learn &amp; Practise</div>
                    <div class="lp-step-desc">Priya teaches your material, then challenges you on it</div>
                </div>
                <div class="lp-step-arr">→</div>
                <div class="lp-step">
                    <div class="lp-step-n">04</div>
                    <div class="lp-step-title">Review</div>
                    <div class="lp-step-desc">Full scored report — clarity, structure, and delivery</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Feature grid ──
    st.markdown(
        """
        <div class="lp-feat-section">
            <div class="lp-section-label">What Priya does</div>
            <div class="lp-feat-grid">
                <div class="lp-feat-card">
                    <div class="lp-feat-mark">✦</div>
                    <div class="lp-feat-title">Teaches before it tests</div>
                    <div class="lp-feat-body">For beginners, Priya explains your material section by section — no cold-start guessing.</div>
                </div>
                <div class="lp-feat-card">
                    <div class="lp-feat-mark">◈</div>
                    <div class="lp-feat-title">Questions from your content</div>
                    <div class="lp-feat-body">Every question is generated from your actual slides, not a generic template bank.</div>
                </div>
                <div class="lp-feat-card">
                    <div class="lp-feat-mark">▣</div>
                    <div class="lp-feat-title">Live video coaching</div>
                    <div class="lp-feat-body">Practice with a real AI video avatar powered by Beyond Presence and LiveKit.</div>
                </div>
                <div class="lp-feat-card">
                    <div class="lp-feat-mark">◎</div>
                    <div class="lp-feat-title">Scored feedback</div>
                    <div class="lp-feat-body">Slide scores, speaking analysis, body language, and simulated audience reactions.</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_setup_screen():
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 40px 36px 60px !important;
            max-width: 760px !important;
            margin: 0 auto !important;
            background: var(--white);
            border-radius: 20px;
            box-shadow: 0 4px 32px rgba(27,42,25,.06);
        }
        </style>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<h1 style="font-size:28px;font-weight:800;letter-spacing:-.5px;color:var(--ink);margin:0 0 6px">'
        "New Practice Session</h1>"
        '<p style="color:var(--muted);font-size:15px;line-height:1.6;margin:0 0 20px">'
        "Upload your presentation materials and configure your session.</p>",
        unsafe_allow_html=True,
    )

    # ── Documents ──────────────────────────────────────────────────────────────
    st.markdown('<span class="section-label">1 · Presentation Materials</span>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "Upload PDF, PPTX, DOCX files (multiple allowed)",
        type=["pdf", "pptx", "ppt", "docx", "doc"],
        accept_multiple_files=True,
        label_visibility="collapsed",
        key="setup_upload",
    )
    if not uploaded_files:
        st.caption("Drag and drop your slides, notes or supporting documents here.")

    # ── Topic ──────────────────────────────────────────────────────────────────
    st.markdown('<span class="section-label">2 · Presentation Topic (optional)</span>', unsafe_allow_html=True)
    topic_input = st.text_input(
        "Presentation topic",
        value=st.session_state.get("topic_draft", ""),
        placeholder="e.g. Climate Change Mitigation, Q4 Revenue Strategy, AI in Healthcare",
        label_visibility="collapsed",
        key="setup_topic",
    )

    # ── Audience ───────────────────────────────────────────────────────────────
    st.markdown('<span class="section-label">3 · Target Audience</span>', unsafe_allow_html=True)
    _aud_keys = list(AUDIENCE_TYPES.keys())
    _aud_labels = [v["label"] for v in AUDIENCE_TYPES.values()]
    _current_aud = st.session_state.get("audience_type", "general")
    _aud_idx = _aud_keys.index(_current_aud) if _current_aud in _aud_keys else 0
    audience_label = st.selectbox(
        "Who is your audience?",
        options=_aud_labels,
        index=_aud_idx,
        label_visibility="collapsed",
        help="Priya will ask questions from this audience's perspective and evaluate your answers accordingly.",
        key="setup_audience",
    )
    selected_aud_key = _aud_keys[_aud_labels.index(audience_label)]
    aud_info = AUDIENCE_TYPES[selected_aud_key]
    st.caption(f"**{audience_label}:** {aud_info['description']}")

    # ── Language ───────────────────────────────────────────────────────────────
    st.markdown('<span class="section-label">4 · Practice Language</span>', unsafe_allow_html=True)
    _LANG_OPTIONS = {
        "English": "en",
        "Arabic (عربي)": "ar",
        "French (Français)": "fr",
        "Spanish (Español)": "es",
        "German (Deutsch)": "de",
    }
    lang_label = st.selectbox(
        "Language",
        options=list(_LANG_OPTIONS.keys()),
        index=list(_LANG_OPTIONS.values()).index(st.session_state.get("language", "en")),
        label_visibility="collapsed",
        help="Video practice is only available in English and Arabic. All other languages use Text mode.",
        key="setup_language",
    )

    # ── Session Duration ────────────────────────────────────────────────────────
    st.markdown('<span class="section-label">5 · Session Duration</span>', unsafe_allow_html=True)
    _DURATION_OPTIONS = {
        "Quick — 15 min (5 questions)": 5,
        "Standard — 30 min (8 questions)": 8,
        "Deep — 45 min (12 questions)": 12,
        "Full — 60 min (15 questions)": 15,
    }
    _default_duration_idx = list(_DURATION_OPTIONS.values()).index(
        st.session_state.get("n_questions", 5)
    ) if st.session_state.get("n_questions", 5) in list(_DURATION_OPTIONS.values()) else 0
    duration_label = st.selectbox(
        "Session duration",
        options=list(_DURATION_OPTIONS.keys()),
        index=_default_duration_idx,
        label_visibility="collapsed",
        help="Priya will generate this many questions from your materials.",
        key="setup_duration",
    )

    # ── Name (optional) ────────────────────────────────────────────────────────
    st.markdown('<span class="section-label">6 · Your Name (optional)</span>', unsafe_allow_html=True)
    name_input = st.text_input(
        "Your name",
        value=st.session_state.get("name", ""),
        placeholder="How should Priya address you?",
        label_visibility="collapsed",
        key="setup_name",
    )

    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)

    col_start, col_back = st.columns([3, 1])
    with col_back:
        if st.button("← Back", use_container_width=True):
            st.session_state.step = "onboarding"
            st.rerun()
    with col_start:
        start_disabled = not bool(uploaded_files)
        if st.button("Start Practice →", type="primary", disabled=start_disabled, use_container_width=True):
            # Store audience, language, and duration
            st.session_state.audience_type = selected_aud_key
            st.session_state.language = _LANG_OPTIONS[lang_label]
            st.session_state.n_questions = _DURATION_OPTIONS[duration_label]
            name = clean_one_line(name_input, 40) if name_input.strip() else "Presenter"
            st.session_state.name = name

            try:
                with st.spinner("Reading your documents..."):
                    if len(uploaded_files) == 1:
                        from document_processor import extract_document
                        doc_text = extract_document(uploaded_files[0], max_chars=6000)
                    else:
                        doc_text = extract_multiple_documents(uploaded_files, max_chars_each=4000)
                st.session_state.resume_text = doc_text

                # Determine presentation topic
                raw_topic = clean_one_line(topic_input, 80) if topic_input.strip() else ""
                if not raw_topic:
                    raw_topic = "the uploaded presentation"
                st.session_state.role = raw_topic
                st.session_state.topic_draft = topic_input.strip()

                # Extract PPTX slides
                pptx_slides: list = []
                for uf in uploaded_files:
                    name_lower = uf.name.lower()
                    if name_lower.endswith(".pptx") or name_lower.endswith(".ppt"):
                        try:
                            pptx_slides.extend(extract_slides(uf))
                        except RuntimeError as ppt_err:
                            st.warning(str(ppt_err))
                        except Exception:
                            pass
                st.session_state.pptx_slides = pptx_slides

            except Exception as err:
                st.error(str(err))
                return

            try:
                with st.spinner("Preparing your practice questions..."):
                    questions = make_questions(
                        st.session_state.role,
                        doc_text,
                        session_id=st.session_state.session_id,
                        n_questions=st.session_state.get("n_questions", 5),
                        language=st.session_state.language,
                        audience_type=st.session_state.audience_type,
                        goals=st.session_state.get("goals", ["practise"]),
                        comm_level=st.session_state.get("comm_level", "familiar"),
                    )
            except Exception as err:
                st.error(str(err))
                return

            st.session_state.questions = questions
            # Anyone who selected "Learn & understand" gets the teaching phase first,
            # regardless of expertise level.
            goals = st.session_state.get("goals", ["practise"])
            if "learn" in goals:
                st.session_state.step = "teach"
            else:
                st.session_state.step = "practice_choose"
            st.rerun()

    if not uploaded_files:
        st.caption("Please upload at least one document to continue.")


def show_practice_choose_screen():
    _check_free_minutes()
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 40px 36px 60px !important;
            max-width: 760px !important;
            margin: 0 auto !important;
            background: var(--white);
            border-radius: 20px;
            box-shadow: 0 4px 32px rgba(27,42,25,.06);
        }
        </style>""",
        unsafe_allow_html=True,
    )
    name = st.session_state.get("name", "Presenter")
    topic = st.session_state.get("role", "your presentation")
    n_q = len(st.session_state.get("questions", []))
    aud_key = st.session_state.get("audience_type", "general")
    aud_label = AUDIENCE_TYPES.get(aud_key, AUDIENCE_TYPES["general"])["label"]

    st.markdown(
        f'<h1 style="font-size:28px;font-weight:800;letter-spacing:-.5px;color:var(--ink);margin:0 0 6px">'
        f"Ready to practise, {html.escape(name)}!</h1>"
        f'<p style="color:var(--muted);font-size:15px;line-height:1.6;margin:0 0 24px">'
        f"Priya has prepared <strong style='color:var(--ink)'>{n_q} questions</strong> about "
        f"<em>{html.escape(topic)}</em> from the perspective of a "
        f"<strong style='color:var(--ink)'>{html.escape(aud_label)}</strong>. "
        f"How would you like to practise?</p>",
        unsafe_allow_html=True,
    )

    minutes = st.session_state.get("minutes_left")
    blocked = isinstance(minutes, int) and minutes < 2
    lang = st.session_state.get("language", "en")
    lang_blocks_video = lang not in {"en", "ar"}

    left, right = st.columns(2)
    with left:
        video_clicked = st.button(
            "🎥  Video Practice",
            type="primary",
            disabled=blocked or lang_blocks_video,
            use_container_width=True,
        )
        st.caption("Real-time avatar coach · Microphone + camera · Up to 3 free avatar minutes")
        if blocked:
            st.warning("Free avatar minutes are used up for this month. Use Text mode instead.")
        if lang_blocks_video:
            st.warning("Video practice is available in English and Arabic only. Please use Text mode.")
    with right:
        text_clicked = st.button(
            "💬  Text Practice",
            use_container_width=True,
        )
        st.caption("Type your answers · Instant coaching · Works in all languages")

    st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)
    if st.button("← Change setup", use_container_width=False):
        st.session_state.step = "setup"
        st.rerun()

    if video_clicked:
        try:
            with st.spinner("Starting your video practice session..."):
                livekit_session = create_interviewer(
                    st.session_state.name,
                    st.session_state.role,
                    st.session_state.questions,
                    language=st.session_state.language,
                )
        except Exception as err:
            st.error(str(err))
            return
        st.session_state.livekit_session = livekit_session
        st.session_state.agent_id = livekit_session["room_name"]
        st.session_state.mode = "video"
        st.session_state.step = "video"
        st.rerun()

    if text_clicked:
        st.session_state.mode = "text"
        st.session_state.step = "text"
        st.rerun()


def _priya_html(body):
    return (
        '<div class="msg ai"><div class="av">P</div><div class="bubble">'
        '<span class="who">PRIYA · PRESENTATION COACH</span>' + body + "</div></div>"
    )


def _user_html(text):
    return (
        '<div class="msg me"><div class="av user">' + USER_ICON + "</div>"
        '<div class="bubble">' + html.escape(text) + "</div></div>"
    )


def _priya_say(text, animate=True):
    slot = st.empty()
    if animate:
        slot.markdown(
            _priya_html('<span class="typing"><i></i><i></i><i></i></span>'),
            unsafe_allow_html=True,
        )
        time.sleep(1.2)
    slot.markdown(_priya_html(html.escape(text)), unsafe_allow_html=True)


def show_onboarding_screen():
    """Priya greeting + goal/level selection before the setup screen."""
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 40px 36px 60px !important;
            max-width: 760px !important;
            margin: 0 auto !important;
            background: var(--white);
            border-radius: 20px;
            box-shadow: 0 4px 32px rgba(27,42,25,.06);
        }
        </style>""",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<h1 style="font-size:28px;font-weight:800;letter-spacing:-.5px;color:var(--ink);margin:0 0 6px">'
        "Tell Priya what you need</h1>"
        '<p style="color:var(--muted);font-size:15px;line-height:1.6;margin:0 0 20px">'
        "Priya will tailor the session to your goal and experience level.</p>",
        unsafe_allow_html=True,
    )

    greeting = (
        "Hello! I'm Priya, your presentation coach. "
        "I'll ask questions from your material, give you real-time feedback, "
        "and help you build confidence and clarity. "
        "Before we start — tell me a bit about what you need today."
    )
    st.markdown(_priya_html(html.escape(greeting)), unsafe_allow_html=True)
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    st.markdown('<span class="section-label">What is your goal today?</span>', unsafe_allow_html=True)
    st.markdown('<div style="height:4px"></div>', unsafe_allow_html=True)

    _GOALS = [
        ("learn",    "📚 Learn & understand",   "Grasp the material, fill gaps"),
        ("practise", "🎙️ Practise & rehearse",  "Build fluency through repetition"),
        ("improve",  "🔧 Improve a specific area", "Target a known weakness"),
        ("prepare",  "🎯 Prepare for an event", "Presentation, meeting, exam"),
        ("assess",   "📋 Get assessed",          "Formal evaluation and scoring"),
    ]
    cols = st.columns(2)
    selected_goals = []
    for i, (key, label, desc) in enumerate(_GOALS):
        with cols[i % 2]:
            default_checked = key in st.session_state.get("goals", ["practise"])
            checked = st.checkbox(f"**{label}**", value=default_checked, key=f"goal_{key}", help=desc)
            if checked:
                selected_goals.append(key)

    st.markdown('<span class="section-label">How well do you know this subject?</span>', unsafe_allow_html=True)
    _LEVELS = [
        "New to it — keep explanations simple",
        "Getting there — balanced feedback",
        "Know it well — push me harder",
    ]
    _level_map = {
        "New to it — keep explanations simple": "beginner",
        "Getting there — balanced feedback": "familiar",
        "Know it well — push me harder": "expert",
    }
    _current_level = st.session_state.get("comm_level", "familiar")
    _reverse_map = {v: k for k, v in _level_map.items()}
    _default_level_label = _reverse_map.get(_current_level, _LEVELS[1])
    comm_level_label = st.radio(
        "Expertise level",
        _LEVELS,
        index=_LEVELS.index(_default_level_label),
        label_visibility="collapsed",
        key="onboard_level",
    )

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
    col_start, col_back = st.columns([3, 1])
    with col_back:
        if st.button("← Dashboard", use_container_width=True, key="onboard_back"):
            st.session_state.step = "dashboard"
            st.rerun()
    with col_start:
        if st.button("Continue to Setup →", type="primary", use_container_width=True, key="onboard_next"):
            st.session_state.goals = selected_goals if selected_goals else ["practise"]
            st.session_state.comm_level = _level_map[comm_level_label]
            st.session_state.step = "setup"
            st.rerun()


def show_teaching_screen():
    """Interactive teaching workspace: Priya explains the material before Q&A."""
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 32px 40px 60px !important;
            max-width: 1280px !important;
            margin: 0 auto !important;
        }
        </style>""",
        unsafe_allow_html=True,
    )
    topic = st.session_state.get("role", "your presentation")
    doc_text = st.session_state.get("resume_text", "")
    comm_level = st.session_state.get("comm_level", "beginner")
    language = st.session_state.get("language", "en")

    # Load or generate teaching content
    if "teach_content" not in st.session_state:
        with st.spinner("Priya is reading your material…"):
            try:
                result = teach_material(topic, doc_text, language=language, comm_level=comm_level)
                st.session_state.teach_content = result
            except Exception as err:
                st.error(f"Could not load teaching content: {err}")
                st.session_state.teach_content = {
                    "explanation": "I had trouble reading your material. Try re-uploading it.",
                    "key_points": [],
                    "check_question": "",
                }
        st.rerun()

    teach = st.session_state.teach_content
    if "teach_chat" not in st.session_state:
        st.session_state.teach_chat = []

    left_col, right_col = st.columns([1, 2.5], gap="large")

    # ── Left: key points outline ────────────────────────────────────────────
    with left_col:
        key_points = teach.get("key_points", [])
        kp_html = ""
        for i, kp in enumerate(key_points):
            kp_html += (
                f'<div class="key-point">'
                f'<div class="key-point-num">{i+1}</div>'
                f'<div class="key-point-text">{html.escape(kp)}</div>'
                f"</div>"
            )
        st.markdown(
            f"""
            <div class="teach-outline">
                <div class="teach-outline-title">Key points to know</div>
                {kp_html if kp_html else "<p style='color:var(--muted);font-size:13px'>No key points extracted.</p>"}
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        if st.button("Skip to practice →", use_container_width=True, key="btn_teach_skip"):
            st.session_state.step = "practice_choose"
            st.rerun()

    # ── Right: explanation + chat ────────────────────────────────────────────
    with right_col:
        st.markdown(
            '<div style="background:var(--white);border:1px solid var(--line);'
            'border-radius:16px;padding:28px;">',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div style="font-size:11px;font-weight:800;letter-spacing:.08em;'
            'color:var(--muted);text-transform:uppercase;margin-bottom:14px">'
            "Priya's explanation</div>",
            unsafe_allow_html=True,
        )
        st.markdown(_priya_html(html.escape(teach.get("explanation", ""))), unsafe_allow_html=True)

        check_q = teach.get("check_question", "")
        if check_q:
            st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
            st.markdown(
                _priya_html(f"<b>Quick check:</b> {html.escape(check_q)}"),
                unsafe_allow_html=True,
            )

        if st.session_state.teach_chat:
            st.markdown(
                '<div style="margin-top:20px;font-size:11px;font-weight:800;letter-spacing:.08em;'
                'color:var(--muted);text-transform:uppercase;margin-bottom:10px">'
                "Follow-up questions</div>",
                unsafe_allow_html=True,
            )
            for entry in st.session_state.teach_chat:
                st.markdown(_user_html(entry["question"]), unsafe_allow_html=True)
                st.markdown(_priya_html(html.escape(entry["answer"])), unsafe_allow_html=True)

        st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)
        follow_q = st.text_input(
            "Ask Priya a question about this material",
            placeholder="e.g. Can you explain the second key point in more detail?",
            label_visibility="collapsed",
            key="teach_followup_input",
        )
        col_ask, col_proceed = st.columns([2, 1])
        with col_ask:
            if st.button("Ask Priya", use_container_width=True, key="btn_ask_teach"):
                if follow_q.strip():
                    with st.spinner("Priya is thinking…"):
                        try:
                            ans = answer_teach_question(topic, doc_text, follow_q.strip(), language=language)
                        except Exception:
                            ans = "I had trouble answering that. Please try rephrasing."
                    st.session_state.teach_chat.append({"question": follow_q.strip(), "answer": ans})
                    st.rerun()
        with col_proceed:
            if st.button("I'm ready →", type="primary", use_container_width=True, key="btn_teach_proceed"):
                st.session_state.step = "practice_choose"
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


def show_video_screen():
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 32px 40px 60px !important;
            max-width: 1280px !important;
            margin: 0 auto !important;
        }
        </style>""",
        unsafe_allow_html=True,
    )
    name = st.session_state.get("name", "Presenter")
    topic = st.session_state.get("role", "your presentation")
    n_q = len(st.session_state.get("questions", []))
    aud_key = st.session_state.get("audience_type", "general")
    aud_label = AUDIENCE_TYPES.get(aud_key, AUDIENCE_TYPES["general"])["label"]
    livekit_session = st.session_state.livekit_session
    lk_url = livekit_session["client_url"]

    info_col, video_col = st.columns([1, 3], gap="large")

    with info_col:
        st.markdown(
            f"""
            <div style="background:var(--charcoal);border-radius:16px;padding:28px;color:white;">
                <div style="font-size:10px;font-weight:800;letter-spacing:.08em;
                    opacity:.5;text-transform:uppercase;margin-bottom:5px">PRESENTER</div>
                <div style="font-size:15px;font-weight:700;margin-bottom:18px">{html.escape(name)}</div>
                <div style="font-size:10px;font-weight:800;letter-spacing:.08em;
                    opacity:.5;text-transform:uppercase;margin-bottom:5px">TOPIC</div>
                <div style="font-size:14px;font-weight:600;margin-bottom:18px;line-height:1.4">{html.escape(topic)}</div>
                <div style="font-size:10px;font-weight:800;letter-spacing:.08em;
                    opacity:.5;text-transform:uppercase;margin-bottom:5px">QUESTIONS</div>
                <div style="font-size:15px;font-weight:700;margin-bottom:18px">{n_q}</div>
                <div style="font-size:10px;font-weight:800;letter-spacing:.08em;
                    opacity:.5;text-transform:uppercase;margin-bottom:5px">AUDIENCE</div>
                <div style="font-size:14px;font-weight:600;margin-bottom:24px">{html.escape(aud_label)}</div>
                <div style="padding:14px;background:rgba(255,255,255,.07);border-radius:10px;
                    font-size:12.5px;line-height:1.6;color:rgba(255,255,255,.75)">
                    <strong style="color:white;display:block;margin-bottom:6px">How to use</strong>
                    Allow microphone access when prompted. Priya will ask questions one at a time.
                    Speak clearly, then wait for the next question.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
        if st.button("I finished — show my results", type="primary", use_container_width=True):
            st.session_state.step = "scoring"
            st.rerun()
        st.link_button("Open in new tab", lk_url, use_container_width=True)

    with video_col:
        st.markdown(
            f"""
            <div style="border-radius:16px;overflow:hidden;background:#0d1117;
                box-shadow:0 8px 40px rgba(0,0,0,.3);">
                <iframe
                    src="{html.escape(lk_url)}"
                    allow="microphone; camera; autoplay; display-capture"
                    style="width:100%;height:640px;border:none;display:block;"
                    title="Video Practice with Priya"
                ></iframe>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _go_to_scoring():
    """Pad remaining questions with empty answers and transition to scoring."""
    total = len(st.session_state.questions)
    while len(st.session_state.text_answers) < total:
        st.session_state.text_answers.append("")
        st.session_state.text_feedbacks.append(None)
    st.session_state.answers = st.session_state.text_answers
    st.session_state.step = "scoring"


def show_text_screen():
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 36px 40px 60px !important;
            max-width: 920px !important;
            margin: 0 auto !important;
            background: var(--white);
            border-radius: 20px;
            box-shadow: 0 4px 32px rgba(27,42,25,.06);
        }
        </style>""",
        unsafe_allow_html=True,
    )
    questions = st.session_state.questions
    total = len(questions)

    if "text_q_index" not in st.session_state:
        st.session_state.text_q_index = 0
        st.session_state.text_answers = []
        st.session_state.text_feedbacks = []
        st.session_state.text_pending_feedback = None
        st.session_state.text_awaiting_next = False

    idx = st.session_state.text_q_index

    if idx >= total:
        st.session_state.answers = st.session_state.text_answers
        st.session_state.step = "scoring"
        st.rerun()
        return

    question = questions[idx]
    aud_label = AUDIENCE_TYPES.get(st.session_state.get("audience_type", "general"), AUDIENCE_TYPES["general"])["label"]

    # Progress bar + label
    progress = idx / total
    st.markdown(
        f'<div style="font-size:11px;font-weight:800;letter-spacing:.06em;color:var(--muted);'
        f'margin:4px 0 8px;text-transform:uppercase">'
        f'Question {idx + 1} of {total} &nbsp;·&nbsp; {html.escape(aud_label)}</div>',
        unsafe_allow_html=True,
    )
    st.progress(progress)

    # Question from Priya
    st.markdown(_priya_html(f"<b>Q{idx + 1}:</b> {html.escape(question)}"), unsafe_allow_html=True)

    awaiting = st.session_state.get("text_awaiting_next", False)
    pending = st.session_state.text_pending_feedback

    if awaiting and pending is not None:
        # ── Feedback view ──────────────────────────────────────────────────────
        score = pending.get("score", 0) if pending else 0
        color = "#2a7a2a" if score >= 7 else "#c27a1a" if score >= 4 else "#c43030"
        bg    = "#eef5e8" if score >= 7 else "#f5f0e0" if score >= 4 else "#f5e8e8"
        st.markdown(
            f"<div style='border:1px solid {color};border-radius:12px;padding:13px 16px;"
            f"margin:10px 0;background:{bg}'>"
            f"<b style='color:{color}'>Score: {score}/10</b>"
            f" — {html.escape((pending or {}).get('summary', ''))}</div>",
            unsafe_allow_html=True,
        )
        if pending and pending.get("weaknesses"):
            with st.expander("What was missing"):
                for w in pending["weaknesses"]:
                    st.write(f"- {w}")
        if pending and pending.get("improvement"):
            st.info(f"**How to improve:** {pending['improvement']}")

        # Next / Finish buttons
        next_label = "Next Question →" if idx + 1 < total else "See My Results →"
        col_next, col_finish = st.columns(2)
        with col_next:
            if st.button(next_label, type="primary", use_container_width=True, key="btn_next"):
                st.session_state.text_q_index += 1
                st.session_state.text_pending_feedback = None
                st.session_state.text_awaiting_next = False
                if st.session_state.text_q_index >= total:
                    _go_to_scoring()
                st.rerun()
        with col_finish:
            if st.button("⏹ Finish & Score", use_container_width=True, key="btn_finish_after"):
                _go_to_scoring()
                st.rerun()

    else:
        # ── Answer input view ─────────────────────────────────────────────────
        # Show retry message if applicable (score < 7 from previous attempt)
        if pending and pending.get("retry_prompt") and not awaiting:
            score = pending.get("score", 0)
            color = "#c27a1a" if score >= 4 else "#c43030"
            bg    = "#f5f0e0" if score >= 4 else "#f5e8e8"
            st.markdown(
                f"<div style='border:1px solid {color};border-radius:11px;padding:10px 14px;"
                f"margin-bottom:10px;background:{bg}'>"
                f"<b style='color:{color}'>Score: {score}/10</b> — "
                f"{html.escape(pending.get('summary', ''))}<br>"
                f"<em style='font-size:12px'>{html.escape(pending.get('retry_prompt', ''))}</em></div>",
                unsafe_allow_html=True,
            )

        answer = st.text_area(
            "Your answer",
            height=160,
            placeholder="Type your answer here…",
            label_visibility="collapsed",
            key=f"text_answer_{idx}",
        )

        col_submit, col_skip, col_finish = st.columns([3, 1.5, 1.5])
        with col_submit:
            submit = st.button("Submit answer", type="primary", use_container_width=True, key="btn_submit")
        with col_skip:
            skip = st.button("Skip", use_container_width=True, key="btn_skip")
        with col_finish:
            finish_early = st.button("Finish", use_container_width=True, key="btn_finish_early")

        if skip:
            st.session_state.text_answers.append("")
            st.session_state.text_feedbacks.append(None)
            st.session_state.text_pending_feedback = None
            st.session_state.text_awaiting_next = False
            st.session_state.text_q_index += 1
            st.rerun()
            return

        if finish_early:
            _go_to_scoring()
            st.rerun()
            return

        if submit:
            if not answer.strip():
                st.error("Please type an answer before submitting.")
                return
            with st.spinner("Evaluating your answer…"):
                try:
                    feedback = evaluate_answer(
                        st.session_state.role,
                        question,
                        answer.strip(),
                        document_context=st.session_state.get("resume_text", ""),
                        language=st.session_state.get("language", "en"),
                    )
                except Exception:
                    feedback = {"score": 0, "summary": "Could not evaluate — please try again.", "weaknesses": [], "improvement": "", "retry_prompt": None}

            st.session_state.text_answers.append(answer.strip())
            st.session_state.text_feedbacks.append(feedback)
            st.session_state.text_pending_feedback = feedback
            st.session_state.text_awaiting_next = True
            st.rerun()


def _build_text_conversation():
    lines = []
    for i, (q, a) in enumerate(zip(st.session_state.questions, st.session_state.answers)):
        lines.append(f"Question {i + 1}: {q}")
        lines.append(f"Answer {i + 1}: {a}")
    return "\n".join(lines)


def show_scoring_screen():
    if st.session_state.mode == "video":
        try:
            with st.spinner("Collecting your practice session…"):
                conversation = get_conversation_text(st.session_state.agent_id)
            st.session_state.conversation_text = conversation
        except Exception as err:
            st.error(str(err))
            left, right = st.columns(2)
            with left:
                if st.button("Try again"):
                    st.rerun()
            with right:
                if st.button("Switch to text mode"):
                    st.session_state.mode = "text"
                    st.session_state.answers = ["", "", ""]
                    st.session_state.step = "text"
                    st.rerun()
            return
    else:
        conversation = _build_text_conversation()

    try:
        with st.spinner("Scoring your presentation responses…"):
            result = score_interview(
                st.session_state.role,
                st.session_state.resume_text,
                st.session_state.questions,
                conversation,
                language=st.session_state.get("language", "en"),
            )
    except Exception as err:
        st.error(str(err))
        if st.button("Try again", key="try_scoring"):
            st.rerun()
        return
    st.session_state.result = result

    # Speech analysis
    try:
        utterances = None
        if st.session_state.mode == "video":
            room_name = st.session_state.get("agent_id", "")
            if room_name:
                utterances = get_speech_data(room_name, consume=True)
        language = st.session_state.get("language", "en")
        transcript_text = conversation if isinstance(conversation, str) else ""
        st.session_state.speech_analysis = compile_speech_report(
            transcript_text, utterances=utterances, language=language
        )
    except Exception:
        st.session_state.speech_analysis = {}

    # Body language
    try:
        st.session_state.body_analysis = {}
        if st.session_state.mode == "video":
            room_name = st.session_state.get("agent_id", "")
            if room_name:
                from interview_store import get_body_data
                st.session_state.body_analysis = get_body_data(room_name, consume=True) or {}
    except Exception:
        st.session_state.body_analysis = {}

    # Slide analysis
    try:
        pptx_slides = st.session_state.get("pptx_slides", [])
        if pptx_slides:
            with st.spinner("Analysing your presentation slides…"):
                slide_report = analyse_slides(
                    pptx_slides,
                    role=st.session_state.role,
                    language=st.session_state.get("language", "en"),
                )
            save_slide_analysis(st.session_state.session_id, slide_report)
            st.session_state.slide_analysis = slide_report
        else:
            st.session_state.slide_analysis = {}
    except Exception:
        st.session_state.slide_analysis = {}

    # Audience simulation evaluation (text mode)
    try:
        audience_evals = []
        if st.session_state.mode == "text":
            answers_list = st.session_state.get("answers", [])
            questions_list = st.session_state.get("questions", [])
            audience_type = st.session_state.get("audience_type", "general")
            with st.spinner("Running audience simulation evaluation…"):
                for q, a in zip(questions_list, answers_list):
                    if a.strip():
                        ev = evaluate_audience_answer(
                            st.session_state.role, q, a,
                            audience_type=audience_type,
                            document_context=st.session_state.get("resume_text", "")[:1000],
                            session_id=st.session_state.session_id,
                            language=st.session_state.get("language", "en"),
                        )
                        audience_evals.append(ev)
                    else:
                        audience_evals.append(None)
        st.session_state.audience_evaluations = audience_evals
        if audience_evals:
            save_audience_data(
                st.session_state.session_id,
                st.session_state.get("audience_type", "general"),
                audience_evals,
            )
    except Exception:
        st.session_state.audience_evaluations = []

    st.session_state.step = "scorecard"
    st.rerun()


def show_scorecard_screen():
    st.markdown(
        """<style>
        [data-testid="stMainBlockContainer"] {
            padding: 36px 40px 60px !important;
            max-width: 1100px !important;
            margin: 0 auto !important;
        }
        </style>""",
        unsafe_allow_html=True,
    )
    name = st.session_state.get("name", "Presenter")
    topic = st.session_state.get("role", "presentation")
    result = st.session_state.result

    st.markdown(
        f'<h1 style="font-size:30px;font-weight:800;letter-spacing:-.5px;color:var(--ink);margin:0 0 6px">'
        f'Presentation Scorecard</h1>'
        f'<p style="color:var(--muted);font-size:15px;margin:0 0 24px">'
        f'{html.escape(name)} · {html.escape(topic)}</p>',
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)
    with left:
        st.metric("Presentation score", f"{result['interview_score']} / 100")
    with right:
        st.metric("Content coverage", f"{result['resume_fit_percent']}%")

    text_feedbacks = st.session_state.get("text_feedbacks", [])

    st.subheader("Response quality — question by question")
    for index, answer in enumerate(result["answers"]):
        score_label = answer["score"]
        title = f"Q{index + 1}: {answer['question']}  ·  {score_label}/10"
        with st.expander(title):
            st.write("**What you said:**")
            st.write(answer["summary"])
            st.write("**What was missing:**")
            if answer["missing"]:
                for m in answer["missing"]:
                    st.write(f"- {m}")
            else:
                st.write("Nothing important was missing.")

            if index < len(text_feedbacks) and text_feedbacks[index]:
                fb = text_feedbacks[index]
                coaching_score = fb.get("score", 0)
                color = "#16a34a" if coaching_score >= 7 else "#d97706" if coaching_score >= 4 else "#dc2626"
                st.markdown("---")
                st.markdown(
                    f"<b style='color:{color}'>Live coaching score: {coaching_score}/10</b>",
                    unsafe_allow_html=True,
                )
                if fb.get("weaknesses"):
                    st.write("**Weaknesses identified:**")
                    for w in fb["weaknesses"]:
                        st.write(f"- {w}")
                if fb.get("improvement"):
                    st.info(f"**How to improve:** {fb['improvement']}")

    # ── Speaking & Vocal Delivery ───────────────────────────────────────────────
    sa = st.session_state.get("speech_analysis", {})
    if sa:
        st.subheader("Speaking & Vocal Delivery")
        transcript_part = sa.get("transcript", {})
        timing_part = sa.get("timing", {})
        col1, col2, col3 = st.columns(3)
        with col1:
            fluency = transcript_part.get("fluency_score")
            if fluency is not None:
                st.metric("Fluency score", f"{fluency} / 10")
        with col2:
            wpm = timing_part.get("overall_wpm")
            if wpm is not None:
                pace = timing_part.get("pace_label", "")
                st.metric("Speaking pace", f"{wpm} wpm", delta=pace)
        with col3:
            filler_rate = transcript_part.get("filler_rate_percent")
            if filler_rate is not None:
                st.metric("Filler word rate", f"{filler_rate:.1f}%")
        fillers = transcript_part.get("filler_counts", {})
        total_fillers = transcript_part.get("total_fillers", 0)
        if total_fillers > 0:
            top_fillers = sorted(fillers.items(), key=lambda x: x[1], reverse=True)[:5]
            with st.expander(f"Filler words detected ({total_fillers} total)"):
                for word, count in top_fillers:
                    st.write(f"- **{word}**: {count}×")
        repeated = transcript_part.get("repeated_phrases", [])
        if repeated:
            with st.expander(f"Repeated phrases ({len(repeated)} found)"):
                for phrase in repeated[:8]:
                    st.write(f"- \"{phrase}\"")
        incomplete = transcript_part.get("incomplete_sentences", 0)
        if incomplete > 0:
            st.warning(f"**{incomplete}** incomplete sentence(s) detected — work on finishing your thoughts clearly.")
        pauses = timing_part.get("long_pause_count")
        if pauses is not None and pauses > 0:
            st.info(f"**{pauses}** long pause(s) detected during your responses.")
        audio_part = sa.get("audio", {})
        if audio_part.get("analysis_method") == "pcm_frames":
            vol_col, var_col = st.columns(2)
            with vol_col:
                vol_label = audio_part.get("volume_label", "")
                vol_consistency = audio_part.get("volume_consistency", "")
                if vol_label:
                    st.metric("Volume", vol_label, delta=vol_consistency)
            with var_col:
                variation = audio_part.get("vocal_variation", "")
                if variation:
                    st.metric("Vocal variation", variation)

    # ── Body Language ──────────────────────────────────────────────────────────
    ba = st.session_state.get("body_analysis", {})
    if ba:
        st.subheader("Body Language & Presentation Presence")
        if not ba.get("available", True):
            st.warning("Camera analysis was not available for this session.")
        elif ba.get("frames_analysed", 0) == 0:
            st.info("No video frames were analysed — the camera may not have been active.")
        else:
            frames_count = ba.get("frames_analysed", 0)
            overall = ba.get("overall_score")
            if overall is not None:
                st.metric("Overall body language score", f"{overall:.1f} / 10")
            st.caption(f"Based on {frames_count} sampled video frames.")
            _METRIC_LABELS = {
                "posture": "Posture",
                "eye_contact": "Eye Contact",
                "head_movement": "Head Movement",
                "gestures": "Hand Gestures",
                "framing": "Camera Framing",
                "body_movement": "Body Movement",
            }
            for key, display_label in _METRIC_LABELS.items():
                metric = ba.get(key, {})
                if not metric:
                    continue
                label = metric.get("label", "")
                score = metric.get("score")
                title = display_label
                if score is not None:
                    title += f"  ·  {score:.1f}/10"
                elif label:
                    title += f"  ·  {label}"
                with st.expander(title):
                    if label:
                        st.write(f"**Observed:** {label}")
                    suggestions = metric.get("suggestions", [])
                    if suggestions:
                        st.write("**Suggestions:**")
                        for s in suggestions:
                            st.write(f"- {s}")

    # ── Slide Analysis ─────────────────────────────────────────────────────────
    if not st.session_state.get("slide_analysis"):
        recovered = get_slide_analysis(st.session_state.get("session_id", ""))
        if recovered:
            st.session_state.slide_analysis = recovered
    slide_analysis = st.session_state.get("slide_analysis", {})
    if slide_analysis and slide_analysis.get("slide_count", 0) > 0:
        st.subheader("Presentation Slide Analysis")
        slide_count = slide_analysis.get("slide_count", 0)
        overall_slide_score = slide_analysis.get("overall_score")
        if overall_slide_score is not None:
            st.metric("Overall slide score", f"{overall_slide_score:.1f} / 10",
                      help=f"Based on {slide_count} slides")
        overall_cols = st.columns(2)
        with overall_cols[0]:
            opening = slide_analysis.get("opening_quality", "")
            if opening:
                st.write(f"**Opening:** {opening}")
            flow = slide_analysis.get("logical_flow", "")
            if flow:
                st.write(f"**Logical flow:** {flow}")
            conclusion = slide_analysis.get("conclusion_strength", "")
            if conclusion:
                st.write(f"**Conclusion:** {conclusion}")
        with overall_cols[1]:
            audience_s = slide_analysis.get("audience_suitability", "")
            if audience_s:
                st.write(f"**Audience suitability:** {audience_s}")
            reps = slide_analysis.get("repetitions_or_gaps", "")
            if reps:
                st.write(f"**Repetitions / gaps:** {reps}")
            objective = slide_analysis.get("objective_achievement", "")
            if objective:
                st.write(f"**Objective achievement:** {objective}")
        strengths = slide_analysis.get("top_strengths", [])
        improvements = slide_analysis.get("top_improvements", [])
        str_col, imp_col = st.columns(2)
        with str_col:
            if strengths:
                st.write("**Top strengths**")
                for s in strengths:
                    st.write(f"- {s}")
        with imp_col:
            if improvements:
                st.write("**Top improvements**")
                for i in improvements:
                    st.write(f"- {i}")
        slide_scores = slide_analysis.get("slide_scores", [])
        if slide_scores:
            st.write("**Slide-by-slide scores**")
            score_cols = st.columns(min(4, len(slide_scores)))
            for idx_s, ss in enumerate(slide_scores):
                col = score_cols[idx_s % len(score_cols)]
                with col:
                    score_val = ss.get("score")
                    if score_val is not None:
                        st.metric(f"Slide {ss.get('slide_number', idx_s+1)}", f"{score_val:.0f}/10")
        per_slide_issues = slide_analysis.get("per_slide_issues", [])
        if per_slide_issues:
            st.write("**Slide issues & improvements**")
            for issue in per_slide_issues:
                slide_num = issue.get("slide_number", "?")
                problem = issue.get("problem", "")
                title = f"Slide {slide_num} — {problem[:60]}{'…' if len(problem) > 60 else ''}"
                with st.expander(title):
                    st.write(f"**Problem:** {problem}")
                    why = issue.get("why_it_matters", "")
                    if why:
                        st.write(f"**Why it matters:** {why}")
                    improvement = issue.get("improvement", "")
                    if improvement:
                        st.write(f"**Improvement:** {improvement}")
                    example = issue.get("example", "")
                    if example:
                        st.write(f"**Example:** {example}")
        for w in slide_analysis.get("analysis_warnings", []):
            st.warning(w)
        image_note = slide_analysis.get("image_analysis_note", "")
        if image_note:
            st.info(f"ℹ️ {image_note}")

    # ── Audience Simulation ────────────────────────────────────────────────────
    audience_evals = st.session_state.get("audience_evaluations", [])
    audience_type_key = st.session_state.get("audience_type", "general")
    if not audience_evals:
        recovered_aud = get_audience_data(st.session_state.get("session_id", ""))
        if recovered_aud:
            audience_type_key = recovered_aud.get("audience_type", "general")
            audience_evals = recovered_aud.get("evaluations", [])
            st.session_state.audience_type = audience_type_key
            st.session_state.audience_evaluations = audience_evals
    aud_info = AUDIENCE_TYPES.get(audience_type_key, AUDIENCE_TYPES["general"])
    st.subheader(f"Audience Simulation — {aud_info['label']}")
    st.info(f"**Audience perspective:** {aud_info['description']}")
    if audience_evals:
        _support_color = {"none": "#dc2626", "weak": "#d97706", "adequate": "#2563eb", "strong": "#16a34a"}
        for i, ev in enumerate(audience_evals):
            if ev is None:
                continue
            q_label = (
                st.session_state.questions[i]
                if i < len(st.session_state.get("questions", []))
                else f"Question {i + 1}"
            )
            aud_score = ev.get("score", 0)
            aud_color = "#16a34a" if aud_score >= 7 else "#d97706" if aud_score >= 4 else "#dc2626"
            q_short = q_label[:70] + ("…" if len(q_label) > 70 else "")
            with st.expander(f"Q{i + 1}: {q_short}  ·  {aud_score}/10"):
                st.markdown(f"<b style='color:{aud_color}'>Audience score: {aud_score}/10</b>", unsafe_allow_html=True)
                well = ev.get("what_answered_well", "")
                if well:
                    st.write(f"**What you answered well:** {well}")
                missing_items = ev.get("what_was_missing", [])
                if missing_items:
                    st.write("**What was missing:**")
                    for m in missing_items:
                        st.write(f"- {m}")
                support = ev.get("source_support", "")
                if support:
                    sc = _support_color.get(support, "#64748b")
                    st.markdown(
                        f"**Source support:** <span style='color:{sc};font-weight:700'>{support}</span>",
                        unsafe_allow_html=True,
                    )
                improvement = ev.get("improvement", "")
                if improvement:
                    st.info(f"**Improvement:** {improvement}")
                stronger = ev.get("stronger_example", "")
                if stronger:
                    st.caption(f"Stronger example: {stronger}")
    else:
        if st.session_state.get("mode") == "video":
            st.write("Per-question audience evaluation is available in text mode. Try a text practice session with this audience type to see detailed feedback.")
        else:
            st.write("No audience evaluation available for this session.")

    # ── Areas to develop ───────────────────────────────────────────────────────
    st.subheader("Areas to develop")
    for skill in result["missing_skills"]:
        st.write(f"- {skill}")
    st.subheader("Recommended next step")
    st.info(result["project_idea"])

    if st.button("Start a new session", type="primary"):
        clear_session()
        st.rerun()


# ── Bootstrap ──────────────────────────────────────────────────────────────────
initialise_session()
apply_styles()
show_topbar()

step = st.session_state.step
if step == "dashboard":
    show_dashboard()
elif step == "onboarding":
    show_onboarding_screen()
elif step == "setup":
    show_setup_screen()
elif step == "teach":
    show_teaching_screen()
elif step == "practice_choose":
    show_practice_choose_screen()
elif step == "video":
    show_video_screen()
elif step == "text":
    show_text_screen()
elif step == "scoring":
    show_scoring_screen()
elif step == "scorecard":
    show_scorecard_screen()
