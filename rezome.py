# -*- coding: utf-8 -*-
"""
NEXORA STUDIO — CINEMATIC PREMIUM v2
اجرا: pip install Flask && python app.py
Render: gunicorn app:app
"""
from flask import Flask, render_template_string, request, jsonify, Response
import os, csv, re, secrets
from urllib.parse import urlsplit
from datetime import datetime
from pathlib import Path

app = Flask(__name__, static_folder=None)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_urlsafe(48)
BASE_URL = os.environ.get('BASE_URL', '').rstrip('/')
app.config.update(
    MAX_CONTENT_LENGTH=3_000_000,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Lax',
    SESSION_COOKIE_SECURE=os.environ.get('COOKIE_SECURE', '0') == '1',
)

@app.before_request
def _guard():
    if request.method in {"POST", "PUT", "PATCH", "DELETE"} and request.path.startswith("/api/"):
        origin = request.headers.get("Origin")
        if origin:
            try:
                if urlsplit(origin).netloc.lower() != request.host.lower():
                    return jsonify(ok=False, error="CORS not allowed"), 403
            except ValueError:
                return jsonify(ok=False, error="Invalid origin"), 403

@app.after_request
def _headers(r):
    r.headers.setdefault("X-Content-Type-Options", "nosniff")
    r.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    r.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    r.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    return r

@app.errorhandler(413)
def _413(_e):
    return jsonify(ok=False, error="Payload too large"), 413

@app.route("/healthz")
def health():
    return jsonify(ok=True, service="NEXORA STUDIO v2")

MESSAGES_FILE = Path('messages.csv')
ALLOWED_LANGS = ('fa', 'en')
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

# ============================================================ TRANSLATIONS
TRANSLATIONS = {
  "fa": {
    "dir": "rtl",
    "nav_home": "خانه", "nav_about": "درباره", "nav_skills": "مهارت‌ها",
    "nav_work": "پروژه‌ها", "nav_exp": "تجربه", "nav_contact": "تماس",
    "hero_tag": "NEXORA STUDIO — ۱۴۰۳",
    "hero_desc": "ساخت تجربه‌های دیجیتال با عمق، دقت و نورپردازی حرفه‌ای.",
    "hero_cta_work": "دیدن پروژه‌ها",
    "hero_cta_contact": "شروع همکاری",
    "scroll": "اسکرول کن",
    "sec_about_tag": "01 — درباره",
    "sec_about_title": "پشت", "sec_about_accent": "کد",
    "sec_about_sub": "یک نگاه کوتاه به مسیر و فلسفه کاری",
    "sec_skills_tag": "02 — مهارت‌ها",
    "sec_skills_title": "جعبه", "sec_skills_accent": "ابزار",
    "sec_skills_sub": "تکنولوژی‌هایی که هر روز با آن‌ها کار می‌کنم",
    "sec_work_tag": "03 — پروژه‌ها",
    "sec_work_title": "کارهای", "sec_work_accent": "منتخب",
    "sec_work_sub": "چند نمونه واقعی — روی هر کدام کلیک کن",
    "sec_exp_tag": "04 — تجربه",
    "sec_exp_title": "مسیر", "sec_exp_accent": "حرفه‌ای",
    "sec_exp_sub": "جایی که تا این لحظه رسیده‌ام",
    "sec_contact_tag": "05 — تماس",
    "sec_contact_title": "بیا با هم", "sec_contact_accent": "بسازیم",
    "sec_contact_sub": "برای همکاری یا سوال، پیام بده",
    "btn_send": "ارسال پیام",
    "btn_sending": "در حال ارسال...",
    "form_name": "نام شما", "form_email": "ایمیل",
    "form_message": "پیام شما...",
    "form_success": "پیام ثبت شد. ممنون!",
    "form_error": "خطا در ارسال",
    "form_network": "خطای شبکه",
    "form_missing": "لطفاً همه فیلدها را پر کنید.",
    "form_bad_email": "ایمیل معتبر نیست.",
    "filter_all": "همه", "filter_web": "وب",
    "filter_bot": "ربات", "filter_tool": "ابزار",
    "years_exp": "سال تجربه", "projects_done": "پروژه",
    "clients": "مشتری", "commitment": "تعهد",
    "featured": "ویژه", "visit": "مشاهده آنلاین",
    "close": "بستن", "copy_email": "کپی ایمیل",
    "email_copied": "ایمیل کپی شد!",
    "theme_toggle": "تغییر تم",
    "lang_switch": "EN",
    "footer_text": "ساخته‌شده با ♥ توسط محمد امین سعیدی",
    "meta_title": "محمد امین سعیدی | توسعه‌دهنده Python و Flask",
    "meta_desc": "پورتفولیوی حرفه‌ای محمد امین سعیدی — توسعه‌دهنده وب با Python، Flask، JavaScript و پایگاه‌داده",
    "meta_keywords": "محمد امین سعیدی, توسعه‌دهنده وب, Python, Flask, پورتفولیو, رزومه",
    "modal_tech": "تکنولوژی‌ها",
    "notfound_title": "صفحه پیدا نشد",
    "notfound_desc": "این آدرس وجود نداره.",
    "notfound_back": "برگشت به خانه",
  },
  "en": {
    "dir": "ltr",
    "nav_home": "Home", "nav_about": "About", "nav_skills": "Skills",
    "nav_work": "Work", "nav_exp": "Experience", "nav_contact": "Contact",
    "hero_tag": "NEXORA STUDIO — 2024",
    "hero_desc": "Crafting digital experiences with depth, precision and professional lighting.",
    "hero_cta_work": "View work",
    "hero_cta_contact": "Start a project",
    "scroll": "Scroll",
    "sec_about_tag": "01 — About",
    "sec_about_title": "Behind", "sec_about_accent": "the code",
    "sec_about_sub": "A short look at my path and philosophy",
    "sec_skills_tag": "02 — Skills",
    "sec_skills_title": "Tool", "sec_skills_accent": "box",
    "sec_skills_sub": "Technologies I work with every day",
    "sec_work_tag": "03 — Work",
    "sec_work_title": "Selected", "sec_work_accent": "projects",
    "sec_work_sub": "A few real samples — click any card",
    "sec_exp_tag": "04 — Experience",
    "sec_exp_title": "Career", "sec_exp_accent": "path",
    "sec_exp_sub": "Where I've arrived so far",
    "sec_contact_tag": "05 — Contact",
    "sec_contact_title": "Let's build", "sec_contact_accent": "together",
    "sec_contact_sub": "For collaboration or questions, drop a message",
    "btn_send": "Send message",
    "btn_sending": "Sending...",
    "form_name": "Your name", "form_email": "Email",
    "form_message": "Your message...",
    "form_success": "Message sent. Thanks!",
    "form_error": "Send error",
    "form_network": "Network error",
    "form_missing": "Please fill all fields.",
    "form_bad_email": "Invalid email.",
    "filter_all": "All", "filter_web": "Web",
    "filter_bot": "Bot", "filter_tool": "Tool",
    "years_exp": "Years exp", "projects_done": "Projects",
    "clients": "Clients", "commitment": "Commitment",
    "featured": "Featured", "visit": "Visit live",
    "close": "Close", "copy_email": "Copy email",
    "email_copied": "Email copied!",
    "theme_toggle": "Toggle theme",
    "lang_switch": "فا",
    "footer_text": "Made with ♥ by Mohammad Amin Saeedi",
    "meta_title": "Mohammad Amin Saeedi | Python & Flask Developer",
    "meta_desc": "Professional portfolio of Mohammad Amin Saeedi — web developer with Python, Flask, JavaScript and databases",
    "meta_keywords": "Mohammad Amin Saeedi, web developer, Python, Flask, portfolio, resume",
    "modal_tech": "Technologies",
    "notfound_title": "Page not found",
    "notfound_desc": "This address doesn't exist.",
    "notfound_back": "Back home",
  },
}

# ============================================================ RESUME DATA
RESUME = {
  "fa": {
    "name": "محمد امین سعیدی",
    "hero_name": "AMIN",
    "initial": "A",
    "bio": "من <b>محمد امین سعیدی</b> هستم، توسعه‌دهنده‌ای که با کد مسئله حل می‌کند. با <b>Python</b>، <b>Flask</b>، <b>HTML/CSS/JS</b> و پایگاه‌داده‌ها کار می‌کنم و همیشه دنبال یادگیری تکنولوژی‌های جدید هستم.",
    "stats": [
      {"value": 4, "label_key": "years_exp", "suffix": "+"},
      {"value": 25, "label_key": "projects_done", "suffix": "+"},
      {"value": 15, "label_key": "clients", "suffix": "+"},
      {"value": 100, "label_key": "commitment", "suffix": "%"},
    ],
    "skills": [
      {"name": "Python", "percent": 90}, {"name": "Flask", "percent": 88},
      {"name": "HTML/CSS", "percent": 92}, {"name": "JavaScript", "percent": 82},
      {"name": "SQL", "percent": 78}, {"name": "Docker", "percent": 75},
    ],
    "experience": [
      {"role": "توسعه‌دهنده بک‌اند", "company": "شرکت الف", "date": "۱۴۰۲ تا امروز",
       "desc": "توسعه API با Flask، طراحی پایگاه‌داده و بهینه‌سازی عملکرد سرویس‌ها."},
      {"role": "توسعه‌دهنده فول‌استک", "company": "استارتاپ ب", "date": "۱۴۰۱ تا ۱۴۰۲",
       "desc": "ساخت رابط‌های کاربری با HTML/CSS/JS و اتصال به بک‌اند پایتون."},
      {"role": "کارآموز برنامه‌نویسی", "company": "شرکت ج", "date": "۱۴۰۰ تا ۱۴۰۱",
       "desc": "یادگیری اصول مهندسی نرم‌افزار و مشارکت در پروژه‌های کوچک."},
    ],
    "projects": [
      {"id": "shop", "icon": "🛒", "name": "فروشگاه آنلاین", "featured": True,
       "category": "web", "size": "lg", "cover": "shop",
       "short": "فروشگاه اینترنتی کامل با درگاه پرداخت و پنل مدیریت.",
       "long": "یک فروشگاه اینترنتی کامل با احراز هویت، سبد خرید، درگاه پرداخت Stripe، پنل مدیریت و API RESTful با Flask.",
       "tags": ["Flask", "SQLite", "Python", "Stripe", "Tailwind"],
       "demo": "https://shop-demo.example.com"},
      {"id": "dash", "icon": "📊", "name": "داشبورد تحلیلی", "featured": False,
       "category": "web", "size": "md", "cover": "dash",
       "short": "داشبورد تعاملی با نمودارهای زنده و فیلترهای پویا.",
       "long": "داشبورد مدیریتی برای نمایش داده‌های فروش، ترافیک و کاربران با Chart.js و خروجی CSV.",
       "tags": ["JavaScript", "Chart.js", "REST API", "CSS Grid"],
       "demo": "https://dash-demo.example.com"},
      {"id": "bot", "icon": "🤖", "name": "ربات تلگرام", "featured": False,
       "category": "bot", "size": "md", "cover": "bot",
       "short": "ربات هوشمند با پایتون برای پاسخ خودکار و اتصال به سرویس‌ها.",
       "long": "ربات تلگرام با aiogram که به سرویس‌های خارجی متصل می‌شه، پاسخ هوشمند می‌ده و سفارشات رو ثبت می‌کنه.",
       "tags": ["Python", "aiogram", "Redis", "PostgreSQL"],
       "demo": ""},
      {"id": "blog", "icon": "✍️", "name": "وبلاگ شخصی", "featured": False,
       "category": "web", "size": "sm", "cover": "blog",
       "short": "CMS سبک با Flask و Markdown.",
       "long": "CMS ساده برای نوشتن و انتشار مقاله با پشتیبانی Markdown، دسته‌بندی، جستجو و کامنت.",
       "tags": ["Flask", "Markdown", "SQLite", "SEO"],
       "demo": "https://blog.example.com"},
      {"id": "tool", "icon": "🛠", "name": "ابزار آموزشی", "featured": False,
       "category": "tool", "size": "sm", "cover": "tool",
       "short": "پلتفرم آموزش تعاملی با تمرین‌های زنده.",
       "long": "ابزار آموزش تعاملی برای تدریس مفاهیم برنامه‌نویسی با تمرین‌های زنده و بازخورد فوری.",
       "tags": ["JavaScript", "WebSockets", "Flask", "SQLite"],
       "demo": ""},
    ],
    "contact": {"email": "madmaminsaeidi1391@gmail.com",
                "telegram": "https://t.me/Amin_handala",
                "telegram_label": "@Amin_handala"},
  },
  "en": {
    "name": "Mohammad Amin Saeedi",
    "hero_name": "AMIN",
    "initial": "A",
    "bio": "I'm <b>Mohammad Amin Saeedi</b>, a developer who solves problems with code. I work with <b>Python</b>, <b>Flask</b>, <b>HTML/CSS/JS</b> and databases, always exploring new tech.",
    "stats": [
      {"value": 4, "label_key": "years_exp", "suffix": "+"},
      {"value": 25, "label_key": "projects_done", "suffix": "+"},
      {"value": 15, "label_key": "clients", "suffix": "+"},
      {"value": 100, "label_key": "commitment", "suffix": "%"},
    ],
    "skills": [
      {"name": "Python", "percent": 90}, {"name": "Flask", "percent": 88},
      {"name": "HTML/CSS", "percent": 92}, {"name": "JavaScript", "percent": 82},
      {"name": "SQL", "percent": 78}, {"name": "Docker", "percent": 75},
    ],
    "experience": [
      {"role": "Backend Developer", "company": "Company A", "date": "2023 – Present",
       "desc": "Developed Flask APIs, designed databases, and optimized service performance."},
      {"role": "Full-Stack Developer", "company": "Startup B", "date": "2022 – 2023",
       "desc": "Built user interfaces with HTML/CSS/JS and connected them to Python backends."},
      {"role": "Software Engineering Intern", "company": "Company C", "date": "2021 – 2022",
       "desc": "Learned software engineering principles and contributed to small projects."},
    ],
    "projects": [
      {"id": "shop", "icon": "🛒", "name": "E-commerce Website", "featured": True,
       "category": "web", "size": "lg", "cover": "shop",
       "short": "Complete online store with payment gateway and admin panel.",
       "long": "A complete online store with user auth, cart, Stripe payment gateway, admin panel, and RESTful API with Flask.",
       "tags": ["Flask", "SQLite", "Python", "Stripe", "Tailwind"],
       "demo": "https://shop-demo.example.com"},
      {"id": "dash", "icon": "📊", "name": "Analytics Dashboard", "featured": False,
       "category": "web", "size": "md", "cover": "dash",
       "short": "Interactive dashboard with live charts and dynamic filters.",
       "long": "Management dashboard showing sales, traffic, and user data with Chart.js and CSV export.",
       "tags": ["JavaScript", "Chart.js", "REST API", "CSS Grid"],
       "demo": "https://dash-demo.example.com"},
      {"id": "bot", "icon": "🤖", "name": "Telegram Bot", "featured": False,
       "category": "bot", "size": "md", "cover": "bot",
       "short": "Smart bot with Python for auto-replies and external services.",
       "long": "Telegram bot using aiogram that connects to external services, replies smartly, and records orders.",
       "tags": ["Python", "aiogram", "Redis", "PostgreSQL"],
       "demo": ""},
      {"id": "blog", "icon": "✍️", "name": "Personal Blog", "featured": False,
       "category": "web", "size": "sm", "cover": "blog",
       "short": "Lightweight CMS with Flask and Markdown.",
       "long": "Simple CMS for writing and publishing articles with Markdown support, categories, search, and comments.",
       "tags": ["Flask", "Markdown", "SQLite", "SEO"],
       "demo": "https://blog.example.com"},
      {"id": "tool", "icon": "🛠", "name": "Learning Tool", "featured": False,
       "category": "tool", "size": "sm", "cover": "tool",
       "short": "Interactive learning platform with live exercises.",
       "long": "Interactive learning tool for teaching programming concepts with live exercises and instant feedback.",
       "tags": ["JavaScript", "WebSockets", "Flask", "SQLite"],
       "demo": ""},
    ],
    "contact": {"email": "madmaminsaeidi1391@gmail.com",
                "telegram": "https://t.me/Amin_handala",
                "telegram_label": "@Amin_handala"},
  },
}

