"""Landing page for AI Interviewer."""

import streamlit as st


LANDING_HTML = r"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>AI Interviewer — Learn, Practise, Master</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --ink:#0c0b09;
      --ink-mid:#1e1c18;
      --paper:#f9f7f4;
      --paper-dark:#efece6;
      --lime:#c0f135;
      --lime-dim:#a8d82a;
      --lime-bg:#f2ffcc;
      --white:#ffffff;
      --muted:#6b6560;
      --border:#dddad3;
      --border-strong:#b5b0a7;
      --dark:#0a0d14;
      --dark-mid:#111827;
      --dark-line:rgba(255,255,255,.10);
      --role-1:#1a1226;
      --role-2:#0d1f17;
      --role-3:#1a1108;
      --role-4:#0d1620;
    }
    *{box-sizing:border-box;margin:0;padding:0}
    html{scroll-behavior:smooth;font-size:16px}
    body{font-family:"Inter",system-ui,sans-serif;color:var(--ink);background:var(--paper);-webkit-font-smoothing:antialiased;line-height:1.6}
    a{color:inherit;text-decoration:none}
    button{font:inherit;cursor:pointer;border:none;background:none}
    .wrap{width:min(1160px,calc(100% - 48px));margin-inline:auto}

    /* ── NAV ── */
    .topbar{position:sticky;top:0;z-index:100;height:64px;background:rgba(249,247,244,.92);backdrop-filter:blur(16px);border-bottom:1px solid var(--border)}
    .topbar-inner{height:100%;display:flex;align-items:center;justify-content:space-between;gap:24px}
    .wordmark{font-family:"Syne",sans-serif;font-size:19px;font-weight:800;letter-spacing:-.5px;display:flex;align-items:center;gap:10px}
    .wordmark-icon{width:34px;height:34px;border-radius:8px;background:var(--ink);display:grid;place-items:center;flex:none}
    .wordmark-icon svg{width:18px;height:18px}
    .nav-links{display:flex;gap:28px;font-size:13.5px;font-weight:500;color:var(--muted)}
    .nav-links a:hover{color:var(--ink)}
    .nav-actions{display:flex;align-items:center;gap:8px}
    .btn{display:inline-flex;align-items:center;gap:7px;padding:0 18px;height:40px;border-radius:7px;font-size:13.5px;font-weight:600;transition:.18s ease;white-space:nowrap}
    .btn-ghost{color:var(--ink);border:1px solid var(--border)}
    .btn-ghost:hover{border-color:var(--border-strong);background:var(--paper-dark)}
    .btn-lime{background:var(--lime);color:var(--ink);border:1px solid var(--lime-dim)}
    .btn-lime:hover{background:var(--lime-dim);transform:translateY(-1px)}
    .btn-dark{background:var(--ink);color:var(--white)}
    .btn-dark:hover{background:var(--ink-mid);transform:translateY(-1px)}
    .btn-dark-lg{padding:0 28px;height:52px;font-size:15px}
    .btn-outline-light{border:1px solid rgba(255,255,255,.3);color:var(--white);padding:0 24px;height:52px;font-size:15px}
    .btn-outline-light:hover{background:rgba(255,255,255,.08)}
    .hamburger{display:none;width:40px;height:40px;border:1px solid var(--border);border-radius:7px;align-items:center;justify-content:center}

    /* ── HERO (dark) ── */
    .hero{background:var(--dark);color:var(--white);padding:100px 0 80px;position:relative;overflow:hidden}
    .hero::before{content:"";position:absolute;inset:0;background:radial-gradient(ellipse 60% 50% at 80% 50%,rgba(192,241,53,.07) 0%,transparent 70%)}
    .hero-layout{display:grid;grid-template-columns:1fr 480px;gap:64px;align-items:center}
    .hero-eyebrow{display:inline-flex;align-items:center;gap:8px;font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--lime);margin-bottom:28px}
    .hero-eyebrow span{width:18px;height:1px;background:var(--lime)}
    .hero h1{font-family:"Syne",sans-serif;font-size:clamp(44px,6vw,76px);line-height:1.02;letter-spacing:-2.5px;font-weight:800;margin-bottom:28px}
    .hero h1 em{font-style:normal;color:var(--lime)}
    .hero-sub{font-size:17px;line-height:1.75;color:rgba(255,255,255,.65);max-width:540px;margin-bottom:38px}
    .hero-cta{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
    .hero-note{margin-top:18px;font-size:12px;color:rgba(255,255,255,.35);letter-spacing:.02em}

    /* Abstract art panel */
    .art-panel{position:relative;height:380px}
    .grid-art{display:grid;grid-template-columns:repeat(8,1fr);grid-template-rows:repeat(8,1fr);gap:6px;width:100%;height:100%}
    .g-cell{border-radius:4px;background:rgba(255,255,255,.04);transition:background .4s}
    .g-cell.lit{background:var(--lime);opacity:.9}
    .g-cell.mid{background:rgba(192,241,53,.35)}
    .g-cell.dim{background:rgba(192,241,53,.12)}
    .orbit{position:absolute;border:1px solid rgba(192,241,53,.18);border-radius:50%;animation:spin 18s linear infinite}
    .orbit-1{width:280px;height:280px;top:50px;left:80px}
    .orbit-2{width:160px;height:160px;top:110px;left:160px;animation-duration:12s;animation-direction:reverse}
    .orbit-node{position:absolute;width:8px;height:8px;border-radius:50%;background:var(--lime);top:-4px;left:50%;transform:translateX(-50%)}
    @keyframes spin{to{transform:rotate(360deg)}}
    .art-label{position:absolute;bottom:0;left:0;right:0;display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
    .art-stat{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);border-radius:10px;padding:14px 18px}
    .art-stat-val{font-family:"Syne",sans-serif;font-size:28px;font-weight:800;color:var(--lime);line-height:1}
    .art-stat-label{font-size:11px;color:rgba(255,255,255,.45);margin-top:4px;letter-spacing:.04em}

    /* ── ROLE STRIP ── */
    .roles{padding:80px 0}
    .roles-eyebrow{text-align:center;font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:48px}
    .role-cards{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border:1px solid var(--border);border-radius:16px;overflow:hidden}
    .role-card{padding:36px 28px;border-right:1px solid var(--border);position:relative;transition:.2s ease}
    .role-card:last-child{border-right:none}
    .role-card:hover{z-index:2;box-shadow:0 0 0 2px var(--ink)}
    .role-num{font-size:11px;font-weight:700;letter-spacing:.1em;color:var(--muted);margin-bottom:20px}
    .role-icon{width:40px;height:40px;border-radius:9px;display:grid;place-items:center;margin-bottom:16px}
    .role-icon-1{background:#1a1226;color:#c084fc}
    .role-icon-2{background:#0d1f17;color:#4ade80}
    .role-icon-3{background:#1a1108;color:#fb923c}
    .role-icon-4{background:#0d1620;color:#38bdf8}
    .role-icon svg{width:20px;height:20px}
    .role-card h3{font-family:"Syne",sans-serif;font-size:17px;font-weight:800;letter-spacing:-.3px;margin-bottom:10px}
    .role-card p{font-size:13.5px;line-height:1.65;color:var(--muted)}

    /* ── STEPS ── */
    .steps-section{background:var(--ink);color:var(--white);padding:100px 0}
    .steps-head{text-align:center;margin-bottom:72px}
    .steps-head h2{font-family:"Syne",sans-serif;font-size:clamp(32px,4vw,52px);font-weight:800;letter-spacing:-2px;line-height:1.08;margin-bottom:14px}
    .steps-head p{font-size:16px;color:rgba(255,255,255,.5);max-width:520px;margin:0 auto}
    .steps-list{display:grid;gap:0;border:1px solid var(--dark-line);border-radius:16px;overflow:hidden}
    .step-row{display:grid;grid-template-columns:72px 1fr 320px;border-bottom:1px solid var(--dark-line);align-items:center}
    .step-row:last-child{border-bottom:none}
    .step-num-col{padding:32px 24px;border-right:1px solid var(--dark-line);text-align:center}
    .step-num-col span{font-family:"Syne",sans-serif;font-size:28px;font-weight:800;color:rgba(255,255,255,.18)}
    .step-body{padding:32px 36px;border-right:1px solid var(--dark-line)}
    .step-tag{font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--lime);margin-bottom:8px}
    .step-body h3{font-size:17px;font-weight:700;letter-spacing:-.2px;margin-bottom:8px}
    .step-body p{font-size:13.5px;color:rgba(255,255,255,.5);line-height:1.65;max-width:480px}
    .step-visual-col{padding:24px 28px;display:flex;align-items:center;justify-content:center}
    .step-pill{display:inline-flex;align-items:center;gap:8px;padding:10px 16px;border-radius:999px;font-size:12px;font-weight:600}
    .pill-lime{background:rgba(192,241,53,.12);color:var(--lime);border:1px solid rgba(192,241,53,.2)}
    .pill-purple{background:rgba(192,132,252,.12);color:#c084fc;border:1px solid rgba(192,132,252,.2)}
    .pill-orange{background:rgba(251,146,60,.12);color:#fb923c;border:1px solid rgba(251,146,60,.2)}
    .pill-blue{background:rgba(56,189,248,.12);color:#38bdf8;border:1px solid rgba(56,189,248,.2)}
    .pill-white{background:rgba(255,255,255,.07);color:rgba(255,255,255,.7);border:1px solid rgba(255,255,255,.12)}
    .pill-dot{width:7px;height:7px;border-radius:50%;background:currentColor;flex:none}

    /* ── DIMENSIONS ── */
    .dimensions{padding:100px 0;background:var(--white)}
    .dim-head{margin-bottom:60px}
    .dim-label{font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:16px}
    .dim-head h2{font-family:"Syne",sans-serif;font-size:clamp(30px,3.5vw,46px);font-weight:800;letter-spacing:-1.8px;line-height:1.1;max-width:600px}
    .dim-layout{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:var(--border);border:1px solid var(--border);border-radius:16px;overflow:hidden}
    .dim-cell{background:var(--white);padding:36px;display:grid;grid-template-columns:52px 1fr;gap:20px;align-items:flex-start;transition:.2s ease}
    .dim-cell:hover{background:var(--paper)}
    .dim-num{font-family:"Syne",sans-serif;font-size:36px;font-weight:800;color:var(--paper-dark);line-height:1;padding-top:4px}
    .dim-content small{font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
    .dim-content h3{font-size:16px;font-weight:700;letter-spacing:-.2px;margin:6px 0 8px}
    .dim-content p{font-size:13px;color:var(--muted);line-height:1.65}

    /* ── AUDIENCE ── */
    .audience{padding:100px 0;background:var(--paper)}
    .aud-head{text-align:center;margin-bottom:56px}
    .aud-label{font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:16px}
    .aud-head h2{font-family:"Syne",sans-serif;font-size:clamp(30px,3.5vw,46px);font-weight:800;letter-spacing:-1.8px;line-height:1.1}
    .aud-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
    .aud-card{background:var(--white);border:1px solid var(--border);border-radius:14px;padding:32px;transition:.2s ease}
    .aud-card:hover{border-color:var(--border-strong);transform:translateY(-3px);box-shadow:0 12px 32px rgba(12,11,9,.06)}
    .aud-role{font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-bottom:12px}
    .aud-card h3{font-size:16px;font-weight:700;letter-spacing:-.2px;margin-bottom:10px}
    .aud-card p{font-size:13.5px;color:var(--muted);line-height:1.65}
    .aud-tags{margin-top:16px;display:flex;flex-wrap:wrap;gap:6px}
    .aud-tag{padding:4px 10px;border-radius:999px;background:var(--paper);border:1px solid var(--border);font-size:11px;font-weight:600;color:var(--muted)}

    /* ── REPORT ── */
    .report-section{padding:100px 0;background:var(--ink);color:var(--white)}
    .report-layout{display:grid;grid-template-columns:1fr 1fr;gap:80px;align-items:center}
    .report-copy .label{font-size:11px;font-weight:600;letter-spacing:.12em;text-transform:uppercase;color:var(--lime);margin-bottom:20px}
    .report-copy h2{font-family:"Syne",sans-serif;font-size:clamp(28px,3.5vw,46px);font-weight:800;letter-spacing:-1.8px;line-height:1.1;margin-bottom:20px}
    .report-copy p{font-size:16px;color:rgba(255,255,255,.55);line-height:1.75;margin-bottom:32px}
    .report-list{list-style:none;display:grid;gap:14px;margin-bottom:36px}
    .report-list li{display:flex;align-items:flex-start;gap:12px;font-size:14px;color:rgba(255,255,255,.75)}
    .report-list li::before{content:"";width:16px;height:16px;border-radius:50%;border:1.5px solid var(--lime);flex:none;margin-top:3px;position:relative}
    .report-list li::before{content:"✓";display:grid;place-items:center;font-size:9px;color:var(--lime)}
    .report-card{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.10);border-radius:16px;padding:28px;backdrop-filter:blur(8px)}
    .report-card-label{font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:rgba(255,255,255,.35);margin-bottom:16px}
    .score-row{display:flex;align-items:center;justify-content:space-between;padding:14px 0;border-bottom:1px solid rgba(255,255,255,.07)}
    .score-row:last-child{border-bottom:none}
    .score-name{font-size:13px;font-weight:600;color:rgba(255,255,255,.8)}
    .score-bar-wrap{flex:1;margin:0 16px;height:4px;background:rgba(255,255,255,.08);border-radius:2px;overflow:hidden}
    .score-bar{height:100%;border-radius:2px;background:var(--lime)}
    .score-val{font-size:13px;font-weight:700;color:var(--lime);min-width:36px;text-align:right}
    .report-total{margin-top:20px;padding:16px 20px;background:rgba(192,241,53,.08);border:1px solid rgba(192,241,53,.18);border-radius:10px;display:flex;align-items:center;justify-content:space-between}
    .report-total-label{font-size:12px;font-weight:600;color:rgba(255,255,255,.5);letter-spacing:.04em}
    .report-total-score{font-family:"Syne",sans-serif;font-size:32px;font-weight:800;color:var(--lime);line-height:1}
    .report-disclaimer{margin-top:14px;font-size:11px;color:rgba(255,255,255,.25);text-align:center}

    /* ── LANGUAGES ── */
    .lang-section{padding:60px 0;background:var(--paper);border-top:1px solid var(--border)}
    .lang-inner{display:flex;align-items:center;gap:40px}
    .lang-label{font-size:11px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);white-space:nowrap;flex:none}
    .lang-list{display:flex;flex-wrap:wrap;gap:8px}
    .lang-chip{padding:6px 14px;border-radius:999px;border:1px solid var(--border);background:var(--white);font-size:12px;font-weight:600;color:var(--muted)}

    /* ── CTA ── */
    .cta-section{padding:120px 0;background:var(--paper)}
    .cta-box{background:var(--ink);border-radius:20px;padding:80px 64px;text-align:center;position:relative;overflow:hidden}
    .cta-box::after{content:"";position:absolute;width:400px;height:400px;border-radius:50%;background:rgba(192,241,53,.06);right:-100px;bottom:-200px;pointer-events:none}
    .cta-box::before{content:"";position:absolute;width:300px;height:300px;border-radius:50%;background:rgba(192,241,53,.04);left:-80px;top:-150px;pointer-events:none}
    .cta-box h2{font-family:"Syne",sans-serif;font-size:clamp(32px,4.5vw,58px);font-weight:800;letter-spacing:-2px;line-height:1.05;color:var(--white);max-width:760px;margin:0 auto 20px;position:relative;z-index:2}
    .cta-box p{font-size:17px;color:rgba(255,255,255,.5);max-width:560px;margin:0 auto 40px;line-height:1.75;position:relative;z-index:2}
    .cta-actions{display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap;position:relative;z-index:2}
    .cta-micro{margin-top:20px;font-size:12px;color:rgba(255,255,255,.25);position:relative;z-index:2}

    /* ── FOOTER ── */
    footer{background:var(--white);border-top:1px solid var(--border);padding:48px 0 32px}
    .footer-inner{display:flex;align-items:flex-start;justify-content:space-between;gap:40px}
    .footer-brand .wordmark{margin-bottom:10px}
    .footer-brand p{font-size:13px;color:var(--muted);max-width:260px;line-height:1.6}
    .footer-nav{display:flex;gap:24px;font-size:13px;font-weight:500;color:var(--muted)}
    .footer-nav a:hover,.footer-nav button:hover{color:var(--ink)}
    .footer-nav button{padding:0;color:var(--muted);font-size:13px;font-weight:500;background:none;border:none;cursor:pointer}
    .footer-bottom{margin-top:40px;padding-top:24px;border-top:1px solid var(--border);font-size:12px;color:var(--muted)}

    /* ── REVEAL ── */
    .reveal{opacity:0;transform:translateY(16px);transition:opacity .6s ease,transform .6s ease}
    .reveal.visible{opacity:1;transform:none}
    @media(prefers-reduced-motion:reduce){.reveal{opacity:1;transform:none;transition:none}.btn,.aud-card,.dim-cell{transition:none}html{scroll-behavior:auto}}

    /* ── RESPONSIVE ── */
    @media(max-width:1000px){
      .hero-layout{grid-template-columns:1fr;gap:48px}
      .art-panel{height:280px}
      .role-cards{grid-template-columns:repeat(2,1fr)}
      .role-card:nth-child(2){border-right:none}
      .role-card:nth-child(3){border-top:1px solid var(--border)}
      .role-card:nth-child(4){border-top:1px solid var(--border);border-right:none}
      .step-row{grid-template-columns:52px 1fr}
      .step-visual-col{display:none}
      .report-layout{grid-template-columns:1fr;gap:48px}
      .aud-cards{grid-template-columns:repeat(2,1fr)}
      .dim-layout{grid-template-columns:1fr}
    }
    @media(max-width:720px){
      .wrap{width:calc(100% - 32px)}
      .nav-links{display:none}
      .hamburger{display:flex}
      .nav-links.open{display:flex;position:fixed;top:64px;left:0;right:0;flex-direction:column;background:var(--paper);border-bottom:1px solid var(--border);padding:16px 20px;gap:0}
      .nav-links.open a{padding:14px 0;border-bottom:1px solid var(--border);font-size:15px}
      .nav-links.open a:last-child{border-bottom:none}
      .hero{padding:72px 0 60px}
      .role-cards{grid-template-columns:1fr}
      .role-card{border-right:none;border-bottom:1px solid var(--border)}
      .role-card:last-child{border-bottom:none}
      .role-card:nth-child(2n){border-right:none}
      .aud-cards{grid-template-columns:1fr}
      .cta-box{padding:52px 28px}
      .lang-inner{flex-direction:column;align-items:flex-start;gap:16px}
      .footer-inner{flex-direction:column;gap:28px}
      .footer-nav{flex-wrap:wrap;gap:12px}
      .steps-section .step-row{grid-template-columns:52px 1fr}
    }
  </style>
</head>
<body>

  <!-- NAV -->
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="wordmark" href="#top" aria-label="AI Interviewer home">
        <span class="wordmark-icon">
          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
            <rect x="3" y="4" width="18" height="13" rx="2" stroke="white" stroke-width="1.7"/>
            <path d="M8 20h8M12 17v3" stroke="white" stroke-width="1.7" stroke-linecap="round"/>
            <path d="M7 9l3 3 4-5" stroke="white" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </span>
        AI Interviewer
      </a>
      <nav class="nav-links" id="navLinks" aria-label="Main navigation">
        <a href="#how-it-works">How it works</a>
        <a href="#what-we-analyse">What we analyse</a>
        <a href="#who-its-for">Who it's for</a>
      </nav>
      <div class="nav-actions">
        <button class="btn btn-ghost login-btn">Sign in</button>
        <button class="btn btn-lime demo-btn">Begin &rarr;</button>
      </div>
      <button class="hamburger" id="hamburger" aria-label="Open menu" aria-expanded="false">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M4 7h16M4 12h16M4 17h16" stroke="#0c0b09" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
    </div>
  </header>

  <!-- HERO -->
  <section class="hero" id="top" aria-label="Headline">
    <div class="wrap hero-layout">
      <div class="reveal">
        <div class="hero-eyebrow"><span></span>AI education platform</div>
        <h1>Learn to present.<br><em>Not just practise.</em></h1>
        <p class="hero-sub">Most tools drill you with questions. This one first teaches you your own material — then challenges you, examines you, and delivers a full scored report on every dimension of your performance.</p>
        <div class="hero-cta">
          <button class="btn btn-lime btn-dark-lg signup-btn">Start for free &rarr;</button>
          <button class="btn btn-outline-light demo-btn">Try the demo</button>
        </div>
        <p class="hero-note">Upload your slides &middot; Choose your audience &middot; Learn &middot; Practise &middot; Improve</p>
      </div>
      <div class="art-panel reveal" aria-hidden="true">
        <div class="orbit orbit-1"><div class="orbit-node"></div></div>
        <div class="orbit orbit-2"><div class="orbit-node"></div></div>
        <div class="grid-art" id="gridArt"></div>
        <div class="art-label">
          <div class="art-stat"><div class="art-stat-val">6</div><div class="art-stat-label">ANALYSIS DIMENSIONS</div></div>
          <div class="art-stat"><div class="art-stat-val">15+</div><div class="art-stat-label">LANGUAGES SUPPORTED</div></div>
        </div>
      </div>
    </div>
  </section>

  <!-- ROLE STRIP -->
  <section class="roles">
    <div class="wrap">
      <p class="roles-eyebrow reveal">Four modes. One AI. All focused on your presentation.</p>
      <div class="role-cards reveal">
        <div class="role-card">
          <div class="role-num">01</div>
          <div class="role-icon role-icon-1">
            <svg viewBox="0 0 24 24" fill="none"><path d="M12 3v4M8.5 5.5l2.83 2.83M15.5 5.5l-2.83 2.83" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M5 10h14M5 10a7 7 0 1 0 14 0" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M9 15c0 2 1.3 4 3 5.5C13.7 19 15 17 15 15" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
          </div>
          <h3>Teacher</h3>
          <p>Priya reads your uploaded slides and teaches you the material — section by section — before asking a single question. You learn what you're presenting, not just how to say it.</p>
        </div>
        <div class="role-card">
          <div class="role-num">02</div>
          <div class="role-icon role-icon-2">
            <svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="8" r="4" stroke="currentColor" stroke-width="1.7"/><path d="M4 20c0-3.3 3.6-6 8-6s8 2.7 8 6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M17 3l1.5 1.5-5.5 5.5" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </div>
          <h3>Coach</h3>
          <p>During your session Priya guides your delivery in real time — correcting your pacing, flagging filler words, noting hesitations, and helping you build the confidence to hold a room.</p>
        </div>
        <div class="role-card">
          <div class="role-num">03</div>
          <div class="role-icon role-icon-3">
            <svg viewBox="0 0 24 24" fill="none"><path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2" stroke="currentColor" stroke-width="1.7"/><rect x="9" y="3" width="6" height="4" rx="1" stroke="currentColor" stroke-width="1.7"/><path d="M9 12h6M9 16h4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>
          </div>
          <h3>Examiner</h3>
          <p>Priya generates questions drawn directly from your content, tailored to your chosen audience — investor, examiner, teacher, client — and probes you on the parts you skip or gloss over.</p>
        </div>
        <div class="role-card">
          <div class="role-num">04</div>
          <div class="role-icon role-icon-4">
            <svg viewBox="0 0 24 24" fill="none"><path d="M4 13h4l2-6 4 10 2-4h4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </div>
          <h3>Supervisor</h3>
          <p>At the end of every session Priya produces a full scored report covering content mastery, delivery, body language, slide coherence, audience fit and speaking fluency — with one clear next step.</p>
        </div>
      </div>
    </div>
  </section>

  <!-- HOW IT WORKS -->
  <section class="steps-section" id="how-it-works" aria-label="How it works">
    <div class="wrap">
      <div class="steps-head reveal">
        <h2>From upload to confident presenter.</h2>
        <p>Five stages that take you from raw slides to a performance you're ready to repeat anywhere.</p>
      </div>
      <div class="steps-list reveal">
        <div class="step-row">
          <div class="step-num-col"><span>01</span></div>
          <div class="step-body">
            <div class="step-tag">Upload</div>
            <h3>Upload your presentation material</h3>
            <p>Share your slides as a PDF, PPTX or document. Set your audience type — general, examiner, investor, client, teacher, or interview panel — and your experience level. Priya personalises everything from here.</p>
          </div>
          <div class="step-visual-col"><div class="step-pill pill-lime"><span class="pill-dot"></span>PPTX &middot; PDF &middot; DOCX</div></div>
        </div>
        <div class="step-row">
          <div class="step-num-col"><span>02</span></div>
          <div class="step-body">
            <div class="step-tag">Learn</div>
            <h3>Priya teaches you your own material</h3>
            <p>Before any questions, Priya walks through your content — summarising key points, explaining underlying concepts, and surfacing gaps in clarity or logic. You learn the material the way your audience needs to hear it.</p>
          </div>
          <div class="step-visual-col"><div class="step-pill pill-purple"><span class="pill-dot"></span>Teaching mode active</div></div>
        </div>
        <div class="step-row">
          <div class="step-num-col"><span>03</span></div>
          <div class="step-body">
            <div class="step-tag">Practise</div>
            <h3>Explain your slides out loud</h3>
            <p>Answer slide-grounded questions via text chat or a live video session with Priya's AI avatar. Each question comes from your actual content — not a generic bank — and follow-ups probe the moments you underexplain.</p>
          </div>
          <div class="step-visual-col"><div class="step-pill pill-orange"><span class="pill-dot"></span>Video &middot; Text modes</div></div>
        </div>
        <div class="step-row">
          <div class="step-num-col"><span>04</span></div>
          <div class="step-body">
            <div class="step-tag">Examine</div>
            <h3>Be challenged on what you know</h3>
            <p>Priya's examiner mode tests your command of the material — asking you to defend claims, explain data, and reason through implications. It is the closest thing to a real high-stakes Q&amp;A without the stakes.</p>
          </div>
          <div class="step-visual-col"><div class="step-pill pill-blue"><span class="pill-dot"></span>Adaptive follow-ups</div></div>
        </div>
        <div class="step-row">
          <div class="step-num-col"><span>05</span></div>
          <div class="step-body">
            <div class="step-tag">Review</div>
            <h3>Receive your full performance report</h3>
            <p>Every session closes with a scored report: content mastery, delivery quality, body language (video mode), slide coverage, speaking pace and filler word count — plus one specific thing to work on next time.</p>
          </div>
          <div class="step-visual-col"><div class="step-pill pill-white"><span class="pill-dot"></span>Full scorecard</div></div>
        </div>
      </div>
    </div>
  </section>

  <!-- DIMENSIONS -->
  <section class="dimensions" id="what-we-analyse">
    <div class="wrap">
      <div class="dim-head reveal">
        <div class="dim-label">What we analyse</div>
        <h2>Six dimensions. One complete picture of your presentation.</h2>
      </div>
      <div class="dim-layout reveal">
        <div class="dim-cell">
          <div class="dim-num">01</div>
          <div class="dim-content">
            <small>Content</small>
            <h3>Content Mastery</h3>
            <p>Did you answer the question accurately? Did your answer reflect the material on your slides? Priya scores depth, accuracy and relevance for every response.</p>
          </div>
        </div>
        <div class="dim-cell">
          <div class="dim-num">02</div>
          <div class="dim-content">
            <small>Delivery</small>
            <h3>Speaking Delivery</h3>
            <p>Pace, fluency, filler words, hesitations and silence patterns are measured across your session. You see exactly where your delivery breaks down and where it shines.</p>
          </div>
        </div>
        <div class="dim-cell">
          <div class="dim-num">03</div>
          <div class="dim-content">
            <small>Body language</small>
            <h3>Body Language &amp; Presence</h3>
            <p>In video mode, Priya uses your camera to score posture, eye contact, hand gestures and frame positioning — the non-verbal signals that determine whether audiences trust you.</p>
          </div>
        </div>
        <div class="dim-cell">
          <div class="dim-num">04</div>
          <div class="dim-content">
            <small>Slides</small>
            <h3>Slide Coherence</h3>
            <p>Your PPTX is evaluated for density, clarity, visual logic and alignment with what you actually say. Slide-level scores show which parts of the deck work and which need revision.</p>
          </div>
        </div>
        <div class="dim-cell">
          <div class="dim-num">05</div>
          <div class="dim-content">
            <small>Audience fit</small>
            <h3>Audience Adaptation</h3>
            <p>Did you pitch your language and argument to your chosen audience? Priya checks whether your answers land for an investor, an examiner or a client — not just generically.</p>
          </div>
        </div>
        <div class="dim-cell">
          <div class="dim-num">06</div>
          <div class="dim-content">
            <small>Language</small>
            <h3>Multilingual Fluency</h3>
            <p>Practise in English, Arabic, French, Spanish, German, Italian, Portuguese, Chinese, Japanese, Korean and more. Priya coaches and evaluates you in your chosen language.</p>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- AUDIENCE -->
  <section class="audience" id="who-its-for">
    <div class="wrap">
      <div class="aud-head reveal">
        <div class="aud-label">Who it's for</div>
        <h2>Built for anyone who presents. Tuned for each context.</h2>
      </div>
      <div class="aud-cards reveal">
        <div class="aud-card">
          <div class="aud-role">Students &amp; researchers</div>
          <h3>Defend your work, not just describe it</h3>
          <p>Prepare for dissertation panels, viva exams, seminar presentations and conference talks. Priya acts as your examiner and helps you anticipate every tough question.</p>
          <div class="aud-tags"><span class="aud-tag">Viva prep</span><span class="aud-tag">Seminar</span><span class="aud-tag">Conference</span></div>
        </div>
        <div class="aud-card">
          <div class="aud-role">Professionals &amp; teams</div>
          <h3>Present with authority in any meeting</h3>
          <p>Sharpen client pitches, board presentations, internal proposals and investor decks. Choose your audience type and Priya challenges you the way they will.</p>
          <div class="aud-tags"><span class="aud-tag">Investor pitch</span><span class="aud-tag">Client deck</span><span class="aud-tag">Board update</span></div>
        </div>
        <div class="aud-card">
          <div class="aud-role">Educators &amp; trainers</div>
          <h3>Build lessons that land every time</h3>
          <p>Rehearse lectures, workshops and teaching sessions. Priya checks whether your explanations are genuinely clear — not just clear to you — and flags where students will lose the thread.</p>
          <div class="aud-tags"><span class="aud-tag">Lecture</span><span class="aud-tag">Workshop</span><span class="aud-tag">Training</span></div>
        </div>
      </div>
    </div>
  </section>

  <!-- REPORT PREVIEW -->
  <section class="report-section">
    <div class="wrap report-layout">
      <div class="report-copy reveal">
        <div class="label">After every session</div>
        <h2>A report that tells you exactly what to improve.</h2>
        <p>Not "good job" or "keep practising." A scored breakdown of every dimension of your performance, with one clear action to take before your next session.</p>
        <ul class="report-list">
          <li>Per-question feedback on content and delivery</li>
          <li>Body language scores from your camera</li>
          <li>Slide-by-slide coherence and coverage gaps</li>
          <li>Speaking pace, filler words and silence patterns</li>
          <li>One specific recommended next step</li>
        </ul>
        <button class="btn btn-lime btn-dark-lg signup-btn">Get your first report &rarr;</button>
      </div>
      <div class="report-card reveal" aria-label="Sample performance report">
        <div class="report-card-label">Sample scorecard &middot; demo data</div>
        <div class="score-row">
          <span class="score-name">Content mastery</span>
          <div class="score-bar-wrap"><div class="score-bar" style="width:88%"></div></div>
          <span class="score-val">88</span>
        </div>
        <div class="score-row">
          <span class="score-name">Delivery &amp; pacing</span>
          <div class="score-bar-wrap"><div class="score-bar" style="width:74%"></div></div>
          <span class="score-val">74</span>
        </div>
        <div class="score-row">
          <span class="score-name">Body language</span>
          <div class="score-bar-wrap"><div class="score-bar" style="width:81%"></div></div>
          <span class="score-val">81</span>
        </div>
        <div class="score-row">
          <span class="score-name">Slide coherence</span>
          <div class="score-bar-wrap"><div class="score-bar" style="width:79%"></div></div>
          <span class="score-val">79</span>
        </div>
        <div class="score-row">
          <span class="score-name">Audience fit</span>
          <div class="score-bar-wrap"><div class="score-bar" style="width:85%"></div></div>
          <span class="score-val">85</span>
        </div>
        <div class="report-total">
          <span class="report-total-label">OVERALL SCORE</span>
          <span class="report-total-score">82</span>
        </div>
        <p class="report-disclaimer">Scores generated by AI. For practice only.</p>
      </div>
    </div>
  </section>

  <!-- LANGUAGES -->
  <div class="lang-section">
    <div class="wrap lang-inner">
      <span class="lang-label">Supported languages</span>
      <div class="lang-list">
        <span class="lang-chip">English</span>
        <span class="lang-chip">Arabic</span>
        <span class="lang-chip">French</span>
        <span class="lang-chip">Spanish</span>
        <span class="lang-chip">German</span>
        <span class="lang-chip">Italian</span>
        <span class="lang-chip">Portuguese</span>
        <span class="lang-chip">Chinese</span>
        <span class="lang-chip">Japanese</span>
        <span class="lang-chip">Korean</span>
        <span class="lang-chip">Turkish</span>
        <span class="lang-chip">Russian</span>
        <span class="lang-chip">Dutch</span>
        <span class="lang-chip">Polish</span>
        <span class="lang-chip">Swedish</span>
      </div>
    </div>
  </div>

  <!-- CTA -->
  <section class="cta-section">
    <div class="wrap">
      <div class="cta-box reveal">
        <h2>Your next presentation is already inside your slides.</h2>
        <p>Upload them. Let Priya teach you the material, challenge your understanding, and show you exactly where to improve. It takes five minutes to start.</p>
        <div class="cta-actions">
          <button class="btn btn-lime btn-dark-lg signup-btn">Create your account &rarr;</button>
          <button class="btn btn-outline-light demo-btn">Try without signing up</button>
        </div>
        <p class="cta-micro">No credit card &middot; Works with PDF, PPTX and DOCX &middot; Free to start</p>
      </div>
    </div>
  </section>

  <!-- FOOTER -->
  <footer>
    <div class="wrap">
      <div class="footer-inner">
        <div class="footer-brand">
          <a class="wordmark" href="#top" aria-label="AI Interviewer home">
            <span class="wordmark-icon">
              <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
                <rect x="3" y="4" width="18" height="13" rx="2" stroke="white" stroke-width="1.7"/>
                <path d="M8 20h8M12 17v3" stroke="white" stroke-width="1.7" stroke-linecap="round"/>
                <path d="M7 9l3 3 4-5" stroke="white" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </span>
            AI Interviewer
          </a>
          <p>Teach, coach, examine and supervise — one AI for every stage of your presentation.</p>
        </div>
        <nav class="footer-nav" aria-label="Footer navigation">
          <a href="#how-it-works">How it works</a>
          <a href="#what-we-analyse">What we analyse</a>
          <a href="#who-its-for">Who it's for</a>
          <button class="login-btn">Sign in</button>
        </nav>
      </div>
      <div class="footer-bottom">&copy; 2026 AI Interviewer. All rights reserved.</div>
    </div>
  </footer>

  <script>
    /* Navigation */
    function navigateTo(view, demo) {
      const url = new URL(window.top.location.href);
      url.searchParams.set('view', view);
      if (demo) { url.searchParams.set('demo', '1'); } else { url.searchParams.delete('demo'); }
      window.open(url.toString(), '_blank', 'noopener,noreferrer');
    }
    document.querySelectorAll('.signup-btn').forEach(b => b.addEventListener('click', () => navigateTo('signup', false)));
    document.querySelectorAll('.login-btn').forEach(b => b.addEventListener('click', () => navigateTo('login', false)));
    document.querySelectorAll('.demo-btn').forEach(b => b.addEventListener('click', () => navigateTo('interview', true)));

    /* Hamburger */
    const hamburger = document.getElementById('hamburger');
    const navLinks = document.getElementById('navLinks');
    hamburger.addEventListener('click', () => {
      const open = navLinks.classList.toggle('open');
      hamburger.setAttribute('aria-expanded', String(open));
    });
    navLinks.querySelectorAll('a').forEach(a => a.addEventListener('click', () => navLinks.classList.remove('open')));

    /* Grid art */
    const grid = document.getElementById('gridArt');
    if (grid) {
      for (let i = 0; i < 64; i++) {
        const cell = document.createElement('div');
        cell.className = 'g-cell';
        grid.appendChild(cell);
      }
      function animateGrid() {
        const cells = grid.querySelectorAll('.g-cell');
        const litIndexes = new Set();
        while (litIndexes.size < 6) litIndexes.add(Math.floor(Math.random() * 64));
        const midIndexes = new Set();
        while (midIndexes.size < 10) { const i = Math.floor(Math.random() * 64); if (!litIndexes.has(i)) midIndexes.add(i); }
        cells.forEach((c, i) => {
          c.className = 'g-cell' + (litIndexes.has(i) ? ' lit' : midIndexes.has(i) ? ' mid' : Math.random() < .15 ? ' dim' : '');
        });
      }
      animateGrid();
      setInterval(animateGrid, 1800);
    }

    /* Scroll reveal */
    const observer = new IntersectionObserver(entries => {
      entries.forEach(e => { if (e.isIntersecting) { e.target.classList.add('visible'); observer.unobserve(e.target); } });
    }, { threshold: 0.08 });
    document.querySelectorAll('.reveal').forEach(el => observer.observe(el));
  </script>
</body>
</html>
"""


def render_landing():
    """Render the marketing landing page in an isolated HTML component."""
    st.markdown(
        """
        <style>
        [data-testid="stAppViewContainer"] > .main { padding: 0; }
        [data-testid="stMainBlockContainer"] { max-width: none; padding: 0; }
        [data-testid="stHeader"], [data-testid="stToolbar"], footer { display: none; }
        .block-container { padding: 0 !important; max-width: none !important; }
        iframe { width: 100% !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.iframe(LANDING_HTML, height=6200, tab_index=0, alt="AI Interviewer landing page")
