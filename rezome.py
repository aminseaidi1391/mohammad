from flask import Flask, request, jsonify
import os, csv
from datetime import datetime

app = Flask(__name__)

HTML = r"""
<!DOCTYPE html>
<html lang="fa" dir="rtl" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>محمد امین سعیدی | Portfolio</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700;900&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
:root {
  --accent-1: #6366f1;
  --accent-2: #a855f7;
  --accent-3: #ec4899;
  --accent-4: #22d3ee;
  --transition: cubic-bezier(0.4, 0, 0.2, 1);
}
[data-theme="dark"] {
  --bg: #07070d;
  --bg-2: #0d0d18;
  --bg-3: #12121f;
  --text: #e5e7eb;
  --text-muted: #94a3b8;
  --border: rgba(255, 255, 255, 0.08);
  --border-hover: rgba(168, 85, 247, 0.5);
  --card-bg: rgba(255, 255, 255, 0.03);
  --shadow: rgba(99, 102, 241, 0.15);
}
[data-theme="light"] {
  --bg: #fafbff;
  --bg-2: #ffffff;
  --bg-3: #f1f5f9;
  --text: #0f172a;
  --text-muted: #64748b;
  --border: rgba(0, 0, 0, 0.08);
  --border-hover: rgba(147, 51, 234, 0.5);
  --card-bg: rgba(0, 0, 0, 0.02);
  --shadow: rgba(99, 102, 241, 0.12);
}

* { margin: 0; padding: 0; box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  font-family: 'Vazirmatn', system-ui, sans-serif;
  background: var(--bg);
  color: var(--text);
  overflow-x: hidden;
  line-height: 1.9;
  transition: background 0.5s var(--transition), color 0.5s var(--transition);
}

/* ===== اسکرول بار ===== */
::-webkit-scrollbar { width: 10px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, var(--accent-1), var(--accent-3));
  border-radius: 10px;
}
::selection { background: var(--accent-2); color: #fff; }

/* ===== Noise ===== */
.noise {
  position: fixed; inset: 0; z-index: 9998; pointer-events: none;
  opacity: 0.03;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
}

/* ===== Canvas ذرات ===== */
.particles { position: fixed; inset: 0; z-index: -1; pointer-events: none; }

/* ===== Preloader ===== */
.preloader {
  position: fixed; inset: 0; z-index: 10000;
  background: var(--bg);
  display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 24px;
  transition: opacity 0.8s var(--transition), visibility 0.8s;
}
.preloader.done { opacity: 0; visibility: hidden; }
.preloader-name {
  font-size: clamp(1.4rem, 4vw, 2rem);
  font-weight: 900;
  background: linear-gradient(135deg, var(--accent-1), var(--accent-2), var(--accent-4));
  -webkit-background-clip: text; background-clip: text;
  color: transparent;
  animation: pulse 1.5s infinite;
}
@keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.5; } }
.preloader-bar {
  width: 200px; height: 3px;
  background: var(--border);
  border-radius: 3px; overflow: hidden;
}
.preloader-fill {
  height: 100%; width: 0;
  background: linear-gradient(90deg, var(--accent-1), var(--accent-3));
  transition: width 0.1s linear;
}
.preloader-percent {
  font-family: 'JetBrains Mono', monospace;
  font-size: 13px; color: var(--text-muted);
}

/* ===== کرسر سفارشی ===== */
.cursor-dot, .cursor-ring {
  position: fixed; top: 0; left: 0;
  pointer-events: none; z-index: 9999;
  border-radius: 50%;
  mix-blend-mode: difference;
  will-change: transform;
}
.cursor-dot { width: 6px; height: 6px; background: #fff; transform: translate(-50%, -50%); }
.cursor-ring {
  width: 34px; height: 34px;
  border: 1.5px solid rgba(255,255,255,0.6);
  transform: translate(-50%, -50%);
  transition: width 0.3s, height 0.3s, border-color 0.3s;
}
.cursor-ring.hover { width: 60px; height: 60px; border-color: #fff; }
@media (pointer: coarse), (hover: none) {
  .cursor-dot, .cursor-ring { display: none; }
}

/* ===== نوار پیشرفت ===== */
.scroll-progress {
  position: fixed; top: 0; left: 0; right: 0; height: 3px; z-index: 9997;
  background: linear-gradient(90deg, var(--accent-1), var(--accent-2), var(--accent-3));
  transform-origin: right;
  transform: scaleX(0);
}

/* ===== ناوبری ===== */
nav {
  position: fixed; top: 20px; left: 50%; transform: translateX(-50%);
  background: var(--card-bg);
  backdrop-filter: blur(20px); -webkit-backdrop-filter: blur(20px);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 8px 8px 8px 16px; z-index: 100;
  display: flex; gap: 4px; align-items: center; white-space: nowrap;
}
nav a.nav-link {
  color: var(--text-muted); text-decoration: none;
  font-size: 13.5px; font-weight: 500;
  padding: 8px 14px; border-radius: 999px;
  transition: 0.3s var(--transition);
}
nav a.nav-link:hover { color: var(--text); background: var(--border); }
nav a.nav-link.active { color: #fff; background: linear-gradient(135deg, var(--accent-1), var(--accent-3)); }
.theme-toggle {
  background: var(--card-bg); border: 1px solid var(--border);
  width: 38px; height: 38px; border-radius: 50%;
  cursor: pointer; font-size: 16px;
  display: flex; align-items: center; justify-content: center;
  transition: 0.3s; color: var(--text);
}
.theme-toggle:hover { border-color: var(--accent-2); transform: rotate(20deg); }

/* ===== نشانگرهای بخش ===== */
.section-dots {
  position: fixed; right: 24px; top: 50%; transform: translateY(-50%);
  z-index: 90; display: flex; flex-direction: column; gap: 14px;
}
.section-dots a {
  width: 10px; height: 10px; border-radius: 50%;
  background: var(--border);
  transition: 0.4s var(--transition);
  position: relative;
}
.section-dots a.active { background: var(--accent-2); box-shadow: 0 0 12px var(--accent-2); transform: scale(1.3); }
.section-dots a::after {
  content: attr(data-label);
  position: absolute; right: 22px; top: 50%;
  transform: translateY(-50%) translateX(6px);
  font-size: 11px; color: var(--text-muted);
  background: var(--bg-3); padding: 3px 8px; border-radius: 6px;
  border: 1px solid var(--border);
  white-space: nowrap; opacity: 0; pointer-events: none;
  transition: 0.3s;
}
.section-dots a:hover::after { opacity: 1; transform: translateY(-50%) translateX(0); }
@media (max-width: 900px) { .section-dots { display: none; } }

/* ===== Hero ===== */
.hero {
  min-height: 100vh;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  text-align: center; padding: 130px 20px 60px;
  position: relative; overflow: hidden;
}
.hero-glow {
  position: absolute; width: 700px; height: 700px; border-radius: 50%;
  background: radial-gradient(circle, rgba(99,102,241,0.25), transparent 60%);
  top: 20%; left: 50%; transform: translateX(-50%);
  filter: blur(60px); pointer-events: none; z-index: -1;
  animation: glowPulse 6s ease-in-out infinite;
}
@keyframes glowPulse {
  0%,100% { opacity: 0.6; transform: translateX(-50%) scale(1); }
  50% { opacity: 1; transform: translateX(-50%) scale(1.15); }
}

.avatar-wrap {
  position: relative; margin-bottom: 32px;
  animation: floatY 5s ease-in-out infinite;
}
@keyframes floatY { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-12px); } }
.avatar {
  width: 150px; height: 150px; border-radius: 50%;
  background: linear-gradient(135deg, var(--accent-1), var(--accent-3));
  display: flex; align-items: center; justify-content: center;
  font-size: 58px; font-weight: 900; color: #fff;
  position: relative; z-index: 1;
}
.avatar-wrap::before {
  content: ''; position: absolute; inset: -6px;
  border-radius: 50%;
  background: conic-gradient(from 0deg, var(--accent-1), var(--accent-2), var(--accent-3), var(--accent-4), var(--accent-1));
  animation: rotate 4s linear infinite;
  z-index: 0;
  filter: blur(2px);
}
@keyframes rotate { to { transform: rotate(360deg); } }
.avatar-wrap::after {
  content: ''; position: absolute; inset: -3px;
  border-radius: 50%; background: var(--bg); z-index: 0;
}

.hero h1 {
  font-size: clamp(2.5rem, 6.5vw, 5rem);
  font-weight: 900; line-height: 1.15;
  background: linear-gradient(135deg, var(--text) 0%, var(--accent-2) 50%, var(--accent-4) 100%);
  -webkit-background-clip: text; background-clip: text;
  color: transparent; margin-bottom: 16px;
  position: relative; z-index: 1;
}
.typing {
  font-size: clamp(1.05rem, 2.5vw, 1.5rem);
  color: var(--accent-4); min-height: 2em; font-weight: 500;
  font-family: 'JetBrains Mono', 'Vazirmatn', monospace;
}
.cursor-blink {
  display: inline-block; width: 2px; height: 1.1em;
  background: var(--accent-4); margin-right: 4px; vertical-align: middle;
  animation: blink 1s infinite;
}
@keyframes blink { 0%,50% { opacity: 1; } 51%,100% { opacity: 0; } }
.hero-desc { color: var(--text-muted); max-width: 640px; margin: 22px auto 36px; font-size: 1.05rem; }
.hero-btns { display: flex; gap: 14px; flex-wrap: wrap; justify-content: center; }

/* ===== دکمه‌ها ===== */
.btn {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 14px 32px; border-radius: 14px;
  text-decoration: none; font-weight: 600; font-size: 15px;
  transition: transform 0.4s var(--transition), box-shadow 0.4s, background 0.3s;
  border: none; cursor: pointer; font-family: inherit;
  position: relative; overflow: hidden;
}
.btn-primary {
  background: linear-gradient(135deg, var(--accent-1), var(--accent-3));
  color: #fff;
  box-shadow: 0 10px 30px rgba(99, 102, 241, 0.4);
}
.btn-primary:hover { box-shadow: 0 18px 48px rgba(236, 72, 153, 0.55); }
.btn-ghost { border: 1px solid var(--border); color: var(--text); }
.btn-ghost:hover { background: var(--card-bg); border-color: var(--accent-2); }

/* ===== بخش‌ها ===== */
section:not(.hero) {
  max-width: 1140px; margin: 0 auto;
  padding: 110px 24px;
  position: relative;
}
.section-tag {
  display: inline-flex; align-items: center; gap: 8px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 12px; color: var(--accent-4);
  padding: 5px 12px;
  border: 1px solid var(--border);
  border-radius: 999px;
  margin-bottom: 16px;
}
.section-tag::before {
  content: ''; width: 6px; height: 6px; border-radius: 50%;
  background: var(--accent-4);
  box-shadow: 0 0 10px var(--accent-4);
  animation: pulse 1.5s infinite;
}
.section-title {
  font-size: clamp(1.8rem, 4.2vw, 2.6rem);
  font-weight: 800; margin-bottom: 8px;
}
.section-title .scramble { color: var(--accent-2); }
.section-sub { color: var(--text-muted); margin-bottom: 56px; max-width: 560px; }

/* ===== Reveal ===== */
.reveal {
  opacity: 0; transform: translateY(40px);
  transition: opacity 0.9s var(--transition), transform 0.9s var(--transition);
}
.reveal.show { opacity: 1; transform: translateY(0); }
.reveal.d1 { transition-delay: 0.1s; }
.reveal.d2 { transition-delay: 0.2s; }
.reveal.d3 { transition-delay: 0.3s; }

/* ===== About + Stats ===== */
.about-grid {
  display: grid;
  grid-template-columns: 1.3fr 1fr;
  gap: 40px; align-items: start;
}
@media (max-width: 800px) { .about-grid { grid-template-columns: 1fr; } }
.about-card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 22px; padding: 36px;
  font-size: 1.02rem; color: var(--text);
  line-height: 2.1;
  position: relative; overflow: hidden;
}
.about-card b { color: var(--accent-2); }
.about-card::before {
  content: ''; position: absolute; top: 0; right: 0;
  width: 120px; height: 120px;
  background: radial-gradient(circle, var(--accent-1), transparent 70%);
  opacity: 0.15; filter: blur(20px);
}
.stats-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 16px;
}
.stat {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 16px; padding: 22px;
  text-align: center;
  transition: 0.4s var(--transition);
}
.stat:hover {
  border-color: var(--border-hover);
  transform: translateY(-4px);
  box-shadow: 0 20px 40px var(--shadow);
}
.stat-num {
  font-size: 2rem; font-weight: 800;
  background: linear-gradient(135deg, var(--accent-1), var(--accent-4));
  -webkit-background-clip: text; background-clip: text;
  color: transparent;
  font-family: 'JetBrains Mono', monospace;
}
.stat-label { font-size: 0.85rem; color: var(--text-muted); margin-top: 4px; }

/* ===== Skills (Circular) ===== */
.skills-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 28px;
  justify-items: center;
}
.skill-ring {
  width: 140px; height: 140px;
  position: relative;
  cursor: pointer;
  transition: transform 0.4s var(--transition);
}
.skill-ring:hover { transform: scale(1.08); }
.skill-ring svg {
  width: 100%; height: 100%;
  transform: rotate(-90deg);
}
.skill-bg {
  fill: none;
  stroke: var(--border);
  stroke-width: 6;
}
.skill-fg {
  fill: none;
  stroke: url(#skillGrad);
  stroke-width: 6;
  stroke-linecap: round;
  transition: stroke-dashoffset 0.1s;
  filter: drop-shadow(0 0 6px var(--accent-2));
}
.skill-label {
  position: absolute; inset: 0;
  display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  text-align: center;
}
.skill-name { font-weight: 600; font-size: 0.85rem; }
.skill-value {
  font-family: 'JetBrains Mono', monospace;
  font-size: 1.1rem; font-weight: 700;
  color: var(--accent-4);
  margin-top: 2px;
}

/* ===== Timeline ===== */
.timeline { position: relative; padding-right: 40px; }
.timeline::before {
  content: ''; position: absolute; right: 12px; top: 0; bottom: 0; width: 2px;
  background: linear-gradient(180deg, var(--accent-1), var(--accent-2), var(--accent-3));
  border-radius: 2px;
}
.timeline-item {
  position: relative; margin-bottom: 24px;
  background: var(--card-bg);
  border: 1px solid var(--border);
  padding: 26px; border-radius: 18px;
  transition: 0.4s var(--transition);
}
.timeline-item:hover {
  border-color: var(--border-hover);
  transform: translateX(-6px);
  box-shadow: 0 20px 40px var(--shadow);
}
.timeline-item::before {
  content: ''; position: absolute; right: -36px; top: 30px;
  width: 16px; height: 16px; border-radius: 50%;
  background: var(--accent-2);
  box-shadow: 0 0 20px var(--accent-2), 0 0 40px var(--accent-2);
  animation: pulse 2s infinite;
}
.timeline-item h3 { font-size: 1.1rem; margin-bottom: 4px; }
.timeline-item .meta {
  color: var(--accent-4); font-size: 0.85rem;
  margin-bottom: 12px;
  font-family: 'JetBrains Mono', monospace;
}
.timeline-item p { color: var(--text-muted); font-size: 0.95rem; }

/* ===== Filters ===== */
.filters {
  display: flex; gap: 10px; flex-wrap: wrap;
  margin-bottom: 36px;
}
.filters button {
  padding: 8px 18px; border-radius: 999px;
  background: var(--card-bg); border: 1px solid var(--border);
  color: var(--text-muted); font-family: inherit;
  font-size: 13.5px; font-weight: 500; cursor: pointer;
  transition: 0.3s var(--transition);
}
.filters button:hover { border-color: var(--accent-2); color: var(--text); }
.filters button.active {
  background: linear-gradient(135deg, var(--accent-1), var(--accent-3));
  color: #fff; border-color: transparent;
}

/* ===== Projects ===== */
.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
}
.project-card {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 22px; padding: 30px;
  position: relative; overflow: hidden;
  transition: transform 0.4s var(--transition), border-color 0.4s, box-shadow 0.4s;
  text-decoration: none; color: inherit;
  display: block;
  transform-style: preserve-3d;
  will-change: transform;
}
.project-card:hover {
  border-color: var(--border-hover);
  box-shadow: 0 30px 60px var(--shadow);
}
.project-card::after {
  content: '';
  position: absolute; inset: 0;
  background: radial-gradient(400px circle at var(--mx, 50%) var(--my, 50%), rgba(168, 85, 247, 0.15), transparent 60%);
  opacity: 0; transition: opacity 0.4s; pointer-events: none;
  border-radius: inherit;
}
.project-card:hover::after { opacity: 1; }
.project-card .proj-icon {
  width: 52px; height: 52px;
  display: flex; align-items: center; justify-content: center;
  font-size: 24px;
  background: linear-gradient(135deg, rgba(99,102,241,0.2), rgba(236,72,153,0.2));
  border-radius: 14px; margin-bottom: 18px;
}
.project-card h3 { font-size: 1.18rem; margin-bottom: 10px; position: relative; }
.project-card p { color: var(--text-muted); font-size: 0.94rem; margin-bottom: 18px; position: relative; }
.tags { display: flex; gap: 8px; flex-wrap: wrap; position: relative; }
.tag {
  font-size: 0.75rem; padding: 4px 12px;
  background: rgba(168, 85, 247, 0.12);
  border: 1px solid rgba(168, 85, 247, 0.3);
  border-radius: 999px; color: var(--accent-2);
  font-family: 'JetBrains Mono', monospace;
}

/* ===== Contact ===== */
.contact-wrap {
  display: grid; grid-template-columns: 1fr 1.2fr; gap: 40px;
  align-items: start;
}
@media (max-width: 800px) { .contact-wrap { grid-template-columns: 1fr; } }
.contact-info { display: flex; flex-direction: column; gap: 14px; }
.contact-link {
  display: flex; align-items: center; gap: 14px;
  padding: 18px 24px;
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 16px; color: var(--text);
  text-decoration: none; font-weight: 500;
  transition: 0.4s var(--transition);
}
.contact-link:hover {
  border-color: var(--accent-2);
  transform: translateX(-6px);
  box-shadow: 0 16px 36px var(--shadow);
}
.contact-link .icon {
  width: 40px; height: 40px;
  display: flex; align-items: center; justify-content: center;
  background: rgba(168, 85, 247, 0.15);
  border-radius: 10px; font-size: 18px;
}
.contact-form {
  background: var(--card-bg);
  border: 1px solid var(--border);
  border-radius: 22px; padding: 32px;
  display: flex; flex-direction: column; gap: 16px;
}
.contact-form input,
.contact-form textarea {
  background: var(--bg-3);
  border: 1px solid var(--border);
  color: var(--text);
  padding: 14px 16px;
  border-radius: 12px;
  font-family: inherit;
  font-size: 14px;
  resize: none;
  transition: 0.3s var(--transition);
}
.contact-form input:focus,
.contact-form textarea:focus {
  outline: none;
  border-color: var(--accent-2);
  box-shadow: 0 0 0 3px rgba(168, 85, 247, 0.15);
}
.contact-form textarea { min-height: 130px; }
.contact-form button {
  padding: 14px 32px; border-radius: 12px;
  background: linear-gradient(135deg, var(--accent-1), var(--accent-3));
  color: #fff; border: none; cursor: pointer;
  font-family: inherit; font-weight: 600; font-size: 15px;
  transition: 0.4s var(--transition);
}
.contact-form button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 16px 36px rgba(236, 72, 153, 0.4);
}
.contact-form button:disabled { opacity: 0.6; cursor: wait; }
.form-msg { font-size: 14px; text-align: center; }
.form-msg.success { color: #10b981; }
.form-msg.error { color: #ef4444; }

/* ===== Footer ===== */
footer {
  text-align: center; padding: 50px 20px;
  color: var(--text-muted); font-size: 0.9rem;
  border-top: 1px solid var(--border);
  margin-top: 60px;
}
footer .heart { color: var(--accent-3); display: inline-block; animation: pulse 1.5s infinite; }

@media (max-width: 640px) {
  nav { gap: 2px; padding: 6px 6px 6px 10px; top: 10px; }
  nav a.nav-link { font-size: 11px; padding: 6px 10px; }
  .theme-toggle { width: 32px; height: 32px; font-size: 13px; }
  section:not(.hero) { padding: 70px 16px; }
  .about-card { padding: 24px; }
  .avatar { width: 120px; height: 120px; font-size: 46px; }
}
</style>
</head>
<body>

<div class="noise"></div>
<canvas class="particles"></canvas>
<div class="scroll-progress"></div>
<div class="cursor-dot"></div>
<div class="cursor-ring"></div>

<div class="preloader">
  <div class="preloader-name">محمد امین سعیدی</div>
  <div class="preloader-bar"><div class="preloader-fill"></div></div>
  <div class="preloader-percent">0%</div>
</div>

<nav>
  <a href="#hero" class="nav-link">خانه</a>
  <a href="#about" class="nav-link">درباره</a>
  <a href="#skills" class="nav-link">مهارت‌ها</a>
  <a href="#experience" class="nav-link">تجربه</a>
  <a href="#projects" class="nav-link">پروژه‌ها</a>
  <a href="#contact" class="nav-link">تماس</a>
  <button class="theme-toggle" aria-label="تغییر تم">🌙</button>
</nav>

<div class="section-dots">
  <a href="#hero" data-target="hero" data-label="خانه"></a>
  <a href="#about" data-target="about" data-label="درباره"></a>
  <a href="#skills" data-target="skills" data-label="مهارت‌ها"></a>
  <a href="#experience" data-target="experience" data-label="تجربه"></a>
  <a href="#projects" data-target="projects" data-label="پروژه‌ها"></a>
  <a href="#contact" data-target="contact" data-label="تماس"></a>
</div>

<!-- Hero -->
<section id="hero" class="hero">
  <div class="hero-glow"></div>
  <div class="avatar-wrap">
    <div class="avatar">م</div>
  </div>
  <h1>محمد امین سعیدی</h1>
  <div class="typing"><span id="typing"></span><span class="cursor-blink"></span></div>
  <p class="hero-desc">
    توسعه‌دهنده وب و علاقه‌مند به ساخت تجربه‌های دیجیتال مدرن. عاشق پایتون، فلاسک و طراحی رابط‌های کاربری زیبا.
  </p>
  <div class="hero-btns">
    <a href="#contact" class="btn btn-primary" data-magnetic>تماس با من ↗</a>
    <a href="#projects" class="btn btn-ghost" data-magnetic>مشاهده پروژه‌ها</a>
  </div>
</section>

<!-- About -->
<section id="about">
  <div class="section-tag">01 — درباره من</div>
  <h2 class="section-title">درباره <span class="scramble">من</span></h2>
  <p class="section-sub">یک نگاه کوتاه به مسیر و علایقم</p>

  <div class="about-grid">
    <div class="about-card reveal">
      سلام! من <b>محمد امین سعیدی</b> هستم، یک توسعه‌دهنده وب که عاشق حل مسئله با کد است. تجربه کار با
      <b>Python</b>، <b>Flask</b>، <b>HTML/CSS/JS</b> و پایگاه‌داده‌ها رو دارم و همیشه در حال یادگیری
      تکنولوژی‌های جدیده‌ام. هدفم ساخت محصولاتیه که هم سریع باشن و هم تجربه‌ی کاربری لذت‌بخشی داشته باشن.
    </div>
    <div class="stats-grid">
      <div class="stat reveal d1">
        <div class="stat-num"><span data-count="4">0</span>+</div>
        <div class="stat-label">سال تجربه</div>
      </div>
      <div class="stat reveal d1">
        <div class="stat-num"><span data-count="25">0</span>+</div>
        <div class="stat-label">پروژه</div>
      </div>
      <div class="stat reveal d2">
        <div class="stat-num"><span data-count="15">0</span>+</div>
        <div class="stat-label">مشتری</div>
      </div>
      <div class="stat reveal d2">
        <div class="stat-num"><span data-count="100">0</span>%</div>
        <div class="stat-label">تعهد</div>
      </div>
    </div>
  </div>
</section>

<!-- Skills -->
<section id="skills">
  <div class="section-tag">02 — مهارت‌ها</div>
  <h2 class="section-title">مهارت <span class="scramble">ها</span></h2>
  <p class="section-sub">ابزارها و تکنولوژی‌هایی که با آن‌ها کار می‌کنم</p>

  <svg width="0" height="0" style="position:absolute">
    <defs>
      <linearGradient id="skillGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#6366f1"/>
        <stop offset="50%" stop-color="#a855f7"/>
        <stop offset="100%" stop-color="#ec4899"/>
      </linearGradient>
    </defs>
  </svg>

  <div class="skills-grid">
    <div class="skill-ring reveal">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="42" class="skill-bg"/>
        <circle cx="50" cy="50" r="42" class="skill-fg" data-percent="90"/>
      </svg>
      <div class="skill-label"><div class="skill-name">Python</div><div class="skill-value">90%</div></div>
    </div>
    <div class="skill-ring reveal">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="42" class="skill-bg"/>
        <circle cx="50" cy="50" r="42" class="skill-fg" data-percent="88"/>
      </svg>
      <div class="skill-label"><div class="skill-name">Flask</div><div class="skill-value">88%</div></div>
    </div>
    <div class="skill-ring reveal">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="42" class="skill-bg"/>
        <circle cx="50" cy="50" r="42" class="skill-fg" data-percent="92"/>
      </svg>
      <div class="skill-label"><div class="skill-name">HTML/CSS</div><div class="skill-value">92%</div></div>
    </div>
    <div class="skill-ring reveal">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="42" class="skill-bg"/>
        <circle cx="50" cy="50" r="42" class="skill-fg" data-percent="82"/>
      </svg>
      <div class="skill-label"><div class="skill-name">JavaScript</div><div class="skill-value">82%</div></div>
    </div>
    <div class="skill-ring reveal">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="42" class="skill-bg"/>
        <circle cx="50" cy="50" r="42" class="skill-fg" data-percent="78"/>
      </svg>
      <div class="skill-label"><div class="skill-name">SQL</div><div class="skill-value">78%</div></div>
    </div>
    <div class="skill-ring reveal">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="42" class="skill-bg"/>
        <circle cx="50" cy="50" r="42" class="skill-fg" data-percent="75"/>
      </svg>
      <div class="skill-label"><div class="skill-name">Docker</div><div class="skill-value">75%</div></div>
    </div>
  </div>
</section>

<!-- Experience -->
<section id="experience">
  <div class="section-tag">03 — تجربه کاری</div>
  <h2 class="section-title">تجربه <span class="scramble">کاری</span></h2>
  <p class="section-sub">مسیری که تا اینجا طی کردم</p>

  <div class="timeline">
    <div class="timeline-item reveal">
      <h3>توسعه‌دهنده بک‌اند</h3>
      <div class="meta">شرکت الف — ۱۴۰۲ تا امروز</div>
      <p>توسعه API با Flask، طراحی پایگاه‌داده و بهینه‌سازی عملکرد سرویس‌ها.</p>
    </div>
    <div class="timeline-item reveal">
      <h3>توسعه‌دهنده فول‌استک</h3>
      <div class="meta">استارتاپ ب — ۱۴۰۱ تا ۱۴۰۲</div>
      <p>ساخت رابط‌های کاربری با HTML/CSS/JS و اتصال به بک‌اند پایتون.</p>
    </div>
    <div class="timeline-item reveal">
      <h3>کارآموز برنامه‌نویسی</h3>
      <div class="meta">شرکت ج — ۱۴۰۰ تا ۱۴۰۱</div>
      <p>یادگیری اصول مهندسی نرم‌افزار و مشارکت در پروژه‌های کوچک.</p>
    </div>
  </div>
</section>

<!-- Projects -->
<section id="projects">
  <div class="section-tag">04 — پروژه‌ها</div>
  <h2 class="section-title">پروژه <span class="scramble">ها</span></h2>
  <p class="section-sub">چند نمونه از کارهای من — روی هر کارت هاور کن!</p>

  <div class="filters">
    <button data-filter="all" class="active">همه</button>
    <button data-filter="flask">Flask</button>
    <button data-filter="python">Python</button>
    <button data-filter="js">JavaScript</button>
  </div>

  <div class="projects-grid">
    <a href="#" class="project-card reveal" data-tags="flask python" data-tilt data-spotlight>
      <div class="proj-icon">🌐</div>
      <h3>وب‌سایت فروشگاهی</h3>
      <p>فروشگاه آنلاین با Flask و درگاه پرداخت، شامل پنل مدیریت و سبد خرید.</p>
      <div class="tags"><span class="tag">Flask</span><span class="tag">SQLite</span><span class="tag">Python</span></div>
    </a>
    <a href="#" class="project-card reveal d1" data-tags="js" data-tilt data-spotlight>
      <div class="proj-icon">📊</div>
      <h3>داشبورد تحلیلی</h3>
      <p>داشبورد تعاملی با نمودارهای زنده و فیلترهای پویا.</p>
      <div class="tags"><span class="tag">JavaScript</span><span class="tag">Chart.js</span></div>
    </a>
    <a href="#" class="project-card reveal d2" data-tags="python" data-tilt data-spotlight>
      <div class="proj-icon">🤖</div>
      <h3>ربات تلگرام</h3>
      <p>ربات هوشمند با پایتون برای پاسخ خودکار و اتصال به سرویس‌های خارجی.</p>
      <div class="tags"><span class="tag">Python</span><span class="tag">Telegram API</span></div>
    </a>
    <a href="#" class="project-card reveal" data-tags="flask python js" data-tilt data-spotlight>
      <div class="proj-icon">✍️</div>
      <h3>وبلاگ شخصی</h3>
      <p>سیستم مدیریت محتوای سبک با Flask و Markdown.</p>
      <div class="tags"><span class="tag">Flask</span><span class="tag">Markdown</span></div>
    </a>
  </div>
</section>

<!-- Contact -->
<section id="contact">
  <div class="section-tag">05 — تماس</div>
  <h2 class="section-title">با من در <span class="scramble">تماس</span> باش</h2>
  <p class="section-sub">خوشحال می‌شم با هم همکاری کنیم</p>

  <div class="contact-wrap">
    <div class="contact-info">
      <a href="mailto:you@example.com" class="contact-link reveal">
        <div class="icon">✉️</div>
        <div><div style="font-size:12px;color:var(--text-muted);">ایمیل</div>you@example.com</div>
      </a>
      <a href="https://github.com/" target="_blank" class="contact-link reveal d1">
        <div class="icon">🐙</div>
        <div><div style="font-size:12px;color:var(--text-muted);">گیت‌هاب</div>github.com/username</div>
      </a>
      <a href="https://linkedin.com/" target="_blank" class="contact-link reveal d2">
        <div class="icon">💼</div>
        <div><div style="font-size:12px;color:var(--text-muted);">لینکدین</div>linkedin.com/in/username</div>
      </a>
      <a href="https://t.me/" target="_blank" class="contact-link reveal d3">
        <div class="icon">✈️</div>
        <div><div style="font-size:12px;color:var(--text-muted);">تلگرام</div>@username</div>
      </a>
    </div>

    <form class="contact-form reveal" id="contactForm">
      <input type="text" name="name" placeholder="نام شما" required>
      <input type="email" name="email" placeholder="ایمیل شما" required>
      <textarea name="message" placeholder="پیام شما..." required></textarea>
      <button type="submit">ارسال پیام ↗</button>
      <div class="form-msg" id="formMsg"></div>
    </form>
  </div>
</section>

<footer>
  ساخته‌شده با <span class="heart">❤️</span> توسط محمد امین سعیدی © ۱۴۰۴
</footer>

<script>
/* ============ Preloader ============ */
(function() {
  const pre = document.querySelector('.preloader');
  const fill = document.querySelector('.preloader-fill');
  const pct = document.querySelector('.preloader-percent');
  let p = 0;
  const iv = setInterval(() => {
    p += Math.random() * 14;
    if (p >= 100) {
      p = 100;
      clearInterval(iv);
      setTimeout(() => pre.classList.add('done'), 300);
    }
    fill.style.width = p + '%';
    pct.textContent = Math.floor(p) + '%';
  }, 80);
})();

/* ============ Custom Cursor ============ */
if (matchMedia('(pointer: fine)').matches) {
  const dot = document.querySelector('.cursor-dot');
  const ring = document.querySelector('.cursor-ring');
  let mx = innerWidth / 2, my = innerHeight / 2, rx = mx, ry = my;

  document.addEventListener('mousemove', e => {
    mx = e.clientX; my = e.clientY;
    dot.style.transform = `translate(${mx}px, ${my}px) translate(-50%, -50%)`;
  });

  (function loop() {
    rx += (mx - rx) * 0.18;
    ry += (my - ry) * 0.18;
    ring.style.transform = `translate(${rx}px, ${ry}px) translate(-50%, -50%)`;
    requestAnimationFrame(loop);
  })();

  document.querySelectorAll('a, button, .skill-ring, .project-card').forEach(el => {
    el.addEventListener('mouseenter', () => ring.classList.add('hover'));
    el.addEventListener('mouseleave', () => ring.classList.remove('hover'));
  });
}

/* ============ Particles ============ */
(function() {
  const canvas = document.querySelector('.particles');
  const ctx = canvas.getContext('2d');
  let particles = [];
  function resize() {
    canvas.width = innerWidth;
    canvas.height = innerHeight;
  }
  resize();
  addEventListener('resize', resize);

  const COUNT = innerWidth < 768 ? 40 : 75;
  for (let i = 0; i < COUNT; i++) {
    particles.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      vx: (Math.random() - 0.5) * 0.35,
      vy: (Math.random() - 0.5) * 0.35,
      r: Math.random() * 1.5 + 0.6
    });
  }

  function draw() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
    const color = isDark ? 'rgba(168, 85, 247, 0.7)' : 'rgba(147, 51, 234, 0.5)';

    for (const p of particles) {
      p.x += p.vx; p.y += p.vy;
      if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
      if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x;
        const dy = particles[i].y - particles[j].y;
        const d = Math.sqrt(dx * dx + dy * dy);
        if (d < 130) {
          const alpha = 0.15 * (1 - d / 130);
          ctx.strokeStyle = isDark
            ? `rgba(99, 102, 241, ${alpha})`
            : `rgba(79, 70, 229, ${alpha})`;
          ctx.lineWidth = 1;
          ctx.beginPath();
          ctx.moveTo(particles[i].x, particles[i].y);
          ctx.lineTo(particles[j].x, particles[j].y);
          ctx.stroke();
        }
      }
    }
    requestAnimationFrame(draw);
  }
  draw();
})();

/* ============ Theme Toggle ============ */
(function() {
  const btn = document.querySelector('.theme-toggle');
  const saved = localStorage.getItem('theme') || 'dark';
  document.documentElement.setAttribute('data-theme', saved);
  btn.textContent = saved === 'dark' ? '🌙' : '☀️';
  btn.addEventListener('click', () => {
    const cur = document.documentElement.getAttribute('data-theme');
    const next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    btn.textContent = next === 'dark' ? '🌙' : '☀️';
  });
})();

/* ============ Scroll Progress ============ */
(function() {
  const bar = document.querySelector('.scroll-progress');
  addEventListener('scroll', () => {
    const h = document.documentElement.scrollHeight - innerHeight;
    const p = h > 0 ? scrollY / h : 0;
    bar.style.transform = `scaleX(${p})`;
  });
})();

/* ============ Typing Effect ============ */
(function() {
  const roles = [
    "توسعه‌دهنده بک‌اند 🐍",
    "متخصص Flask 🌶️",
    "عاشق طراحی وب 🎨",
    "حل‌کننده مسئله 🧩"
  ];
  let ri = 0, ci = 0, del = false;
  const el = document.getElementById('typing');
  (function type() {
    const cur = roles[ri];
    if (!del) {
      el.textContent = cur.slice(0, ++ci);
      if (ci === cur.length) { del = true; return setTimeout(type, 1800); }
    } else {
      el.textContent = cur.slice(0, --ci);
      if (ci === 0) { del = false; ri = (ri + 1) % roles.length; }
    }
    setTimeout(type, del ? 45 : 95);
  })();
})();

/* ============ Text Scramble ============ */
class Scrambler {
  constructor(el) {
    this.el = el;
    this.chars = '!<>-_\\\\/[]{}=+*^?#___';
    this.original = el.textContent;
  }
  scramble() {
    const length = this.original.length;
    let frame = 0;
    const total = 28;
    const tick = () => {
      let out = '';
      const progress = frame / total;
      for (let i = 0; i < length; i++) {
        if (i < progress * length) out += this.original[i];
        else if (this.original[i] === ' ') out += ' ';
        else out += this.chars[Math.floor(Math.random() * this.chars.length)];
      }
      this.el.textContent = out;
      frame++;
      if (frame <= total) requestAnimationFrame(tick);
      else this.el.textContent = this.original;
    };
    tick();
  }
}
document.querySelectorAll('.scramble').forEach(el => {
  const obs = new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) {
      new Scrambler(el).scramble();
      obs.disconnect();
    }
  }, { threshold: 0.5 });
  obs.observe(el);
});

/* ============ Reveal on Scroll ============ */
const revealObs = new IntersectionObserver(entries => {
  entries.forEach(e => {
    if (e.isIntersecting) {
      e.target.classList.add('show');
      revealObs.unobserve(e.target);
    }
  });
}, { threshold: 0.12 });
document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));

/* ============ Magnetic Buttons ============ */
document.querySelectorAll('[data-magnetic]').forEach(el => {
  el.addEventListener('mousemove', e => {
    const rect = el.getBoundingClientRect();
    const x = e.clientX - rect.left - rect.width / 2;
    const y = e.clientY - rect.top - rect.height / 2;
    el.style.transform = `translate(${x * 0.3}px, ${y * 0.3}px)`;
  });
  el.addEventListener('mouseleave', () => { el.style.transform = ''; });
});

/* ============ Skill Rings ============ */
document.querySelectorAll('.skill-fg').forEach(c => {
  const percent = +c.dataset.percent;
  const C = 2 * Math.PI * 42;
  c.style.strokeDasharray = C;
  c.style.strokeDashoffset = C;
  const obs = new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) {
      const start = performance.now();
      const dur = 1600;
      const target = C * (1 - percent / 100);
      (function anim(now) {
        const t = Math.min((now - start) / dur, 1);
        const ease = 1 - Math.pow(1 - t, 3);
        c.style.strokeDashoffset = C - (C - target) * ease;
        if (t < 1) requestAnimationFrame(anim);
      })(start);
      obs.disconnect();
    }
  }, { threshold: 0.5 });
  obs.observe(c);
});

/* ============ Counter Animation ============ */
document.querySelectorAll('[data-count]').forEach(el => {
  const target = +el.dataset.count;
  const obs = new IntersectionObserver(entries => {
    if (entries[0].isIntersecting) {
      const start = performance.now();
      const dur = 1800;
      (function anim(now) {
        const t = Math.min((now - start) / dur, 1);
        const ease = 1 - Math.pow(1 - t, 3);
        el.textContent = Math.floor(target * ease);
        if (t < 1) requestAnimationFrame(anim);
        else el.textContent = target;
      })(start);
      obs.disconnect();
    }
  }, { threshold: 0.5 });
  obs.observe(el);
});

/* ============ 3D Tilt + Spotlight ============ */
document.querySelectorAll('[data-tilt]').forEach(el => {
  el.addEventListener('mousemove', e => {
    const rect = el.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    el.style.setProperty('--mx', x + 'px');
    el.style.setProperty('--my', y + 'px');
    const cx = rect.width / 2;
    const cy = rect.height / 2;
    const rx = ((y - cy) / cy) * -8;
    const ry = ((x - cx) / cx) * 8;
    el.style.transform = `perspective(1000px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-8px)`;
  });
  el.addEventListener('mouseleave', () => { el.style.transform = ''; });
});

/* ============ Project Filter ============ */
document.querySelectorAll('.filters button').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.filters button').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const filter = btn.dataset.filter;
    document.querySelectorAll('.project-card').forEach(card => {
      const tags = card.dataset.tags || '';
      if (filter === 'all' || tags.includes(filter)) {
        card.style.display = '';
        setTimeout(() => card.style.opacity = '1', 10);
      } else {
        card.style.opacity = '0';
        setTimeout(() => card.style.display = 'none', 250);
      }
    });
  });
});

/* ============ Nav Highlight + Section Dots ============ */
(function() {
  const sections = document.querySelectorAll('section[id]');
  const navLinks = document.querySelectorAll('.nav-link');
  const dots = document.querySelectorAll('.section-dots a');
  addEventListener('scroll', () => {
    let current = '';
    sections.forEach(s => {
      if (scrollY >= s.offsetTop - 200) current = s.id;
    });
    navLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + current));
    dots.forEach(d => d.classList.toggle('active', d.dataset.target === current));
  });
})();

/* ============ Contact Form ============ */
document.getElementById('contactForm').addEventListener('submit', async e => {
  e.preventDefault();
  const form = e.target;
  const btn = form.querySelector('button');
  const msg = document.getElementById('formMsg');
  const data = Object.fromEntries(new FormData(form));

  btn.disabled = true;
  const oldText = btn.textContent;
  btn.textContent = 'در حال ارسال...';
  msg.className = 'form-msg';
  msg.textContent = '';

  try {
    const res = await fetch('/api/contact', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    const j = await res.json();
    if (j.ok) {
      msg.className = 'form-msg success';
      msg.textContent = '✅ ' + j.message;
      form.reset();
    } else {
      msg.className = 'form-msg error';
      msg.textContent = '❌ ' + (j.error || 'خطا');
    }
  } catch (err) {
    msg.className = 'form-msg error';
    msg.textContent = '❌ خطای شبکه';
  } finally {
    btn.disabled = false;
    btn.textContent = oldText;
  }
});
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return HTML

@app.route('/api/contact', methods=['POST'])
def contact():
    try:
        data = request.get_json(silent=True) or {}
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip()
        msg = (data.get('message') or '').strip()
        if not name or not email or not msg:
            return jsonify(ok=False, error='همه فیلدها الزامی هستند'), 400
        if '@' not in email:
            return jsonify(ok=False, error='ایمیل نامعتبر است'), 400
        with open('messages.csv', 'a', newline='', encoding='utf-8') as f:
            csv.writer(f).writerow([datetime.now().isoformat(), name, email, msg])
        return jsonify(ok=True, message='پیام شما ثبت شد. ممنون!')
    except Exception:
        return jsonify(ok=False, error='خطای سرور'), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