# ============================================================ FAVICON (SVG vector — scales cleanly to 16/32/48/180)
# SVG is a vector format: declared with sizes="any", 32x32, 48x48, 180x180 in <head>
# Chrome/Firefox/Safari/iOS12+/Google all render SVG favicons at any size cleanly.
FAVICON_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<defs>
  <radialGradient id="bg" cx="50%" cy="30%" r="80%">
    <stop offset="0%" stop-color="#131a30"/>
    <stop offset="55%" stop-color="#060912"/>
    <stop offset="100%" stop-color="#02030a"/>
  </radialGradient>
  <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#ffffff"/>
    <stop offset="35%" stop-color="#e8ecf5"/>
    <stop offset="65%" stop-color="#8b93a8"/>
    <stop offset="100%" stop-color="#00d4ff"/>
  </linearGradient>
  <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#00d4ff"/>
    <stop offset="50%" stop-color="#8b5cf6"/>
    <stop offset="100%" stop-color="#3b82f6"/>
  </linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="1.2" result="blur"/>
    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
</defs>
<rect width="64" height="64" rx="14" fill="url(#bg)"/>
<circle cx="32" cy="32" r="26" fill="none" stroke="url(#ring)" stroke-width="1.5" opacity="0.55"/>
<circle cx="32" cy="32" r="21" fill="none" stroke="url(#ring)" stroke-width="0.9" opacity="0.35"/>
<circle cx="32" cy="32" r="16" fill="none" stroke="url(#ring)" stroke-width="0.6" opacity="0.2"/>
<path d="M 18 50 L 32 14 L 46 50 M 24 40 L 40 40"
  fill="none" stroke="url(#chrome)" stroke-width="6"
  stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)"/>
</svg>'''

# ============================================================ CSS
MAIN_CSS = r"""
:root{
  --tr: cubic-bezier(.22,1,.36,1);
  --tr-fast: cubic-bezier(.4,0,.2,1);
  --font-body: 'Vazirmatn', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
  --font-display: 'Orbitron', 'Vazirmatn', sans-serif;
  --electric: #00d4ff;
  --blue: #3b82f6;
  --violet: #8b5cf6;
  --chrome-1: #ffffff;
  --chrome-2: #e8ecf5;
  --chrome-3: #8b93a8;
  --chrome-4: #5a6376;
}
[data-theme="dark"]{
  --bg-0:#02030a; --bg-1:#05070f; --bg-2:#0a0e1a; --bg-3:#121828;
  --ink:#e8eaf2; --muted:#8b93a8;
  --line: rgba(232,234,242,.08);
  --line-strong: rgba(232,234,242,.16);
  --glass: rgba(255,255,255,.035);
  --glass-strong: rgba(255,255,255,.06);
  --shadow-1: 0 20px 60px rgba(0,0,0,.5);
  --shadow-2: 0 30px 90px rgba(0,0,0,.6);
  --glow-blue: rgba(59,130,246,.5);
  --glow-violet: rgba(139,92,246,.45);
  --glow-electric: rgba(0,212,255,.5);
}
[data-theme="light"]{
  --bg-0:#f4f6fb; --bg-1:#ffffff; --bg-2:#eef2f9; --bg-3:#e2e8f4;
  --ink:#0a0e1a; --muted:#52607a;
  --line: rgba(10,14,26,.08);
  --line-strong: rgba(10,14,26,.16);
  --glass: rgba(255,255,255,.6);
  --glass-strong: rgba(255,255,255,.8);
  --shadow-1: 0 20px 60px rgba(10,14,26,.12);
  --shadow-2: 0 30px 90px rgba(10,14,26,.16);
  --glow-blue: rgba(59,130,246,.35);
  --glow-violet: rgba(139,92,246,.3);
  --glow-electric: rgba(0,212,255,.4);
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:90px;-webkit-text-size-adjust:100%}
body{
  font-family: var(--font-body);
  background: var(--bg-0); color: var(--ink);
  line-height:1.85; overflow-x:hidden; min-height:100vh;
  transition: background .6s var(--tr), color .4s var(--tr);
  -webkit-font-smoothing: antialiased;
}
::selection{ background: var(--violet); color:#fff }
::-webkit-scrollbar{ width:9px }
::-webkit-scrollbar-track{ background: var(--bg-1) }
::-webkit-scrollbar-thumb{
  background: linear-gradient(180deg, var(--electric), var(--violet));
  border-radius: 10px;
}
img,svg{ display:block; max-width:100% }
button{ font-family:inherit; cursor:pointer; border:none; background:none; color:inherit }
a{ color:inherit; text-decoration:none }

/* ============ BACKDROP ============ */
.backdrop{ position:fixed; inset:0; z-index:0; pointer-events:none; overflow:hidden }
.bg-aurora{
  position:absolute; inset:-20%;
  background:
    radial-gradient(ellipse 40% 30% at 20% 30%, var(--glow-blue), transparent 60%),
    radial-gradient(ellipse 35% 35% at 80% 70%, var(--glow-violet), transparent 60%),
    radial-gradient(ellipse 50% 40% at 50% 90%, var(--glow-electric), transparent 60%);
  filter: blur(80px); opacity:.35;
  animation: auroraMove 22s ease-in-out infinite alternate;
}
[data-theme="light"] .bg-aurora{ opacity:.22 }
@keyframes auroraMove{
  0%{ transform: translate3d(-4%,-2%,0) scale(1) }
  50%{ transform: translate3d(3%,4%,0) scale(1.08) }
  100%{ transform: translate3d(-2%,3%,0) scale(.96) }
}
.mouse-light{
  position:fixed; top:0; left:0; width:700px; height:700px;
  border-radius:50%; pointer-events:none; z-index:1;
  background: radial-gradient(circle, var(--glow-electric) 0%, transparent 55%);
  opacity:0;
  transform: translate3d(var(--mx,-9999px), var(--my,-9999px), 0) translate(-50%,-50%);
  transition: opacity .4s;
  mix-blend-mode: screen;
  will-change: transform;
}
[data-theme="light"] .mouse-light{ mix-blend-mode:multiply; opacity:.2 }
body.pointer-on .mouse-light{ opacity:1 }
@media (hover:none),(pointer:coarse){
  .mouse-light{ display:none }
  .bg-aurora{ filter: blur(40px); animation-duration: 40s }
}

/* ============ SCROLL BAR ============ */
.scroll-bar{
  position:fixed; top:0; left:0; right:0; height:2px;
  background: linear-gradient(90deg, var(--electric), var(--violet), var(--blue));
  transform-origin:left; transform:scaleX(0); z-index:200;
  box-shadow: 0 0 12px var(--glow-electric);
}

/* ============ NAV ============ */
.nav-wrap{
  position:fixed; top:18px; left:50%; transform:translateX(-50%);
  z-index:150; max-width: calc(100vw - 24px);
}
.nav{
  display:flex; align-items:center; gap:4px;
  padding: 6px 6px 6px 14px;
  background: var(--glass);
  border:1px solid var(--line); border-radius:999px;
  backdrop-filter: blur(24px) saturate(1.4);
  -webkit-backdrop-filter: blur(24px) saturate(1.4);
  box-shadow: 0 12px 40px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.06);
  transition: padding .35s var(--tr), background .35s;
  overflow-x:auto; scrollbar-width:none;
}
.nav::-webkit-scrollbar{ display:none }
[dir="rtl"] .nav{ padding: 6px 14px 6px 6px }
.nav.shrink{ padding: 4px 4px 4px 10px }
[dir="rtl"] .nav.shrink{ padding: 4px 10px 4px 4px }

.nav a{
  font-size:12.5px; font-weight:600; letter-spacing:.01em;
  color: var(--muted);
  padding: 7px 13px; border-radius:999px;
  transition: color .3s, background .3s;
  white-space:nowrap; flex-shrink:0;
  position:relative;
}
.nav a:hover{ color: var(--ink) }
.nav a.active{
  color:#fff;
  background: linear-gradient(135deg, var(--blue), var(--violet));
  box-shadow: 0 4px 18px var(--glow-violet), inset 0 1px 0 rgba(255,255,255,.2);
}
.nav a.active::after{
  content:''; position:absolute; bottom:-2px; left:50%;
  width:6px; height:6px; border-radius:50%;
  background: var(--electric);
  transform: translateX(-50%);
  box-shadow: 0 0 12px var(--electric);
  animation: tagDot 2s ease-in-out infinite;
}
@keyframes tagDot{ 0%,100%{opacity:1} 50%{opacity:.4} }

.nav .nav-icon{
  width:34px; height:34px; padding:0;
  display:grid; place-items:center;
  font-size:14px; color: var(--muted);
  border:1px solid var(--line); background: var(--glass);
  border-radius:50%;
  transition: color .3s, border-color .3s, transform .3s;
}
.nav .nav-icon:hover{ color: var(--electric); border-color: var(--electric); transform: rotate(30deg) }

/* ============ MOBILE NAV ============ */
.mobile-nav{
  display:none;
  position:fixed; bottom:0; left:0; right:0; z-index:150;
  background: var(--glass-strong);
  border-top:1px solid var(--line);
  backdrop-filter: blur(24px) saturate(1.4);
  -webkit-backdrop-filter: blur(24px) saturate(1.4);
  padding: 8px 8px calc(8px + env(safe-area-inset-bottom));
  justify-content: space-around;
  box-shadow: 0 -8px 32px rgba(0,0,0,.25);
}
.mobile-nav a{
  display:flex; flex-direction:column; align-items:center; gap:3px;
  padding: 7px 6px; border-radius:12px;
  color: var(--muted); font-size:10px; font-weight:600;
  flex:1; min-width:0;
  transition: color .25s, background .25s;
  min-height: 44px; justify-content:center;
}
.mobile-nav a .ico{ font-size:18px; line-height:1 }
.mobile-nav a.active{ color: var(--electric); background: rgba(0,212,255,.1) }
@media (max-width: 768px){
  .nav-wrap{ display:none }
  .mobile-nav{ display:flex }
  body{ padding-bottom: calc(74px + env(safe-area-inset-bottom)) }
  html{ scroll-padding-bottom: calc(74px + env(safe-area-inset-bottom)) }
}

/* ============ BUTTONS ============ */
.btn{
  position:relative;
  display:inline-flex; align-items:center; gap:8px;
  padding: 14px 28px;
  font-size:14px; font-weight:700; letter-spacing:.02em;
  border-radius: 14px;
  transition: transform .25s var(--tr), box-shadow .35s var(--tr);
  overflow:hidden;
  -webkit-tap-highlight-color: transparent;
  min-height: 44px;
}
.btn-primary{
  color:#02030a;
  background: linear-gradient(135deg, var(--electric), var(--blue));
  box-shadow:
    0 8px 24px var(--glow-electric),
    0 0 0 0 rgba(0,212,255,.4),
    inset 0 1px 0 rgba(255,255,255,.4);
  animation: btnPulse 3s ease-in-out infinite;
}
.btn-primary:hover{
  transform: translateY(-2px);
  box-shadow:
    0 14px 36px var(--glow-electric),
    inset 0 1px 0 rgba(255,255,255,.5);
}
.btn-primary::before{
  content:''; position:absolute; inset:0;
  background: linear-gradient(120deg, transparent 30%, rgba(255,255,255,.4) 50%, transparent 70%);
  transform: translateX(-100%);
  transition: transform .7s ease;
}
.btn-primary:hover::before{ transform: translateX(100%) }
@keyframes btnPulse{
  0%,100%{ box-shadow: 0 8px 24px var(--glow-electric), 0 0 0 0 rgba(0,212,255,.5), inset 0 1px 0 rgba(255,255,255,.4) }
  50%{ box-shadow: 0 8px 24px var(--glow-electric), 0 0 0 12px rgba(0,212,255,0), inset 0 1px 0 rgba(255,255,255,.4) }
}
.btn-ghost{
  color: var(--ink); background: var(--glass);
  border:1px solid var(--line-strong);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
}
.btn-ghost:hover{
  border-color: var(--electric); background: var(--glass-strong);
  transform: translateY(-2px);
  box-shadow: 0 10px 30px var(--glow-violet);
}
.btn:active{ transform: scale(.97) }
@media (pointer:coarse){
  .btn-primary{ animation:none; box-shadow: 0 8px 24px var(--glow-electric) }
  .btn-primary::before{ display:none }
}

/* ============ HERO ============ */
.hero{
  position:relative; min-height:100vh;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  padding: 110px 20px 80px;
  overflow:hidden; isolation:isolate;
}
/* Perspective grid floor */
.hero::before{
  content:''; position:absolute; inset:0;
  background-image:
    linear-gradient(var(--line) 1px, transparent 1px),
    linear-gradient(90deg, var(--line) 1px, transparent 1px);
  background-size: 80px 80px;
  transform: perspective(500px) rotateX(60deg);
  transform-origin: center bottom;
  opacity:.3;
  mask-image: linear-gradient(to top, #000 0%, transparent 60%);
  -webkit-mask-image: linear-gradient(to top, #000 0%, transparent 60%);
  pointer-events:none; z-index:0;
}
.hero-bg-name{
  position:absolute; top:50%; left:50%;
  transform: translate(-50%,-50%);
  font-family: var(--font-display);
  font-size: clamp(8rem, 32vw, 24rem);
  font-weight:900; letter-spacing:-.04em; line-height:1;
  color:transparent;
  -webkit-text-stroke: 1px var(--line-strong);
  opacity:.3; pointer-events:none; user-select:none;
  z-index:0; white-space:nowrap; direction:ltr;
}
[data-theme="light"] .hero-bg-name{ opacity:.12 }

.hero-portal{
  position:absolute; top:50%; left:50%;
  transform: translate(-50%,-50%);
  width: clamp(320px, 55vw, 720px);
  height: clamp(320px, 55vw, 720px);
  z-index:0; pointer-events:none;
  animation: portalRot 40s linear infinite;
}
.hero-portal .ring{
  position:absolute; top:50%; left:50%;
  transform: translate(-50%,-50%);
  border-radius:50%; border:1px solid transparent;
  border-top-color: var(--electric);
  border-right-color: var(--violet);
}
.hero-portal .ring-1{ width:100%; height:100%; animation: spin 20s linear infinite; opacity:.5 }
.hero-portal .ring-2{ width:76%; height:76%; animation: spin 14s linear infinite reverse; border-top-color: var(--violet); border-right-color: var(--blue); opacity:.4 }
.hero-portal .ring-3{ width:52%; height:52%; animation: spin 10s linear infinite; border-top-color: var(--blue); border-right-color: var(--electric); opacity:.35 }
.hero-portal::before{
  content:''; position:absolute; inset:0; border-radius:50%;
  box-shadow: 0 0 80px var(--glow-electric), inset 0 0 80px var(--glow-electric);
  opacity:.18;
  animation: portalPulse 4s ease-in-out infinite;
}
@keyframes portalRot{ to{ transform: translate(-50%,-50%) rotate(360deg) } }
@keyframes portalPulse{
  0%,100%{ opacity:.18; transform: scale(1) }
  50%{ opacity:.32; transform: scale(1.04) }
}
@keyframes spin{ to{ transform: translate(-50%,-50%) rotate(360deg) } }

.float-obj{
  position:absolute; border-radius:20px;
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  border:1px solid var(--line-strong);
  pointer-events:none; z-index:1; opacity:.55;
}
.float-1{ top:15%; left:10%; width:90px; height:120px; background: linear-gradient(135deg, rgba(0,212,255,.2), rgba(139,92,246,.15)); animation: floatA 12s ease-in-out infinite; transform: rotate(-12deg) }
.float-2{ top:25%; right:12%; width:70px; height:70px; background: linear-gradient(135deg, rgba(59,130,246,.25), rgba(0,212,255,.1)); animation: floatB 14s ease-in-out infinite; border-radius:50% }
.float-3{ bottom:18%; left:15%; width:60px; height:60px; background: linear-gradient(135deg, rgba(139,92,246,.25), rgba(0,212,255,.1)); animation: floatC 16s ease-in-out infinite; border-radius:50% }
.float-4{ bottom:25%; right:10%; width:100px; height:80px; background: linear-gradient(135deg, rgba(0,212,255,.15), rgba(59,130,246,.2)); animation: floatA 18s ease-in-out infinite reverse; transform: rotate(8deg) }
@keyframes floatA{ 0%,100%{ transform: translate(0,0) rotate(-12deg) } 50%{ transform: translate(20px,-30px) rotate(-8deg) } }
@keyframes floatB{ 0%,100%{ transform: translate(0,0) } 50%{ transform: translate(-25px,20px) } }
@keyframes floatC{ 0%,100%{ transform: translate(0,0) } 50%{ transform: translate(25px,-25px) } }

/* ============ HERO CONTENT ============ */
.hero-content{
  position:relative; z-index:2;
  display:flex; flex-direction:column; align-items:center;
  text-align:center; gap:16px; max-width:900px;
}
.hero-tag{
  display:inline-flex; align-items:center; gap:10px;
  padding: 7px 16px;
  font-family: var(--font-mono);
  font-size:11.5px; font-weight:600;
  letter-spacing:.12em; text-transform:uppercase;
  color: var(--muted);
  background: var(--glass);
  border:1px solid var(--line); border-radius:999px;
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
  opacity:0;
  animation: heroFade .7s .1s var(--tr) forwards;
}
.hero-tag .dot{
  width:6px; height:6px; border-radius:50%;
  background: var(--electric);
  box-shadow: 0 0 12px var(--electric);
  animation: tagDot 2s ease-in-out infinite;
}

/* ============ CHROME A SCULPTURE ============ */
.hero-logo-wrap{
  position:relative;
  display: inline-flex; align-items:center; justify-content:center;
  opacity:0;
  animation: heroLogoIn 1.1s .25s var(--tr) forwards;
}
@keyframes heroLogoIn{
  0%{ opacity:0; transform: translateY(30px) scale(.85); filter: blur(14px) }
  60%{ opacity:1; transform: translateY(0) scale(1.04); filter: blur(0) }
  100%{ opacity:1; transform: translateY(0) scale(1); filter: blur(0) }
}
.hero-a{
  display:block;
  font-family: var(--font-display);
  font-size: clamp(8rem, 22vw, 14rem);
  font-weight:900; line-height:.85;
  letter-spacing:-.05em;
  background: linear-gradient(
    180deg,
    #ffffff 0%,
    #e8ecf5 18%,
    #c0c9dc 32%,
    #8b93a8 46%,
    #f0f4ff 56%,
    #9ba4b8 70%,
    #5a6376 84%,
    #00d4ff 100%
  );
  background-size: 100% 220%;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  animation: chromeShift 6s ease-in-out infinite;
  filter: drop-shadow(0 20px 60px rgba(0,212,255,.4))
          drop-shadow(0 4px 16px rgba(0,0,0,.5));
  text-align:center;
  margin: 0;
}
[data-theme="light"] .hero-a{
  background: linear-gradient(
    180deg,
    #1a1f2e 0%,
    #2d3548 18%,
    #5a6376 32%,
    #8b93a8 46%,
    #c0c9dc 56%,
    #8b93a8 70%,
    #2d3548 84%,
    #0077aa 100%
  );
  background-size: 100% 220%;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  filter: drop-shadow(0 10px 30px rgba(59,130,246,.3))
          drop-shadow(0 2px 8px rgba(0,0,0,.15));
}
@keyframes chromeShift{
  0%,100%{ background-position: 50% 0% }
  50%{ background-position: 50% 100% }
}

/* ============ HERO NAME ============ */
.hero-name{
  font-family: var(--font-body);
  font-size: clamp(1.5rem, 4vw, 2.4rem);
  font-weight:800;
  letter-spacing:-.01em;
  color: var(--ink);
  line-height:1.2;
  opacity:0;
  animation: heroFade .8s .75s var(--tr) forwards;
  margin: 0;
  text-shadow: 0 0 40px var(--glow-electric);
}
.hero-role{
  font-family: var(--font-mono);
  font-size: clamp(.85rem, 1.6vw, 1rem);
  color: var(--electric);
  font-weight:600; letter-spacing:.04em;
  opacity:0;
  animation: heroFade .8s .95s var(--tr) forwards;
}
.hero-role .cursor{
  display:inline-block; width:2px; height:1em;
  background: var(--electric);
  margin-inline-start:4px; vertical-align:middle;
  animation: blink 1s steps(1) infinite;
  box-shadow: 0 0 10px var(--electric);
}
@keyframes blink{ 0%,50%{opacity:1} 51%,100%{opacity:0} }
.hero-desc{
  max-width:620px;
  font-size: clamp(.95rem, 1.3vw, 1.05rem);
  color: var(--muted); line-height:2;
  opacity:0;
  animation: heroFade .8s 1.15s var(--tr) forwards;
}
.hero-cta{
  display:flex; gap:12px; flex-wrap:wrap; justify-content:center;
  margin-top:8px;
  opacity:0;
  animation: heroFade .8s 1.35s var(--tr) forwards;
}
@keyframes heroFade{
  from{ opacity:0; transform: translateY(16px) }
  to{ opacity:1; transform: none }
}
.hero-scroll{
  position:absolute; bottom:24px; left:50%; transform:translateX(-50%);
  display:flex; flex-direction:column; align-items:center; gap:8px;
  font-size:11px; color: var(--muted);
  font-family: var(--font-mono);
  letter-spacing:.14em; text-transform:uppercase;
  opacity:0;
  animation: heroFade .8s 1.8s var(--tr) forwards;
  z-index:2;
}
.hero-scroll::after{
  content:''; width:1px; height:40px;
  background: linear-gradient(180deg, var(--electric), transparent);
  animation: scrollLine 2s ease-in-out infinite;
}
@keyframes scrollLine{
  0%,100%{ transform: scaleY(.3); opacity:.3 }
  50%{ transform: scaleY(1); opacity:1 }
}

/* ============ SECTION ============ */
.section{
  position:relative; max-width:1200px;
  margin:0 auto; padding:110px 24px;
}
@media (max-width:640px){ .section{ padding:70px 16px } }
.section-head{ margin-bottom:56px; max-width:640px }
.section-tag{
  display:inline-flex; align-items:center; gap:8px;
  font-family: var(--font-mono);
  font-size:11px; font-weight:700;
  letter-spacing:.16em; text-transform:uppercase;
  color: var(--electric);
  padding: 5px 12px;
  background: var(--glass);
  border:1px solid var(--line); border-radius:999px;
  margin-bottom:16px;
}
.section-tag::before{
  content:''; width:5px; height:5px; border-radius:50%;
  background: var(--electric);
  box-shadow: 0 0 10px var(--electric);
}
.section-title{
  font-family: var(--font-display);
  font-size: clamp(2rem, 5vw, 3.4rem);
  font-weight:900; line-height:1.1;
  letter-spacing:-.01em;
  margin-bottom:10px; overflow:hidden;
}
.section-title .reveal-line{
  display:block;
  transform: translateY(100%);
  transition: transform .8s var(--tr);
}
.section-title.in .reveal-line{ transform: translateY(0) }
.section-title .accent{
  background: linear-gradient(135deg, var(--electric), var(--violet));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.section-sub{ color: var(--muted); font-size:1.02rem; max-width:520px }

/* ============ REVEAL ============ */
.reveal{
  opacity:0; transform: translateY(28px);
  transition: opacity .8s var(--tr), transform .8s var(--tr);
}
.reveal.in{ opacity:1; transform:none }
@media (prefers-reduced-motion: reduce){
  .reveal{ opacity:1; transform:none; transition:none }
  .hero-tag,.hero-logo-wrap,.hero-a,.hero-name,.hero-role,.hero-desc,.hero-cta,.hero-scroll{
    opacity:1; animation:none
  }
  .hero-a{ animation:none }
}

/* ============ ABOUT ============ */
.about-grid{
  display:grid; grid-template-columns: 1.4fr 1fr;
  gap:28px; align-items:start;
}
@media (max-width:860px){ .about-grid{ grid-template-columns:1fr } }
.glass-card{
  position:relative; background: var(--glass);
  border:1px solid var(--line); border-radius:22px;
  padding: 30px;
  backdrop-filter: blur(20px) saturate(1.3);
  -webkit-backdrop-filter: blur(20px) saturate(1.3);
  box-shadow:
    0 20px 60px rgba(0,0,0,.35),
    inset 0 1px 0 rgba(255,255,255,.06);
  transition: border-color .4s, box-shadow .4s, transform .4s var(--tr);
  overflow:hidden;
}
.glass-card::before{
  content:''; position:absolute; inset:0; border-radius:inherit;
  background: radial-gradient(circle at var(--cx,50%) var(--cy,50%),
    rgba(0,212,255,.08), transparent 40%);
  opacity:0; transition: opacity .5s; pointer-events:none;
}
.glass-card:hover::before{ opacity:1 }
.glass-card:hover{
  border-color: var(--line-strong);
  box-shadow:
    0 30px 90px rgba(0,0,0,.5),
    0 0 0 1px var(--glow-electric),
    inset 0 1px 0 rgba(255,255,255,.08);
}
@media (pointer:coarse){
  .glass-card{ backdrop-filter:none; -webkit-backdrop-filter:none; background: var(--bg-2) }
}
.about-bio{ font-size:1.02rem; line-height:2.1 }
.about-bio b{ color: var(--electric) }
.stats{ display:grid; grid-template-columns:1fr 1fr; gap:14px }
.stat{
  position:relative; padding:20px 18px;
  background: var(--glass); border:1px solid var(--line);
  border-radius:16px; text-align:center;
  transition: border-color .35s, transform .35s var(--tr), box-shadow .35s;
  overflow:hidden;
}
.stat::before{
  content:''; position:absolute; top:0; left:0; right:0; height:2px;
  background: linear-gradient(90deg, var(--electric), var(--violet));
  transform: scaleX(0); transform-origin:left;
  transition: transform .5s var(--tr);
}
.stat:hover::before{ transform: scaleX(1) }
.stat:hover{
  border-color: var(--line-strong);
  transform: translateY(-3px);
  box-shadow: 0 14px 40px var(--glow-violet);
}
.stat-num{
  font-family: var(--font-display);
  font-size:2.2rem; font-weight:900; line-height:1;
  background: linear-gradient(135deg, var(--electric), var(--violet));
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.stat-label{
  font-size:.8rem; color: var(--muted); margin-top:6px;
  letter-spacing:.03em;
}

/* ============ SKILLS ============ */
.skills-grid{
  display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap:18px;
}
.skill{
  position:relative; padding:24px 16px 20px;
  background: var(--glass); border:1px solid var(--line);
  border-radius:20px; text-align:center;
  transition: transform .4s var(--tr), border-color .35s, box-shadow .35s;
  overflow:hidden;
}
.skill:hover{
  transform: translateY(-6px);
  border-color: var(--line-strong);
  box-shadow: 0 20px 50px var(--glow-violet);
}
.skill-ring{
  position:relative; width:96px; height:96px;
  margin:0 auto 14px;
}
.skill-ring svg{ width:100%; height:100%; transform: rotate(-90deg) }
.skill-ring .track{ fill:none; stroke: var(--line); stroke-width:6 }
.skill-ring .fill{
  fill:none; stroke: url(#skillGrad); stroke-width:6; stroke-linecap:round;
  transition: stroke-dashoffset 1.4s var(--tr);
  filter: drop-shadow(0 0 6px var(--electric));
}
.skill-pct{
  position:absolute; inset:0; display:grid; place-items:center;
  font-family: var(--font-mono);
  font-weight:800; font-size:1.15rem;
  color: var(--electric);
}
.skill-name{ font-weight:700; font-size:.92rem; color: var(--ink) }

/* ============ BENTO ============ */
.filters{ display:flex; gap:8px; flex-wrap:wrap; margin-bottom:32px }
.filter-btn{
  padding: 8px 16px;
  font-size:12.5px; font-weight:600;
  color: var(--muted);
  background: var(--glass);
  border:1px solid var(--line); border-radius:999px;
  transition: color .3s, background .3s, border-color .3s;
  min-height: 44px; padding-inline: 18px;
}
.filter-btn:hover{ color: var(--ink); border-color: var(--line-strong) }
.filter-btn.active{
  color:#02030a;
  background: linear-gradient(135deg, var(--electric), var(--blue));
  border-color: transparent;
  box-shadow: 0 4px 16px var(--glow-electric);
}
.bento{
  display:grid; grid-template-columns: repeat(4, 1fr);
  grid-auto-rows: 180px; gap:18px;
}
@media (max-width:980px){
  .bento{ grid-template-columns: repeat(2, 1fr); grid-auto-rows: 170px }
}
@media (max-width:560px){
  .bento{ grid-template-columns: 1fr; grid-auto-rows: 200px; gap:14px }
}

.project{
  position:relative; overflow:hidden;
  border-radius:22px;
  border:1px solid var(--line);
  background: var(--bg-2);
  cursor:pointer;
  transition: transform .5s var(--tr), border-color .4s, box-shadow .5s;
  display:flex; flex-direction:column;
}
.project:hover{
  transform: translateY(-4px);
  border-color: var(--line-strong);
  box-shadow: 0 30px 80px rgba(0,0,0,.55), 0 0 0 1px var(--glow-electric);
}
.project.lg{ grid-column: span 2; grid-row: span 2 }
.project.md{ grid-column: span 2; grid-row: span 1 }
.project.sm{ grid-column: span 1; grid-row: span 1 }
@media (max-width:980px){
  .project.lg{ grid-column: span 2; grid-row: span 2 }
  .project.md{ grid-column: span 2; grid-row: span 1 }
  .project.sm{ grid-column: span 1; grid-row: span 1 }
}
@media (max-width:560px){
  .project.lg,.project.md,.project.sm{ grid-column: span 1; grid-row: span 1 }
}
.project.featured::before{
  content:''; position:absolute; inset:-1px; border-radius:inherit;
  background: conic-gradient(from var(--angle,0deg),
    transparent 0%, var(--electric) 20%, var(--violet) 40%, transparent 60%, var(--electric) 80%, transparent 100%);
  z-index:0;
  animation: borderSpin 6s linear infinite;
  opacity: 0;
  transition: opacity .4s;
  pointer-events: none;
}
.project.featured:hover::before{ opacity:1 }
@keyframes borderSpin{ to{ --angle: 360deg } }
.project.featured > *{ position:relative; z-index:1; border-radius:21px; overflow:hidden }
.project.featured > .project-body{ background: transparent }

.project-cover{
  position:absolute; inset:0; overflow:hidden;
  transition: transform .8s var(--tr);
}
.project:hover .project-cover{ transform: scale(1.06) }
.project-cover::before{
  content:''; position:absolute; inset:0;
  background: radial-gradient(circle at 30% 30%, rgba(255,255,255,.15), transparent 50%);
  z-index:1; opacity:0; transition: opacity .4s;
}
.project:hover .project-cover::before{ opacity:1 }
.project-cover::after{
  content:''; position:absolute; inset:0;
  background: linear-gradient(180deg, transparent 40%, rgba(2,3,10,.95) 100%);
  z-index:2;
}
[data-theme="light"] .project-cover::after{
  background: linear-gradient(180deg, transparent 40%, rgba(10,14,26,.85) 100%);
}
.cover-shop{ background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 50%, #8b5cf6 100%) }
.cover-dash{ background: linear-gradient(135deg, #0891b2 0%, #00d4ff 50%, #3b82f6 100%) }
.cover-bot{ background: linear-gradient(135deg, #7c3aed 0%, #8b5cf6 50%, #00d4ff 100%) }
.cover-blog{ background: linear-gradient(135deg, #be185d 0%, #ec4899 50%, #8b5cf6 100%) }
.cover-tool{ background: linear-gradient(135deg, #0e7490 0%, #0891b2 50%, #3b82f6 100%) }

.project-cover .pattern{
  position:absolute; inset:0;
  background-size: 100% 100%;
  background-position: center;
  background-repeat: no-repeat;
  z-index:0; opacity:.9;
}
.project-icon-emoji{
  position:absolute; top:50%; left:50%;
  transform: translate(-50%,-50%);
  font-size: 5rem;
  filter: drop-shadow(0 8px 24px rgba(0,0,0,.5));
  z-index:1; pointer-events:none;
  opacity: .85;
}
.project.lg .project-icon-emoji{ font-size: 7rem }

.project-body{
  position:relative; z-index:3;
  margin-top:auto; padding: 20px 22px 22px;
  color:#fff;
  display:flex; flex-direction:column; gap:8px;
}
.project-badge{
  align-self:flex-start;
  padding: 4px 10px;
  font-size:10px; font-weight:800;
  letter-spacing:.12em; text-transform:uppercase;
  color:#02030a;
  background: linear-gradient(135deg, var(--electric), var(--blue));
  border-radius:999px;
  box-shadow: 0 4px 14px var(--glow-electric);
}
.project-name{
  font-family: var(--font-display);
  font-size:1.15rem; font-weight:800;
  color:#fff;
  text-shadow: 0 2px 12px rgba(0,0,0,.6);
}
.project.lg .project-name{ font-size:1.6rem }
.project-desc{
  font-size:.86rem; line-height:1.7;
  color: rgba(255,255,255,.85);
  text-shadow: 0 1px 8px rgba(0,0,0,.6);
  max-width: 340px;
}
.project-tags{
  display:flex; gap:6px; flex-wrap:wrap;
  margin-top:4px;
  opacity:0; max-height:0;
  transition: opacity .4s, max-height .4s var(--tr);
  overflow:hidden;
}
.project:hover .project-tags{ opacity:1; max-height:80px }
.tag{
  font-family: var(--font-mono);
  font-size:10.5px; font-weight:600;
  padding: 3px 9px;
  color:#fff;
  background: rgba(255,255,255,.12);
  border:1px solid rgba(255,255,255,.2);
  border-radius:999px;
  backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
}
@media (pointer:coarse){
  .project-tags{ opacity:1; max-height:80px }
  .project-arrow{ opacity:1; transform: none }
}
.project-arrow{
  position:absolute; top:16px; inset-inline-end:16px;
  width:34px; height:34px;
  display:grid; place-items:center;
  background: rgba(255,255,255,.15);
  border:1px solid rgba(255,255,255,.25);
  border-radius:50%; color:#fff;
  backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);
  z-index:4; opacity:0;
  transform: translate(-4px, 4px) rotate(-45deg);
  transition: opacity .35s, transform .35s var(--tr);
  font-size:14px;
}
.project:hover .project-arrow{ opacity:1; transform: translate(0,0) rotate(0) }

/* ============ EXPERIENCE ============ */
.timeline{ position:relative; padding-inline-start:40px }
.timeline::before{
  content:''; position:absolute;
  inset-inline-start:12px; top:0; bottom:0; width:2px;
  background: linear-gradient(180deg, var(--electric), var(--violet), transparent);
  opacity:.4;
}
.timeline-item{
  position:relative; margin-bottom:20px;
  padding:24px 26px;
  background: var(--glass); border:1px solid var(--line);
  border-radius:18px;
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  transition: border-color .35s, transform .35s var(--tr), box-shadow .35s;
}
.timeline-item:hover{
  border-color: var(--line-strong);
  transform: translateX(4px);
  box-shadow: 0 16px 50px var(--glow-violet);
}
[dir="rtl"] .timeline-item:hover{ transform: translateX(-4px) }
.timeline-item::before{
  content:''; position:absolute;
  inset-inline-start:-34px; top:26px;
  width:14px; height:14px; border-radius:50%;
  background: var(--bg-0);
  border:2px solid var(--electric);
  box-shadow: 0 0 16px var(--electric), 0 0 0 4px var(--bg-0);
  z-index:1;
}
.timeline-item h3{ font-size:1.05rem; font-weight:800; margin-bottom:4px }
.timeline-meta{
  font-family: var(--font-mono);
  font-size:11.5px; color: var(--electric);
  font-weight:600; letter-spacing:.04em;
  margin-bottom:10px;
}
.timeline-item p{ color: var(--muted); font-size:.92rem; line-height:1.9 }

/* ============ CONTACT ============ */
.contact-grid{
  display:grid; grid-template-columns: 1fr 1.3fr; gap:24px;
}
@media (max-width:860px){ .contact-grid{ grid-template-columns:1fr } }
.contact-info{ display:flex; flex-direction:column; gap:12px }
.contact-link{
  display:flex; align-items:center; gap:14px;
  padding:18px 22px;
  background: var(--glass); border:1px solid var(--line);
  border-radius:16px;
  backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px);
  transition: border-color .35s, transform .35s var(--tr), box-shadow .35s;
  cursor:pointer; text-align:start; width:100%;
  min-height: 44px;
}
.contact-link:hover{
  border-color: var(--electric);
  transform: translateY(-2px);
  box-shadow: 0 14px 40px var(--glow-electric);
}
.contact-link .ico{
  width:42px; height:42px;
  display:grid; place-items:center;
  font-size:18px;
  background: linear-gradient(135deg, var(--blue), var(--violet));
  border-radius:12px; flex-shrink:0;
  box-shadow: 0 6px 20px var(--glow-violet);
}
.contact-link .label{
  font-size:10.5px; font-weight:700;
  letter-spacing:.1em; text-transform:uppercase;
  color: var(--muted); margin-bottom:2px;
}
.contact-link .value{
  font-size:13.5px; font-weight:600;
  color: var(--ink); word-break:break-all;
}
.contact-form{
  display:flex; flex-direction:column; gap:18px;
  padding:30px;
}
.field{ position:relative }
.field input,
.field textarea{
  width:100%;
  padding: 18px 14px 6px;
  background: var(--bg-3);
  border:1px solid var(--line); border-radius:12px;
  color: var(--ink);
  font-family: inherit; font-size:14px;
  resize:none;
  transition: border-color .3s, box-shadow .3s;
}
.field textarea{ min-height:110px }
.field input:focus,
.field textarea:focus{
  outline:none; border-color: var(--electric);
  box-shadow: 0 0 0 3px rgba(0,212,255,.15);
}
.field label{
  position:absolute; inset-inline-start:14px; top:14px;
  font-size:14px; color: var(--muted);
  pointer-events:none;
  transition: all .25s var(--tr);
}
.field input:focus + label,
.field input:not(:placeholder-shown) + label,
.field textarea:focus + label,
.field textarea:not(:placeholder-shown) + label{
  top:6px; font-size:10.5px;
  color: var(--electric);
  font-weight:700; letter-spacing:.06em; text-transform:uppercase;
}
.form-msg{
  font-size:13.5px; text-align:center;
  min-height:20px; font-weight:600;
}
.form-msg.ok{ color:#10b981 }
.form-msg.err{ color:#ef4444 }

/* ============ MODAL ============ */
.modal{
  border:none; padding:0; background:transparent;
  max-width:880px; width:92vw; max-height:90vh;
  color: var(--ink);
}
.modal::backdrop{
  background: rgba(2,3,10,.85);
  backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px);
}
.modal-inner{
  background: var(--bg-2);
  border:1px solid var(--line-strong);
  border-radius:22px;
  overflow:hidden;
  display:flex; flex-direction:column;
  max-height: 90vh;
  box-shadow: 0 40px 120px rgba(0,0,0,.7), 0 0 0 1px var(--glow-electric);
}
.modal-cover{
  position:relative; height:240px;
  display:grid; place-items:center;
  font-size:96px; overflow:hidden;
  flex-shrink:0;
}
@media (max-width:640px){ .modal-cover{ height:170px; font-size:64px } }
.modal-cover::after{
  content:''; position:absolute; inset:0;
  background: linear-gradient(180deg, transparent 50%, var(--bg-2) 100%);
}
.modal-cover .emoji{
  position:relative; z-index:1;
  filter: drop-shadow(0 8px 24px rgba(0,0,0,.4));
}
.modal-close{
  position:absolute;
  top:14px; inset-inline-end:14px;
  width:38px; height:38px;
  display:grid; place-items:center;
  background: rgba(0,0,0,.5);
  border:1px solid rgba(255,255,255,.15);
  border-radius:50%;
  color:#fff; font-size:16px;
  z-index:2;
  transition: background .3s, transform .3s;
  min-height: 44px; min-width: 44px;
}
.modal-close:hover{ background:#ef4444; transform: rotate(90deg) }
.modal-body{
  padding: 28px 30px 30px;
  overflow-y: auto;
  display:flex; flex-direction:column; gap:14px;
}
@media (max-width:640px){ .modal-body{ padding:20px } }
.modal-body h2{
  font-family: var(--font-display);
  font-size:1.7rem; font-weight:800;
}
.modal-body p{ color: var(--muted); line-height:2 }
.modal-body .tags{ display:flex; gap:8px; flex-wrap:wrap; margin-top:4px }
.modal-body .tag{
  color: var(--electric);
  background: rgba(0,212,255,.1);
  border-color: rgba(0,212,255,.25);
}
.modal-links{ display:flex; gap:10px; flex-wrap:wrap; margin-top:12px }

/* Mobile: full-screen modal */
@media (max-width:640px){
  .modal{
    width:100vw; height:100vh;
    max-width:100vw; max-height:100vh;
    inset:0; margin:0; border-radius:0;
  }
  .modal-inner{ border-radius:0; height:100vh; max-height:100vh }
  .modal-close{
    position:fixed; top:14px; inset-inline-end:14px;
    background: rgba(0,0,0,.7);
  }
}

/* ============ TOAST ============ */
.toasts{
  position:fixed;
  bottom:24px; inset-inline-end:24px;
  z-index:400;
  display:flex; flex-direction:column; gap:10px;
  pointer-events:none;
}
.toast{
  padding: 12px 20px;
  background: var(--bg-2);
  border:1px solid var(--line-strong);
  border-inline-start: 3px solid var(--electric);
  border-radius:12px;
  font-size:13.5px; font-weight:600;
  color: var(--ink);
  box-shadow: 0 12px 40px rgba(0,0,0,.4);
  pointer-events:auto;
  animation: toastIn .35s var(--tr);
  max-width:340px;
}
.toast.ok{ border-inline-start-color:#10b981 }
.toast.err{ border-inline-start-color:#ef4444 }
@keyframes toastIn{
  from{ opacity:0; transform: translateX(40px) }
  to{ opacity:1; transform:none }
}
@media (max-width:640px){
  .toasts{ bottom:88px; inset-inline:12px }
  .toast{ max-width:100% }
}

/* ============ FOOTER ============ */
footer{
  position:relative;
  padding: 60px 20px 40px;
  text-align:center;
  border-top:1px solid var(--line);
  margin-top:40px;
  overflow:hidden;
}
.footer-big{
  font-family: var(--font-display);
  font-size: clamp(3rem, 16vw, 11rem);
  font-weight:900; line-height:.85;
  letter-spacing:-.04em;
  color: transparent;
  -webkit-text-stroke: 1px var(--line-strong);
  opacity:.35; margin-bottom:16px;
  user-select:none; pointer-events:none;
  direction:ltr;
}
.footer-text{
  position:relative; z-index:1;
  font-size:.88rem; color: var(--muted);
}

/* ============ BACK TO TOP ============ */
.to-top{
  position:fixed;
  bottom:24px; inset-inline-start:24px;
  width:46px; height:46px;
  display:grid; place-items:center;
  background: linear-gradient(135deg, var(--electric), var(--violet));
  color:#fff; border-radius:50%;
  font-size:18px;
  z-index:140;
  opacity:0; visibility:hidden;
  transform: translateY(20px);
  transition: opacity .35s, visibility .35s, transform .35s var(--tr), box-shadow .35s;
  box-shadow: 0 10px 30px var(--glow-electric);
  min-height: 44px; min-width: 44px;
}
.to-top.show{ opacity:1; visibility:visible; transform: translateY(0) }
.to-top:hover{ transform: translateY(-3px); box-shadow: 0 14px 40px var(--glow-electric) }
@media (max-width:768px){
  .to-top{ bottom:86px; inset-inline-start:12px; width:42px; height:42px }
}

/* ============ MARQUEE ============ */
.marquee{
  position:relative; overflow:hidden;
  padding: 16px 0;
  border-block: 1px solid var(--line);
  background: linear-gradient(90deg, transparent, var(--glass), transparent);
  margin: 40px 0;
}
.marquee::before, .marquee::after{
  content:''; position:absolute; top:0; bottom:0; width:60px;
  z-index:2; pointer-events:none;
}
.marquee::before{ left:0; background: linear-gradient(90deg, var(--bg-0), transparent) }
.marquee::after{ right:0; background: linear-gradient(-90deg, var(--bg-0), transparent) }
.marquee-inner{
  display:flex; white-space:nowrap;
  animation: marquee 40s linear infinite;
  font-family: var(--font-mono);
  font-size:13px; direction:ltr;
  will-change: transform;
}
.marquee:hover .marquee-inner{ animation-play-state: paused }
.marquee-inner span{
  padding: 0 26px;
  display:inline-flex; align-items:center; gap:10px;
  color: var(--muted); font-weight:600;
}
.marquee-inner span b{ color: var(--electric); font-weight:800 }
.marquee-inner span::after{
  content:'◆'; color: var(--violet);
  margin-inline-start:26px; opacity:.5; font-size:9px;
}
@keyframes marquee{
  from{ transform: translateX(0) }
  to{ transform: translateX(-50%) }
}
@media (pointer:coarse){ .marquee-inner{ animation-duration: 70s } }

/* ============ NOT FOUND ============ */
.nf{
  min-height:100vh;
  display:flex; flex-direction:column;
  align-items:center; justify-content:center;
  text-align:center; padding:40px 20px; gap:16px;
  position:relative;
}
.nf-code{
  font-family: var(--font-display);
  font-size: clamp(6rem, 22vw, 14rem);
  font-weight:900; line-height:1;
  background: linear-gradient(135deg, var(--electric), var(--violet));
  -webkit-background-clip: text; background-clip: text; color:transparent;
  filter: drop-shadow(0 0 40px var(--glow-electric));
}
.nf h1{ font-size: clamp(1.3rem, 3.5vw, 1.8rem); font-weight:800 }
.nf p{ color: var(--muted); max-width:420px }

/* ============ MOBILE PERFORMANCE GUARD ============ */
@media (max-width:768px),(pointer:coarse){
  .hero-portal{ width: 260px; height: 260px; animation:none }
  .hero-portal .ring-2, .hero-portal .ring-3{ display:none }
  .hero-portal .ring-1{ animation-duration: 30s }
  .hero-portal::before{ animation:none; opacity:.2 }
  .float-1, .float-3{ display:none }
  .float-2, .float-4{ opacity:.3; animation:none }
  .hero-bg-name{ font-size: clamp(6rem, 40vw, 10rem); opacity:.1 }
  .hero::before{ display:none }
  .hero-a{ animation: none; filter: drop-shadow(0 10px 30px rgba(0,212,255,.35)) }
  .hero-name{ text-shadow: none }
  .bg-aurora{ animation:none; filter: blur(30px); opacity:.25 }
  .project-cover{ transition: none }
  .glass-card{ backdrop-filter:none; -webkit-backdrop-filter:none }
  .timeline-item{ backdrop-filter:none; -webkit-backdrop-filter:none; background: var(--bg-2) }
  .contact-link{ backdrop-filter:none; -webkit-backdrop-filter:none; background: var(--bg-2) }
  .nav{ backdrop-filter: blur(16px); -webkit-backdrop-filter: blur(16px) }
}
@media (max-width:640px){
  .hero{ padding: 90px 16px 60px }
  .section{ padding: 60px 16px }
  .hero-a{ font-size: clamp(6rem, 32vw, 10rem) }
  .skills-grid{ grid-template-columns: repeat(2, 1fr); gap: 12px }
  .skill-ring{ width: 76px; height: 76px }
  .stat-num{ font-size: 1.7rem }
  .glass-card{ padding: 22px }
  .contact-form{ padding: 22px }
  .modal-body{ padding: 20px }
  .section-title{ font-size: clamp(1.7rem, 6vw, 2.4rem) }
  .footer-big{ font-size: clamp(3rem, 20vw, 8rem) }
  .project-icon-emoji{ font-size: 3.5rem }
  .project.lg .project-icon-emoji{ font-size: 4.5rem }
}
@media (prefers-reduced-motion: reduce){
  *,*::before,*::after{
    animation-duration: .01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: .01ms !important;
  }
  .hero-a{ background-position: 50% 30% !important }
  .bg-aurora{ animation: none !important }
  .marquee-inner{ animation: none !important }
}

/* ============ PRINT ============ */
@media print{
  *{ box-shadow:none!important; animation:none!important; transition:none!important }
  body{ background:#fff!important; color:#111!important }
  .backdrop,.scroll-bar,.nav-wrap,.mobile-nav,.to-top,.toasts,.mouse-light,
  .modal,.marquee,.hero-portal,.float-obj,.hero-bg-name,.hero-a{ display:none!important }
  section{ padding: 20px 0 !important }
  .project{ page-break-inside: avoid; border:1px solid #ddd !important }
  .project-cover::after{ display:none !important }
  .project-body{ color:#111 !important }
  .project-name,.project-desc{ color:#111 !important; text-shadow:none !important }
}
"""

# ============================================================ HTML TEMPLATE
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="{{lang}}" dir="{{t.dir}}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#05070f">
<title>{{t.meta_title}}</title>
<meta name="description" content="{{t.meta_desc}}">
<meta name="keywords" content="{{t.meta_keywords}}">
<meta property="og:title" content="{{t.meta_title}}">
<meta property="og:description" content="{{t.meta_desc}}">
<meta property="og:site_name" content="NEXORA STUDIO">
<meta property="og:type" content="website">
<meta name="application-name" content="{{r.name}}">
<meta name="apple-mobile-web-app-title" content="{{r.name}}">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="icon" type="image/svg+xml" href="/favicon.svg" sizes="any">
<link rel="icon" type="image/svg+xml" href="/favicon.svg" sizes="32x32">
<link rel="icon" type="image/svg+xml" href="/favicon.svg" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="/favicon.svg" sizes="180x180">
<link rel="apple-touch-icon" href="/favicon.svg">
<link rel="mask-icon" href="/favicon.svg" color="#00d4ff">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700;800&family=Orbitron:wght@700;800;900&display=swap" rel="stylesheet">
<style>{{ css|safe }}</style>
<noscript><style>.reveal{opacity:1!important;transform:none!important}</style></noscript>
</head>
<body data-theme="dark">

<div class="backdrop" aria-hidden="true">
  <div class="bg-aurora"></div>
</div>
<div class="mouse-light" id="mouseLight" aria-hidden="true"></div>
<div class="scroll-bar" id="scrollBar"></div>

<div class="nav-wrap">
  <nav class="nav" id="nav" aria-label="Main">
    <a href="#hero" class="active">{{t.nav_home}}</a>
    <a href="#about">{{t.nav_about}}</a>
    <a href="#skills">{{t.nav_skills}}</a>
    <a href="#work">{{t.nav_work}}</a>
    <a href="#experience">{{t.nav_exp}}</a>
    <a href="#contact">{{t.nav_contact}}</a>
    <button class="nav-icon" id="themeBtn" aria-label="{{t.theme_toggle}}" title="{{t.theme_toggle}}">◐</button>
    <a href="?lang={{'en' if lang=='fa' else 'fa'}}" class="nav-icon" aria-label="Language" title="Language">{{t.lang_switch}}</a>
  </nav>
</div>

<div class="mobile-nav">
  <a href="#hero" data-sec="hero" class="active"><span class="ico">⌂</span>{{t.nav_home}}</a>
  <a href="#about" data-sec="about"><span class="ico">◈</span>{{t.nav_about}}</a>
  <a href="#skills" data-sec="skills"><span class="ico">◆</span>{{t.nav_skills}}</a>
  <a href="#work" data-sec="work"><span class="ico">◉</span>{{t.nav_work}}</a>
  <a href="#contact" data-sec="contact"><span class="ico">✉</span>{{t.nav_contact}}</a>
</div>

<section class="hero" id="hero">
  <div class="hero-bg-name" aria-hidden="true">{{r.hero_name}}</div>
  <div class="hero-portal" aria-hidden="true">
    <div class="ring ring-1"></div>
    <div class="ring ring-2"></div>
    <div class="ring ring-3"></div>
  </div>
  <div class="float-obj float-1" aria-hidden="true"></div>
  <div class="float-obj float-2" aria-hidden="true"></div>
  <div class="float-obj float-3" aria-hidden="true"></div>
  <div class="float-obj float-4" aria-hidden="true"></div>

  <div class="hero-content">
    <div class="hero-tag">
      <span class="dot"></span>
      <span>{{t.hero_tag}}</span>
    </div>
    <div class="hero-logo-wrap">
      <div class="hero-a" aria-hidden="true">{{r.initial}}</div>
    </div>
    <h1 class="hero-name">{{r.name}}</h1>
    <div class="hero-role">
      <span id="typing"></span><span class="cursor"></span>
    </div>
    <p class="hero-desc">{{t.hero_desc}}</p>
    <div class="hero-cta">
      <a href="#work" class="btn btn-primary">{{t.hero_cta_work}} →</a>
      <a href="#contact" class="btn btn-ghost">{{t.hero_cta_contact}}</a>
    </div>
  </div>
  <div class="hero-scroll" aria-hidden="true">{{t.scroll}}</div>
</section>

<div class="marquee" aria-hidden="true">
  <div class="marquee-inner" id="marquee">
    {% for s in r.skills %}<span><b>{{s.name}}</b>{{s.percent}}%</span>{% endfor %}
  </div>
</div>

<section class="section" id="about">
  <div class="section-head">
    <div class="section-tag">{{t.sec_about_tag}}</div>
    <h2 class="section-title" data-reveal-line>
      <span class="reveal-line">{{t.sec_about_title}} <span class="accent">{{t.sec_about_accent}}</span></span>
    </h2>
    <p class="section-sub">{{t.sec_about_sub}}</p>
  </div>
  <div class="about-grid">
    <div class="glass-card reveal">
      <p class="about-bio">{{r.bio|safe}}</p>
    </div>
    <div class="stats">
      {% for s in r.stats %}
      <div class="stat reveal" style="transition-delay:{{loop.index0 * 80}}ms">
        <div class="stat-num" data-target="{{s.value}}" data-suffix="{{s.suffix}}">0</div>
        <div class="stat-label">{{t[s.label_key]}}</div>
      </div>
      {% endfor %}
    </div>
  </div>
</section>

<section class="section" id="skills">
  <div class="section-head">
    <div class="section-tag">{{t.sec_skills_tag}}</div>
    <h2 class="section-title" data-reveal-line>
      <span class="reveal-line">{{t.sec_skills_title}} <span class="accent">{{t.sec_skills_accent}}</span></span>
    </h2>
    <p class="section-sub">{{t.sec_skills_sub}}</p>
  </div>
  <div class="skills-grid">
    {% for s in r.skills %}
    <div class="skill reveal" data-percent="{{s.percent}}" style="transition-delay:{{loop.index0 * 60}}ms">
      <div class="skill-ring">
        <svg viewBox="0 0 100 100">
          <defs>
            <linearGradient id="skillGrad{{loop.index}}" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="#00d4ff"/>
              <stop offset="100%" stop-color="#8b5cf6"/>
            </linearGradient>
          </defs>
          <circle class="track" cx="50" cy="50" r="42"/>
          <circle class="fill" cx="50" cy="50" r="42"
            stroke="url(#skillGrad{{loop.index}})"
            style="stroke-dasharray:264;stroke-dashoffset:264"/>
        </svg>
        <div class="skill-pct">{{s.percent}}%</div>
      </div>
      <div class="skill-name">{{s.name}}</div>
    </div>
    {% endfor %}
  </div>
</section>

<section class="section" id="work">
  <div class="section-head">
    <div class="section-tag">{{t.sec_work_tag}}</div>
    <h2 class="section-title" data-reveal-line>
      <span class="reveal-line">{{t.sec_work_title}} <span class="accent">{{t.sec_work_accent}}</span></span>
    </h2>
    <p class="section-sub">{{t.sec_work_sub}}</p>
  </div>
  <div class="filters" id="filters">
    <button class="filter-btn active" data-filter="all">{{t.filter_all}}</button>
    <button class="filter-btn" data-filter="web">{{t.filter_web}}</button>
    <button class="filter-btn" data-filter="bot">{{t.filter_bot}}</button>
    <button class="filter-btn" data-filter="tool">{{t.filter_tool}}</button>
  </div>
  <div class="bento" id="bento">
    {% for p in r.projects %}
    <article class="project {{p.size}} {% if p.featured %}featured{% endif %} reveal"
      data-id="{{p.id}}"
      data-cat="{{p.category}}"
      style="transition-delay:{{loop.index0 * 60}}ms"
      tabindex="0" role="button" aria-label="{{p.name}}">
      <div class="project-cover cover-{{p.cover}}">
        <div class="pattern"></div>
      </div>
      <div class="project-icon-emoji" aria-hidden="true">{{p.icon}}</div>
      <div class="project-arrow">↗</div>
      <div class="project-body">
        {% if p.featured %}<span class="project-badge">{{t.featured}}</span>{% endif %}
        <div class="project-name">{{p.name}}</div>
        <div class="project-desc">{{p.short}}</div>
        <div class="project-tags">
          {% for tg in p.tags %}<span class="tag">{{tg}}</span>{% endfor %}
        </div>
      </div>
    </article>
    {% endfor %}
  </div>
</section>

<section class="section" id="experience">
  <div class="section-head">
    <div class="section-tag">{{t.sec_exp_tag}}</div>
    <h2 class="section-title" data-reveal-line>
      <span class="reveal-line">{{t.sec_exp_title}} <span class="accent">{{t.sec_exp_accent}}</span></span>
    </h2>
    <p class="section-sub">{{t.sec_exp_sub}}</p>
  </div>
  <div class="timeline">
    {% for e in r.experience %}
    <div class="timeline-item reveal" style="transition-delay:{{loop.index0 * 80}}ms">
      <h3>{{e.role}}</h3>
      <div class="timeline-meta">{{e.company}} · {{e.date}}</div>
      <p>{{e.desc}}</p>
    </div>
    {% endfor %}
  </div>
</section>

<section class="section" id="contact">
  <div class="section-head">
    <div class="section-tag">{{t.sec_contact_tag}}</div>
    <h2 class="section-title" data-reveal-line>
      <span class="reveal-line">{{t.sec_contact_title}} <span class="accent">{{t.sec_contact_accent}}</span></span>
    </h2>
    <p class="section-sub">{{t.sec_contact_sub}}</p>
  </div>
  <div class="contact-grid">
    <div class="contact-info">
      <button class="contact-link reveal" id="copyEmail" type="button">
        <div class="ico">✉</div>
        <div>
          <div class="label">{{t.copy_email}}</div>
          <div class="value">{{r.contact.email}}</div>
        </div>
      </button>
      <a class="contact-link reveal" href="{{r.contact.telegram}}" target="_blank" rel="noopener">
        <div class="ico">✈</div>
        <div>
          <div class="label">Telegram</div>
          <div class="value">{{r.contact.telegram_label}}</div>
        </div>
      </a>
    </div>
    <form class="contact-form glass-card reveal" id="contactForm" novalidate>
      <div class="field">
        <input type="text" id="nameInput" placeholder=" " required maxlength="120" autocomplete="name">
        <label for="nameInput">{{t.form_name}}</label>
      </div>
      <div class="field">
        <input type="email" id="emailInput" placeholder=" " required maxlength="200" autocomplete="email">
        <label for="emailInput">{{t.form_email}}</label>
      </div>
      <div class="field">
        <textarea id="msgInput" placeholder=" " required maxlength="2000"></textarea>
        <label for="msgInput">{{t.form_message}}</label>
      </div>
      <button type="submit" class="btn btn-primary" id="sendBtn" style="justify-content:center">{{t.btn_send}} →</button>
      <div class="form-msg" id="formMsg" role="status" aria-live="polite"></div>
    </form>
  </div>
</section>

<footer>
  <div class="footer-big" aria-hidden="true">{{r.hero_name}}</div>
  <div class="footer-text">{{t.footer_text}}</div>
</footer>

<button class="to-top" id="toTop" aria-label="Back to top">↑</button>

<dialog class="modal" id="modal" aria-labelledby="modalTitle">
  <div class="modal-inner">
    <div class="modal-cover" id="modalCover">
      <button class="modal-close" id="modalClose" aria-label="{{t.close}}">✕</button>
      <span class="emoji" id="modalEmoji">📦</span>
    </div>
    <div class="modal-body">
      <h2 id="modalTitle"></h2>
      <p id="modalDesc"></p>
      <div class="tags" id="modalTags"></div>
      <div class="modal-links" id="modalLinks"></div>
    </div>
  </div>
</dialog>

<div class="toasts" id="toasts" aria-live="polite"></div>

<script>
window.__DATA__ = {{ r|tojson }};
window.__T__ = {{ t|tojson }};
window.__LANG__ = {{ lang|tojson }};
</script>
<script>{{ js|safe }}</script>
</body>
</html>"""

# ============================================================ NOT FOUND
NOT_FOUND_TEMPLATE = r"""<!DOCTYPE html>
<html lang="{{lang}}" dir="{{t.dir}}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#05070f">
<title>404 | {{t.meta_title}}</title>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;600;700;800;900&family=JetBrains+Mono:wght@400;600;700;800&family=Orbitron:wght@700;800;900&display=swap" rel="stylesheet">
<style>{{ css|safe }}</style>
</head>
<body data-theme="dark">
<div class="backdrop" aria-hidden="true"><div class="bg-aurora"></div></div>
<div class="nf">
  <div class="nf-code">404</div>
  <h1>{{t.notfound_title}}</h1>
  <p>{{t.notfound_desc}}</p>
  <a class="btn btn-primary" href="/?lang={{lang}}">{{t.notfound_back}} →</a>
</div>
</body>
</html>"""

# ============================================================ JS
MAIN_JS = r"""
(function(){
'use strict';
var D = window.__DATA__ || {};
var T = window.__T__ || {};
var LANG = window.__LANG__ || 'fa';
var IS_TOUCH = matchMedia('(pointer:coarse)').matches;
var REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

function esc(s){
  return String(s == null ? '' : s)
    .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

/* ---------- TOAST ---------- */
var toasts = document.getElementById('toasts');
function toast(msg, kind){
  if (!toasts || !msg) return;
  var t = document.createElement('div');
  t.className = 'toast' + (kind ? ' ' + kind : '');
  t.textContent = msg;
  toasts.appendChild(t);
  setTimeout(function(){
    t.style.opacity = '0';
    t.style.transform = 'translateX(40px)';
    t.style.transition = 'opacity .3s, transform .3s';
    setTimeout(function(){ t.remove(); }, 320);
  }, 2600);
}

/* ---------- THEME ---------- */
function readLS(k, f){ try { return localStorage.getItem(k) || f; } catch(e){ return f; } }
function writeLS(k, v){ try { localStorage.setItem(k, v); } catch(e){} }

function applyTheme(mode){
  document.body.dataset.theme = mode;
  writeLS('nx_theme', mode);
  var meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', mode === 'light' ? '#f4f6fb' : '#05070f');
}
var savedTheme = readLS('nx_theme', null);
if (!savedTheme) savedTheme = matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
applyTheme(savedTheme);

var themeBtn = document.getElementById('themeBtn');
if (themeBtn){
  themeBtn.addEventListener('click', function(){
    applyTheme(document.body.dataset.theme === 'dark' ? 'light' : 'dark');
  });
}

/* ---------- MOUSE LIGHT ---------- */
var ml = document.getElementById('mouseLight');
if (ml && !IS_TOUCH && !REDUCED){
  var mlRaf = 0;
  document.addEventListener('pointermove', function(e){
    if (mlRaf) return;
    mlRaf = requestAnimationFrame(function(){
      ml.style.setProperty('--mx', e.clientX + 'px');
      ml.style.setProperty('--my', e.clientY + 'px');
      document.body.classList.add('pointer-on');
      mlRaf = 0;
    });
  }, {passive:true});
}

/* ---------- TYPING ---------- */
var typingEl = document.getElementById('typing');
if (typingEl){
  var lines = LANG === 'fa'
    ? ['توسعه‌دهنده Python','متخصص Flask','طراح رابط کاربری','حل‌کننده مسئله']
    : ['Python Developer','Flask Specialist','UI Engineer','Problem Solver'];
  var ti = 0, ci = 0, del = false;
  function tick(){
    var cur = lines[ti];
    if (!del){
      ci++;
      typingEl.textContent = cur.slice(0, ci);
      if (ci >= cur.length){ del = true; setTimeout(tick, 1600); return; }
    } else {
      ci--;
      typingEl.textContent = cur.slice(0, ci);
      if (ci <= 0){ del = false; ti = (ti + 1) % lines.length; }
    }
    setTimeout(tick, del ? 32 : 68);
  }
  tick();
}

/* ---------- SCROLL ---------- */
var bar = document.getElementById('scrollBar');
var nav = document.getElementById('nav');
var toTop = document.getElementById('toTop');
var scrollRaf = 0;
function onScroll(){
  var st = scrollY || document.documentElement.scrollTop;
  var h = document.documentElement.scrollHeight - innerHeight;
  var p = h > 0 ? Math.min(1, st / h) : 0;
  if (bar) bar.style.transform = 'scaleX(' + p + ')';
  if (nav) nav.classList.toggle('shrink', st > 50);
  if (toTop) toTop.classList.toggle('show', st > 500);
}
addEventListener('scroll', function(){
  if (!scrollRaf){
    scrollRaf = requestAnimationFrame(function(){ onScroll(); scrollRaf = 0; });
  }
}, {passive:true});
onScroll();

if (toTop){
  toTop.addEventListener('click', function(){
    scrollTo({top:0, behavior: REDUCED ? 'auto' : 'smooth'});
  });
}

/* ---------- REVEAL + COUNTERS + RINGS ---------- */
if ('IntersectionObserver' in window){
  var revealIO = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (!en.isIntersecting) return;
      en.target.classList.add('in');
      revealIO.unobserve(en.target);
    });
  }, {threshold:.08, rootMargin:'0px 0px -40px 0px'});
  Array.prototype.forEach.call(document.querySelectorAll('.reveal'), function(el){
    revealIO.observe(el);
  });

  var lineIO = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (!en.isIntersecting) return;
      en.target.classList.add('in');
      lineIO.unobserve(en.target);
    });
  }, {threshold:.3});
  Array.prototype.forEach.call(document.querySelectorAll('.section-title'), function(el){
    lineIO.observe(el);
  });

  var io2 = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (!en.isIntersecting) return;
      var el = en.target;
      if (el.classList.contains('stat-num')) animateCounter(el);
      if (el.classList.contains('skill')) animateSkill(el);
      io2.unobserve(el);
    });
  }, {threshold:.3});
  Array.prototype.forEach.call(document.querySelectorAll('.stat-num, .skill'), function(el){
    io2.observe(el);
  });
} else {
  Array.prototype.forEach.call(document.querySelectorAll('.reveal'), function(el){ el.classList.add('in'); });
  Array.prototype.forEach.call(document.querySelectorAll('.section-title'), function(el){ el.classList.add('in'); });
  Array.prototype.forEach.call(document.querySelectorAll('.stat-num'), function(el){
    el.textContent = el.dataset.target + (el.dataset.suffix || '');
  });
  Array.prototype.forEach.call(document.querySelectorAll('.skill'), animateSkill);
}

function animateCounter(el){
  if (el.dataset.done) return;
  el.dataset.done = '1';
  var target = parseInt(el.dataset.target || '0', 10);
  var suffix = el.dataset.suffix || '';
  var start = performance.now(), dur = 1400;
  function step(now){
    var p = Math.min(1, (now - start) / dur);
    var eased = 1 - Math.pow(1 - p, 3);
    el.textContent = Math.round(target * eased) + suffix;
    if (p < 1) requestAnimationFrame(step);
    else el.textContent = target + suffix;
  }
  requestAnimationFrame(step);
}
function animateSkill(card){
  if (card.dataset.done) return;
  card.dataset.done = '1';
  var pct = parseInt(card.dataset.percent || '0', 10);
  var fill = card.querySelector('.fill');
  if (fill){
    var total = 2 * Math.PI * 42;
    fill.style.strokeDasharray = total;
    requestAnimationFrame(function(){
      requestAnimationFrame(function(){
        fill.style.strokeDashoffset = total * (1 - pct / 100);
      });
    });
  }
}

/* ---------- MARQUEE ---------- */
var mq = document.getElementById('marquee');
if (mq && mq.children.length) mq.innerHTML = mq.innerHTML + mq.innerHTML;

/* ---------- NAV ACTIVE ---------- */
var sections = ['hero','about','skills','work','experience','contact'];
var navLinks = document.querySelectorAll('.nav a[href^="#"]');
var mobLinks = document.querySelectorAll('.mobile-nav a[data-sec]');
if ('IntersectionObserver' in window){
  var secIO = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (!en.isIntersecting) return;
      var id = en.target.id;
      Array.prototype.forEach.call(navLinks, function(a){
        a.classList.toggle('active', a.getAttribute('href') === '#' + id);
      });
      Array.prototype.forEach.call(mobLinks, function(a){
        a.classList.toggle('active', a.dataset.sec === id);
      });
    });
  }, {rootMargin:'-30% 0px -55% 0px', threshold:0});
  sections.forEach(function(id){
    var el = document.getElementById(id);
    if (el) secIO.observe(el);
  });
}

/* ---------- FILTER ---------- */
var filterBtns = Array.prototype.slice.call(document.querySelectorAll('.filter-btn'));
var projectEls = Array.prototype.slice.call(document.querySelectorAll('.project'));
filterBtns.forEach(function(btn){
  btn.addEventListener('click', function(){
    filterBtns.forEach(function(b){ b.classList.remove('active'); });
    btn.classList.add('active');
    var f = btn.dataset.filter;
    projectEls.forEach(function(el){
      var ok = (f === 'all') || (el.dataset.cat === f);
      if (ok){
        el.style.display = '';
        requestAnimationFrame(function(){
          el.style.opacity = '1';
          el.style.transform = '';
        });
      } else {
        el.style.opacity = '0';
        el.style.transform = 'scale(.94)';
        setTimeout(function(){
          if (el.style.opacity === '0') el.style.display = 'none';
        }, 300);
      }
    });
  });
});

/* ---------- MODAL ---------- */
var modal = document.getElementById('modal');
var modalCover = document.getElementById('modalCover');
var modalEmoji = document.getElementById('modalEmoji');
var modalTitle = document.getElementById('modalTitle');
var modalDesc = document.getElementById('modalDesc');
var modalTags = document.getElementById('modalTags');
var modalLinks = document.getElementById('modalLinks');
var modalClose = document.getElementById('modalClose');
var lastFocused = null;

var COVER_MAP = {
  shop: 'linear-gradient(135deg,#1e3a8a 0%,#3b82f6 50%,#8b5cf6 100%)',
  dash: 'linear-gradient(135deg,#0891b2 0%,#00d4ff 50%,#3b82f6 100%)',
  bot:  'linear-gradient(135deg,#7c3aed 0%,#8b5cf6 50%,#00d4ff 100%)',
  blog: 'linear-gradient(135deg,#be185d 0%,#ec4899 50%,#8b5cf6 100%)',
  tool: 'linear-gradient(135deg,#0e7490 0%,#0891b2 50%,#3b82f6 100%)'
};

function openProject(id, trigger){
  var list = D.projects || [], p = null;
  for (var i = 0; i < list.length; i++) if (list[i].id === id){ p = list[i]; break; }
  if (!p || !modal) return;

  lastFocused = trigger || document.activeElement;

  if (modalCover) modalCover.style.background = COVER_MAP[p.cover] || COVER_MAP.shop;
  if (modalEmoji) modalEmoji.textContent = p.icon || '📦';
  if (modalTitle) modalTitle.textContent = p.name || '';
  if (modalDesc) modalDesc.textContent = p.long || p.short || '';
  if (modalTags) modalTags.innerHTML = (p.tags || []).map(function(tg){
    return '<span class="tag">' + esc(tg) + '</span>';
  }).join('');
  if (modalLinks){
    modalLinks.innerHTML = p.demo
      ? '<a class="btn btn-primary" href="' + esc(p.demo) +
        '" target="_blank" rel="noopener">' + esc(T.visit) + ' →</a>'
      : '';
  }
  if (typeof modal.showModal === 'function'){
    if (!modal.open) modal.showModal();
  } else {
    modal.setAttribute('open', '');
  }
  if (modalClose) modalClose.focus();
}
function closeModal(){
  if (!modal) return;
  if (typeof modal.close === 'function'){ if (modal.open) modal.close(); }
  else modal.removeAttribute('open');
  if (lastFocused && lastFocused.focus) {
    try { lastFocused.focus(); } catch(e){}
  }
}
if (modalClose) modalClose.addEventListener('click', closeModal);
if (modal){
  modal.addEventListener('click', function(e){ if (e.target === modal) closeModal(); });
  modal.addEventListener('close', function(){
    if (lastFocused && lastFocused.focus) { try { lastFocused.focus(); } catch(e){} }
  });
}
projectEls.forEach(function(el){
  el.addEventListener('click', function(){ openProject(el.dataset.id, el); });
  el.addEventListener('keydown', function(e){
    if (e.key === 'Enter' || e.key === ' '){ e.preventDefault(); openProject(el.dataset.id, el); }
  });
});

/* ---------- COPY EMAIL ---------- */
var copyEmailBtn = document.getElementById('copyEmail');
if (copyEmailBtn){
  copyEmailBtn.addEventListener('click', function(){
    var email = (D.contact && D.contact.email) || '';
    if (!email) return;
    var done = function(){ toast(T.email_copied || 'Copied!', 'ok'); };
    if (navigator.clipboard && navigator.clipboard.writeText){
      navigator.clipboard.writeText(email).then(done).catch(function(){
        legacyCopy(email); done();
      });
    } else { legacyCopy(email); done(); }
  });
}
function legacyCopy(text){
  try {
    var ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.top = '-1000px';
    document.body.appendChild(ta); ta.select();
    document.execCommand('copy'); ta.remove();
  } catch(e){}
}

/* ---------- CONTACT FORM ---------- */
var contactForm = document.getElementById('contactForm');
var formMsg = document.getElementById('formMsg');
var sendBtn = document.getElementById('sendBtn');
if (contactForm){
  contactForm.addEventListener('submit', function(e){
    e.preventDefault();
    var nameEl = document.getElementById('nameInput');
    var emailEl = document.getElementById('emailInput');
    var msgEl = document.getElementById('msgInput');
    var name = nameEl ? nameEl.value.trim() : '';
    var email = emailEl ? emailEl.value.trim() : '';
    var message = msgEl ? msgEl.value.trim() : '';

    if (!name || !email || !message){
      if (formMsg){ formMsg.textContent = T.form_missing; formMsg.className = 'form-msg err'; }
      return;
    }
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){
      if (formMsg){ formMsg.textContent = T.form_bad_email; formMsg.className = 'form-msg err'; }
      return;
    }

    var origLabel = sendBtn ? sendBtn.textContent : T.btn_send;
    if (sendBtn){ sendBtn.disabled = true; sendBtn.textContent = T.btn_sending; }
    if (formMsg){ formMsg.textContent = ''; formMsg.className = 'form-msg'; }

    fetch('/api/contact', {
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body: JSON.stringify({name:name, email:email, message:message, lang:LANG})
    })
    .then(function(res){ return res.json().catch(function(){ return {ok:false}; }); })
    .then(function(res){
      if (res && res.ok){
        contactForm.reset();
        if (formMsg){ formMsg.textContent = T.form_success; formMsg.className = 'form-msg ok'; }
        toast(T.form_success, 'ok');
      } else {
        var err = (res && res.error) || T.form_error;
        if (formMsg){ formMsg.textContent = err; formMsg.className = 'form-msg err'; }
        toast(err, 'err');
      }
    })
    .catch(function(){
      if (formMsg){ formMsg.textContent = T.form_network; formMsg.className = 'form-msg err'; }
      toast(T.form_network, 'err');
    })
    .then(function(){
      if (sendBtn){ sendBtn.disabled = false; sendBtn.textContent = origLabel; }
    });
  });
}

/* ---------- CARD TILT (desktop only, subtle) ---------- */
if (!IS_TOUCH && !REDUCED){
  Array.prototype.forEach.call(document.querySelectorAll('.glass-card, .project'), function(el){
    var raf = 0;
    el.addEventListener('pointermove', function(e){
      if (raf) return;
      raf = requestAnimationFrame(function(){
        var r = el.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width;
        var y = (e.clientY - r.top) / r.height;
        if (el.classList.contains('glass-card')){
          el.style.setProperty('--cx', (x * 100) + '%');
          el.style.setProperty('--cy', (y * 100) + '%');
          el.style.transform = 'perspective(1200px) rotateX(' + ((y - .5) * -3) + 'deg) rotateY(' + ((x - .5) * 3) + 'deg)';
        }
        raf = 0;
      });
    }, {passive:true});
    el.addEventListener('pointerleave', function(){
      if (el.classList.contains('glass-card')) el.style.transform = '';
    });
  });
}

})();
"""

# ============================================================ ROUTES
def _pick_lang(value):
    return value if value in ALLOWED_LANGS else "fa"


@app.route("/favicon.svg")
def favicon_svg():
    return Response(
        FAVICON_SVG,
        mimetype="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.route("/favicon.ico")
def favicon_ico():
    # Modern browsers accept SVG for /favicon.ico fallback requests
    return Response(
        FAVICON_SVG,
        mimetype="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.route("/apple-touch-icon.png")
@app.route("/apple-touch-icon")
def apple_touch_icon():
    # iOS 12+ accepts SVG apple-touch-icons
    return Response(
        FAVICON_SVG,
        mimetype="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400"},
    )


@app.route("/sitemap.xml")
def sitemap():
    base = BASE_URL or request.url_root.rstrip('/')
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{base}/</loc>
    <changefreq>monthly</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>{base}/?lang=en</loc>
    <changefreq>monthly</changefreq>
    <priority>0.8</priority>
  </url>
</urlset>'''
    return Response(xml, mimetype="application/xml")


@app.route("/robots.txt")
def robots():
    base = BASE_URL or request.url_root.rstrip('/')
    return Response(
        f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n",
        mimetype="text/plain",
    )


@app.route("/")
def index():
    lang = _pick_lang(request.args.get("lang", "fa"))
    return render_template_string(
        HTML_TEMPLATE,
        lang=lang, t=TRANSLATIONS[lang], r=RESUME[lang],
        css=MAIN_CSS, js=MAIN_JS,
    )


@app.route("/api/contact", methods=["POST"])
def api_contact():
    data = request.get_json(silent=True) or {}
    lang = _pick_lang(data.get("lang"))
    t = TRANSLATIONS[lang]

    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip()
    message = (data.get("message") or "").strip()

    if not name or not email or not message:
        return jsonify(ok=False, error=t["form_missing"]), 400
    if len(name) > 120 or len(email) > 200 or len(message) > 2000:
        return jsonify(ok=False, error=t["form_missing"]), 400
    if not EMAIL_RE.match(email):
        return jsonify(ok=False, error=t["form_bad_email"]), 400

    try:
        is_new = not MESSAGES_FILE.exists()
        with MESSAGES_FILE.open("a", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            if is_new:
                w.writerow(["datetime", "name", "email", "message"])
            w.writerow([
                datetime.now().isoformat(timespec="seconds"),
                name, email, message,
            ])
    except OSError:
        return jsonify(ok=False, error="save failed"), 500

    return jsonify(ok=True)


@app.errorhandler(404)
def _404(_e):
    lang = _pick_lang(request.args.get("lang", "fa"))
    return render_template_string(
        NOT_FOUND_TEMPLATE,
        lang=lang, t=TRANSLATIONS[lang], css=MAIN_CSS,
    ), 404


if __name__ == "__main__":
    app.run(
        host=os.environ.get("HOST", "0.0.0.0"),
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("DEBUG", "0") == "1",
    )
