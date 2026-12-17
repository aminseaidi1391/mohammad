# -*- coding: utf-8 -*-
"""
choob_mobile_optimized.py — NEXORA STUDIO NEXUS PRO
همه ۲۰ قابلیت ظاهری پیاده‌سازی شده + بهینه‌سازی کامل موبایل
اجرا: pip install Flask && python choob_mobile_optimized.py
"""
from flask import Flask, render_template_string, request, jsonify, Response
import os, csv, re, secrets
from urllib.parse import urlsplit
from datetime import datetime
from pathlib import Path

app = Flask(__name__, static_folder=None)
app.secret_key = os.environ.get('SECRET_KEY') or secrets.token_urlsafe(48)
BASE_URL = os.environ.get('BASE_URL', 'http://127.0.0.1:5000').rstrip('/')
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
                    return jsonify(ok=False, error="درخواست بین‌دامنه‌ای مجاز نیست."), 403
            except ValueError:
                return jsonify(ok=False, error="مبدأ نامعتبر"), 403

@app.after_request
def _headers(r):
    r.headers.setdefault("X-Content-Type-Options", "nosniff")
    r.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    r.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    r.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    r.headers.setdefault("Cross-Origin-Resource-Policy", "same-origin")
    return r

@app.errorhandler(413)
def _413(_e):
    return jsonify(ok=False, error="حجم درخواست بیش از حد مجاز است."), 413

@app.route("/healthz")
def health():
    return jsonify(ok=True, service="NEXORA STUDIO NEXUS PRO")

MESSAGES_FILE = Path('messages.csv')
ALLOWED_LANGS = ('fa', 'en')
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

# ============================================================ TRANSLATIONS
TRANSLATIONS = {
  "fa": {
    "dir": "rtl", "nav_home": "خانه", "nav_about": "درباره", "nav_skills": "مهارت‌ها",
    "nav_experience": "تجربه", "nav_projects": "پروژه‌ها", "nav_testimonials": "نظرات",
    "nav_contact": "تماس",
    "tag_about": "۰۱ — درباره من", "tag_skills": "۰۲ — مهارت‌ها",
    "tag_experience": "۰۳ — تجربه کاری", "tag_projects": "۰۴ — پروژه‌ها",
    "tag_testimonials": "۰۵ — نظرات", "tag_contact": "۰۶ — تماس",
    "title_about": "درباره", "title_about_accent": "من",
    "title_skills": "مهارت", "title_skills_accent": "ها",
    "title_experience": "تجربه", "title_experience_accent": "کاری",
    "title_projects": "پروژه", "title_projects_accent": "ها",
    "title_testimonials": "نظرات", "title_testimonials_accent": "دیگران",
    "title_contact": "با من در", "title_contact_accent": "تماس",
    "sub_about": "یک نگاه کوتاه به مسیر و علایقم",
    "sub_skills": "ابزارها و تکنولوژی‌هایی که با آن‌ها کار می‌کنم",
    "sub_experience": "مسیری که تا اینجا طی کردم",
    "sub_projects": "چند نمونه از کارهای من — روی هر کارت کلیک کن",
    "sub_testimonials": "چیزی که همکاران و کارفرمایان می‌گن",
    "sub_contact": "خوشحال می‌شم با هم همکاری کنیم",
    "btn_contact": "تماس با من", "btn_projects": "مشاهده پروژه‌ها",
    "btn_download_pdf": "دانلود رزومه (PDF)", "btn_send": "ارسال پیام",
    "btn_sending": "در حال ارسال...", "btn_back_top": "بازگشت به بالا",
    "btn_fun_fact": "🎲 فکت تصادفی", "btn_share": "اشتراک‌گذاری",
    "form_name": "نام شما", "form_email": "ایمیل شما", "form_message": "پیام شما...",
    "form_success": "پیام شما ثبت شد. ممنون!", "form_error": "خطا در ارسال",
    "form_network_error": "خطای شبکه", "filter_all": "همه",
    "contact_email_label": "ایمیل", "contact_telegram_label": "تلگرام",
    "modal_visit": "مشاهده آنلاین", "modal_close": "بستن",
    "footer_made": "ساخته‌شده با", "footer_by": "توسط",
    "years_exp": "سال تجربه", "projects_done": "پروژه", "clients": "مشتری",
    "commitment": "تعهد",
    "lang_switch": "English", "notfound_title": "صفحه پیدا نشد",
    "notfound_desc": "به نظر می‌رسه این آدرس وجود نداره یا حذف شده.",
    "notfound_back": "برگشت به خانه",
    "theme_prefix": "تم", "customize": "شخصی‌سازی",
    "theme_label": "تم", "palette_label": "رنگ اصلی",
    "palette_auto": "خودکار", "featured_badge": "ویژه",
    "toast_theme": "تم تغییر کرد", "toast_palette": "رنگ تغییر کرد",
    "toast_copied_email": "ایمیل کپی شد!", "toast_copied_url": "لینک کپی شد!",
    "greeting_morning": "صبح بخیر ☀️", "greeting_afternoon": "ظهر بخیر 🌤️",
    "greeting_evening": "عصر بخیر 🌆", "greeting_night": "شب بخیر 🌙",
    "meta_title": "محمد امین سعیدی | توسعه‌دهنده وب و پایتون",
    "meta_desc": "رزومه حرفه‌ای محمد امین سعیدی — توسعه‌دهنده Python و Flask",
    "meta_keywords": "محمد امین سعیدی, توسعه‌دهنده, پایتون, Flask, رزومه",
    "og_locale": "fa_IR",
  },
  "en": {
    "dir": "ltr", "nav_home": "Home", "nav_about": "About", "nav_skills": "Skills",
    "nav_experience": "Experience", "nav_projects": "Projects",
    "nav_testimonials": "Testimonials", "nav_contact": "Contact",
    "tag_about": "01 — About", "tag_skills": "02 — Skills",
    "tag_experience": "03 — Experience", "tag_projects": "04 — Projects",
    "tag_testimonials": "05 — Testimonials", "tag_contact": "06 — Contact",
    "title_about": "About", "title_about_accent": "me",
    "title_skills": "My", "title_skills_accent": "skills",
    "title_experience": "Work", "title_experience_accent": "experience",
    "title_projects": "My", "title_projects_accent": "projects",
    "title_testimonials": "What", "title_testimonials_accent": "others say",
    "title_contact": "Get in", "title_contact_accent": "touch",
    "sub_about": "A quick look at my path and passions",
    "sub_skills": "Tools and technologies I work with",
    "sub_experience": "The path I've walked so far",
    "sub_projects": "A few samples of my work — click any card",
    "sub_testimonials": "What colleagues and employers say",
    "sub_contact": "I'd love to collaborate with you",
    "btn_contact": "Contact me", "btn_projects": "View projects",
    "btn_download_pdf": "Download resume (PDF)", "btn_send": "Send message",
    "btn_sending": "Sending...", "btn_back_top": "Back to top",
    "btn_fun_fact": "🎲 Random fact", "btn_share": "Share",
    "form_name": "Your name", "form_email": "Your email",
    "form_message": "Your message...", "form_success": "Message sent. Thanks!",
    "form_error": "Send error", "form_network_error": "Network error",
    "filter_all": "All",
    "contact_email_label": "Email", "contact_telegram_label": "Telegram",
    "modal_visit": "Visit online", "modal_close": "Close",
    "footer_made": "Made with", "footer_by": "by",
    "years_exp": "Years exp", "projects_done": "Projects", "clients": "Clients",
    "commitment": "Commitment",
    "lang_switch": "فارسی", "notfound_title": "Page not found",
    "notfound_desc": "This address doesn't exist or has been removed.",
    "notfound_back": "Back home",
    "theme_prefix": "Theme", "customize": "Customize",
    "theme_label": "Theme", "palette_label": "Accent",
    "palette_auto": "Auto", "featured_badge": "Featured",
    "toast_theme": "Theme changed", "toast_palette": "Color changed",
    "toast_copied_email": "Email copied!", "toast_copied_url": "Link copied!",
    "greeting_morning": "Good morning ☀️", "greeting_afternoon": "Good afternoon 🌤️",
    "greeting_evening": "Good evening 🌆", "greeting_night": "Good night 🌙",
    "meta_title": "Mohammad Amin Saeedi | Web & Python Developer",
    "meta_desc": "Professional resume of Mohammad Amin Saeedi — Python & Flask developer",
    "meta_keywords": "Mohammad Amin Saeedi, developer, Python, Flask, resume",
    "og_locale": "en_US",
  },
}

CONTACT_ERRORS = {
  "fa": {
    "missing": "لطفاً همه فیلدها را پر کنید.",
    "email": "ایمیل معتبر نیست.",
    "save": "خطا در ذخیره پیام.",
  },
  "en": {
    "missing": "Please fill in all fields.",
    "email": "Invalid email address.",
    "save": "Failed to save message.",
  },
}

# ============================================================ RESUME DATA
RESUME = {
  "fa": {
    "name": "محمد امین سعیدی", "initial": "م",
    "title_typing": ["توسعه‌دهنده بک‌اند 🐍", "متخصص Flask 🌶️",
                     "عاشق طراحی وب 🎨", "حل‌کننده مسئله 🧩"],
    "hero_desc": "توسعه‌دهنده وب و علاقه‌مند به ساخت تجربه‌های دیجیتال مدرن. عاشق پایتون، فلاسک و طراحی رابط‌های کاربری زیبا.",
    "bio": "سلام! من <b>محمد امین سعیدی</b> هستم، یک توسعه‌دهنده وب که عاشق حل مسئله با کد است. تجربه کار با <b>Python</b>، <b>Flask</b>، <b>HTML/CSS/JS</b> و پایگاه‌داده‌ها رو دارم و همیشه در حال یادگیری تکنولوژی‌های جدیده‌ام.",
    "fun_facts": [
      "قهوه رو با شیر دوست دارم ☕", "اولین خط کدم یه print('Hello World') بود 👶",
      "موقع کدنویسی به Lo-Fi گوش می‌دم 🎵", "با Vim هم کد می‌زنم 🖤",
      "بیشترین کدی که تو یه فایل زدم ۱۵۰۰ خط بود 😅", "طرفدار سرسخت تست‌نویسی هستم ✅",
      "روزانه حدود ۵ فنجون چای می‌خورم 🍵", "بازی Hollow Knight رو ۵ بار تموم کردم 🎮",
      "به نظرم توضیح دادن کد از نوشتنش سخت‌تره 😄",
      "یه بار ۳ ساعت دنبال یه سمی‌کالن گم‌شده گشتم 🐛",
    ],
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
      {"id": "shop", "icon": "🌐", "name": "وب‌سایت فروشگاهی", "featured": True,
       "color": "135deg, #6366f1, #ec4899", "pattern": "dots",
       "short": "فروشگاه آنلاین با Flask و درگاه پرداخت، شامل پنل مدیریت و سبد خرید.",
       "long": "یک فروشگاه اینترنتی کامل با احراز هویت، سبد خرید، درگاه پرداخت Stripe، پنل مدیریت و API RESTful با Flask.",
       "tags": ["Flask", "SQLite", "Python", "Stripe", "Tailwind"],
       "demo": "https://shop-demo.example.com"},
      {"id": "dash", "icon": "📊", "name": "داشبورد تحلیلی", "featured": False,
       "color": "135deg, #22d3ee, #6366f1", "pattern": "grid",
       "short": "داشبورد تعاملی با نمودارهای زنده و فیلترهای پویا.",
       "long": "داشبورد مدیریتی برای نمایش داده‌های فروش، ترافیک و کاربران با Chart.js و خروجی CSV.",
       "tags": ["JavaScript", "Chart.js", "REST API", "CSS Grid"],
       "demo": "https://dash-demo.example.com"},
      {"id": "bot", "icon": "🤖", "name": "ربات تلگرام", "featured": False,
       "color": "135deg, #a855f7, #22d3ee", "pattern": "waves",
       "short": "ربات هوشمند با پایتون برای پاسخ خودکار و اتصال به سرویس‌های خارجی.",
       "long": "ربات تلگرام با aiogram که به سرویس‌های خارجی متصل می‌شه، پاسخ هوشمند می‌ده و سفارشات رو ثبت می‌کنه.",
       "tags": ["Python", "aiogram", "Redis", "PostgreSQL"], "demo": ""},
      {"id": "blog", "icon": "✍️", "name": "وبلاگ شخصی", "featured": False,
       "color": "135deg, #ec4899, #a855f7", "pattern": "lines",
       "short": "سیستم مدیریت محتوای سبک با Flask و Markdown.",
       "long": "CMS ساده برای نوشتن و انتشار مقاله با پشتیبانی Markdown، دسته‌بندی، جستجو و کامنت. سرعت بالا و سئوی بهینه.",
       "tags": ["Flask", "Markdown", "SQLite", "SEO"],
       "demo": "https://blog.example.com"},
    ],
    "testimonials": [
      {"quote": "کار با محمد امین فوق‌العاده بود. کدی که تحویل داد تمیز، خوانا و مستند بود. حتماً دوباره همکاری می‌کنیم.",
       "name": "علی رضایی", "role": "مدیر فنی، استارتاپ ب", "initial": "ع"},
      {"quote": "دقت بالا، تعهد به ددلاین و خلاقیت در حل مسئله. دقیقاً چیزی که هر تیمی نیاز داره.",
       "name": "سارا محمدی", "role": "Product Manager، شرکت الف", "initial": "س"},
      {"quote": "بهترین تجربه همکاری که تا حالا داشتم. درک عمیق از Flask و طراحی رابط کاربری.",
       "name": "رضا کریمی", "role": "بنیان‌گذار، آژانس گاما", "initial": "ر"},
    ],
    "contact": {"email": "madmaminsaeidi1391@gmail.com",
                "telegram": "https://t.me/Amin_handala",
                "telegram_label": "@Amin_handala"},
  },
  "en": {
    "name": "Mohammad Amin Saeedi", "initial": "M",
    "title_typing": ["Backend Developer 🐍", "Flask Specialist 🌶️",
                     "Web Design Lover 🎨", "Problem Solver 🧩"],
    "hero_desc": "Web developer passionate about crafting modern digital experiences. I love Python, Flask, and beautiful user interfaces.",
    "bio": "Hi! I'm <b>Mohammad Amin Saeedi</b>, a web developer who loves solving problems with code. I have experience with <b>Python</b>, <b>Flask</b>, <b>HTML/CSS/JS</b>, and databases.",
    "fun_facts": [
      "I like my coffee with milk ☕", "My first line of code was print('Hello World') 👶",
      "I code to Lo-Fi music 🎵", "I use Vim for coding too 🖤",
      "The longest file I wrote was 1500 lines 😅", "Hardcore unit test enthusiast ✅",
      "I drink about 5 cups of tea a day 🍵", "Beat Hollow Knight 5 times 🎮",
      "Explaining code is harder than writing it 😄",
      "Once spent 3 hours hunting a missing semicolon 🐛",
    ],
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
      {"id": "shop", "icon": "🌐", "name": "E-commerce Website", "featured": True,
       "color": "135deg, #6366f1, #ec4899", "pattern": "dots",
       "short": "Online store with Flask, payment gateway, admin panel, and cart.",
       "long": "A complete online store with user auth, cart, Stripe payment gateway, admin panel, and RESTful API with Flask.",
       "tags": ["Flask", "SQLite", "Python", "Stripe", "Tailwind"],
       "demo": "https://shop-demo.example.com"},
      {"id": "dash", "icon": "📊", "name": "Analytics Dashboard", "featured": False,
       "color": "135deg, #22d3ee, #6366f1", "pattern": "grid",
       "short": "Interactive dashboard with live charts and dynamic filters.",
       "long": "Management dashboard showing sales, traffic, and user data with Chart.js and CSV export.",
       "tags": ["JavaScript", "Chart.js", "REST API", "CSS Grid"],
       "demo": "https://dash-demo.example.com"},
      {"id": "bot", "icon": "🤖", "name": "Telegram Bot", "featured": False,
       "color": "135deg, #a855f7, #22d3ee", "pattern": "waves",
       "short": "Smart bot with Python for auto-replies and external services.",
       "long": "Telegram bot using aiogram that connects to external services, replies smartly, and records orders.",
       "tags": ["Python", "aiogram", "Redis", "PostgreSQL"], "demo": ""},
      {"id": "blog", "icon": "✍️", "name": "Personal Blog", "featured": False,
       "color": "135deg, #ec4899, #a855f7", "pattern": "lines",
       "short": "Lightweight CMS with Flask and Markdown.",
       "long": "Simple CMS for writing and publishing articles with Markdown support, categories, search, and comments.",
       "tags": ["Flask", "Markdown", "SQLite", "SEO"],
       "demo": "https://blog.example.com"},
    ],
    "testimonials": [
      {"quote": "Working with Mohammad Amin was fantastic. The code he delivered was clean, readable, and well-documented.",
       "name": "Ali Rezaei", "role": "CTO, Startup B", "initial": "A"},
      {"quote": "High precision, deadline commitment, and creative problem solving. Exactly what every team needs.",
       "name": "Sara Mohammadi", "role": "Product Manager, Company A", "initial": "S"},
      {"quote": "Best collaboration experience I've had so far. Deep understanding of Flask and UI design.",
       "name": "Reza Karimi", "role": "Founder, Gamma Agency", "initial": "R"},
    ],
    "contact": {"email": "madmaminsaeidi1391@gmail.com",
                "telegram": "https://t.me/Amin_handala",
                "telegram_label": "@Amin_handala"},
  },
}

FAVICON_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#6366f1"/><stop offset="50%" stop-color="#a855f7"/>
<stop offset="100%" stop-color="#ec4899"/></linearGradient></defs>
<circle cx="32" cy="32" r="30" fill="url(#g)"/>
<text x="32" y="43" text-anchor="middle" font-family="Vazirmatn,Arial,sans-serif"
font-size="32" font-weight="900" fill="#fff">M</text></svg>'''

# ============================================================ CSS
MAIN_CSS = r"""
:root{
  --accent-1:#6366f1;--accent-2:#a855f7;--accent-3:#ec4899;--accent-4:#22d3ee;
  --tr:cubic-bezier(.4,0,.2,1);
  --font-body:'Vazirmatn',system-ui,sans-serif;
  --font-mono:'JetBrains Mono',ui-monospace,monospace;
}
[data-theme="dark"]{--bg:#07070d;--bg-2:#0d0d18;--bg-3:#12121f;--text:#e5e7eb;--muted:#94a3b8;
  --border:rgba(255,255,255,.08);--border-h:rgba(168,85,247,.5);
  --card:rgba(255,255,255,.035);--shadow:rgba(99,102,241,.18)}
[data-theme="light"]{--bg:#fafbff;--bg-2:#fff;--bg-3:#f1f5f9;--text:#0f172a;--muted:#64748b;
  --border:rgba(0,0,0,.08);--border-h:rgba(147,51,234,.5);
  --card:rgba(0,0,0,.025);--shadow:rgba(99,102,241,.12)}
[data-theme="cyberpunk"]{--accent-1:#ff0080;--accent-2:#00ffea;--accent-3:#ffcc00;--accent-4:#ff00ff;
  --bg:#0a0014;--bg-2:#12001f;--bg-3:#1a002b;--text:#e0e0ff;--muted:#9980cc;
  --border:rgba(255,0,200,.15);--border-h:rgba(0,255,234,.5);
  --card:rgba(255,0,200,.04);--shadow:rgba(255,0,200,.22)}
[data-theme="matrix"]{--accent-1:#00ff41;--accent-2:#00cc33;--accent-3:#00ff88;--accent-4:#00ffaa;
  --bg:#000;--bg-2:#0a0a0a;--bg-3:#0f1a0f;--text:#c0ffc0;--muted:#509050;
  --border:rgba(0,255,65,.15);--border-h:rgba(0,255,65,.5);
  --card:rgba(0,255,65,.03);--shadow:rgba(0,255,65,.22)}
[data-theme="sunset"]{--accent-1:#ff6b35;--accent-2:#f7931e;--accent-3:#ff0040;--accent-4:#ffaa00;
  --bg:#1a0a05;--bg-2:#240e08;--bg-3:#2e120b;--text:#ffe8d6;--muted:#b08060;
  --border:rgba(255,107,53,.15);--border-h:rgba(255,170,0,.5);
  --card:rgba(255,107,53,.04);--shadow:rgba(255,107,53,.22)}
[data-theme="ocean"]{--accent-1:#00b4d8;--accent-2:#0077b6;--accent-3:#03045e;--accent-4:#48cae4;
  --bg:#001220;--bg-2:#001a2e;--bg-3:#00223c;--text:#caf0f8;--muted:#4a90b8;
  --border:rgba(0,180,216,.15);--border-h:rgba(72,202,228,.5);
  --card:rgba(0,180,216,.04);--shadow:rgba(0,180,216,.22)}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:100px}
body{font-family:var(--font-body);background:var(--bg);color:var(--text);
  overflow-x:hidden;line-height:1.9;transition:background .5s,color .5s;
  -webkit-text-size-adjust:100%;min-height:100vh}
::selection{background:var(--accent-2);color:#fff}
::-webkit-scrollbar{width:8px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,var(--accent-1),var(--accent-3));border-radius:10px}

/* ============ FEATURE 1: CINEMATIC PRELOADER + HERO REVEAL ============ */
.preloader{position:fixed;inset:0;z-index:10000;background:var(--bg);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;
  transition:opacity .8s,visibility .8s;overflow:hidden}
.preloader::before{content:'';position:absolute;inset:0;
  background:linear-gradient(120deg,transparent 30%,rgba(168,85,247,.15) 50%,transparent 70%);
  animation:preSweep 2s ease-in-out infinite}
@keyframes preSweep{0%{transform:translateX(-100%)}100%{transform:translateX(100%)}}
.preloader.done{opacity:0;visibility:hidden;pointer-events:none}
.preloader-name{font-size:clamp(1.6rem,5vw,2.5rem);font-weight:900;letter-spacing:-.02em;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-2),var(--accent-4));
  -webkit-background-clip:text;background-clip:text;color:transparent;
  animation:pulse 1.4s infinite;position:relative;z-index:1}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.55}}
.preloader-bar{width:220px;height:3px;background:var(--border);border-radius:3px;overflow:hidden}
.preloader-fill{height:100%;width:0;
  background:linear-gradient(90deg,var(--accent-1),var(--accent-2),var(--accent-3));
  transition:width .12s linear;box-shadow:0 0 12px var(--accent-2)}

/* Hero reveal animations — gated by body.hero-ready */
.holo-frame,.neon-name,.typing-wrap,.hero-desc,.hero-btns,.hero-badge{opacity:0}
body.hero-ready .profile-card{animation:cardEnter .9s cubic-bezier(.34,1.56,.64,1) both}
body.hero-ready .hero-badge{animation:fadeUp .7s .0s cubic-bezier(.34,1.56,.64,1) both}
body.hero-ready .holo-frame{animation:fadeUp .8s .15s cubic-bezier(.34,1.56,.64,1) both}
body.hero-ready .neon-name{animation:nameEnter 1s .25s cubic-bezier(.34,1.56,.64,1) both}
body.hero-ready .typing-wrap{animation:fadeUp .8s .5s cubic-bezier(.34,1.56,.64,1) both}
body.hero-ready .hero-desc{animation:fadeUp .8s .65s cubic-bezier(.34,1.56,.64,1) both}
body.hero-ready .hero-btns{animation:fadeUp .8s .8s cubic-bezier(.34,1.56,.64,1) both}
@keyframes cardEnter{from{opacity:0;transform:translateY(40px) scale(.92)}to{opacity:1;transform:none}}
@keyframes fadeUp{from{opacity:0;transform:translateY(24px);filter:blur(8px)}
  to{opacity:1;transform:none;filter:blur(0)}}
@keyframes nameEnter{from{opacity:0;transform:scale(.6) translateY(30px);filter:blur(14px)}
  60%{opacity:1;transform:scale(1.05) translateY(0);filter:blur(0)}
  to{opacity:1;transform:scale(1) translateY(0);filter:blur(0)}}

/* ============ FEATURE 2: 3D PROFILE CARD ============ */
.profile-card{position:relative;padding:36px 34px 30px;border-radius:28px;
  background:linear-gradient(145deg,var(--card),rgba(168,85,247,.04));
  border:1px solid var(--border);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);
  box-shadow:0 30px 80px var(--shadow);
  transform-style:preserve-3d;will-change:transform;
  transition:transform .3s cubic-bezier(.4,0,.2,1);max-width:520px;margin:0 auto;
  display:flex;flex-direction:column;align-items:center;gap:8px}
.profile-card::before{content:'';position:absolute;inset:-2px;border-radius:inherit;
  background:conic-gradient(from 0deg,var(--accent-1),var(--accent-2),var(--accent-3),var(--accent-4),var(--accent-1));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);
  -webkit-mask-composite:xor;mask-composite:exclude;padding:2px;
  opacity:.6;pointer-events:none;animation:borderSpin 6s linear infinite}
@keyframes borderSpin{to{--angle:360deg}}
@media (prefers-reduced-motion:reduce){.profile-card::before{animation:none}}
@media (pointer:coarse){.profile-card{backdrop-filter:none;-webkit-backdrop-filter:none;
  background:var(--bg-2)}}

/* ============ FEATURE 3: NEON TYPOGRAPHY ============ */
.neon-name{font-size:clamp(2.2rem,6.5vw,4.5rem);font-weight:900;line-height:1.15;
  color:#fff;
  text-shadow:0 0 8px rgba(168,85,247,.8),0 0 24px rgba(168,85,247,.5),
              0 0 48px rgba(99,102,241,.4),0 4px 12px rgba(0,0,0,.5);
  animation:neonPulse2 3s ease-in-out infinite;position:relative;z-index:1;
  text-align:center;letter-spacing:-.02em}
@keyframes neonPulse2{0%,100%{text-shadow:0 0 8px rgba(168,85,247,.8),
  0 0 24px rgba(168,85,247,.5),0 0 48px rgba(99,102,241,.4),0 4px 12px rgba(0,0,0,.5)}
  50%{text-shadow:0 0 12px rgba(236,72,153,.9),0 0 32px rgba(236,72,153,.6),
  0 0 64px rgba(168,85,247,.5),0 4px 12px rgba(0,0,0,.5)}}

/* ============ FEATURE 4: HOLOGRAPHIC PROFILE FRAME ============ */
.holo-frame{position:relative;width:150px;height:150px;margin-bottom:10px;
  display:flex;align-items:center;justify-content:center}
.holo-frame::before,.holo-frame::after{content:'';position:absolute;inset:-8px;
  border-radius:50%;pointer-events:none;z-index:0}
.holo-frame::before{background:conic-gradient(from 0deg,var(--accent-1),
  var(--accent-2),var(--accent-3),var(--accent-4),var(--accent-1));
  animation:holoSpin 8s linear infinite;filter:blur(2px);opacity:.8}
.holo-frame::after{inset:-14px;background:conic-gradient(from 180deg,
  var(--accent-4),transparent 40%,var(--accent-2),transparent 70%,var(--accent-3));
  animation:holoSpin 12s linear infinite reverse;filter:blur(4px);opacity:.5}
@keyframes holoSpin{to{transform:rotate(360deg)}}
.avatar{width:140px;height:140px;border-radius:50%;position:relative;z-index:2;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  display:flex;align-items:center;justify-content:center;
  font-size:54px;font-weight:900;color:#fff;
  box-shadow:0 0 0 3px var(--bg),0 0 0 5px rgba(168,85,247,.5),
    0 20px 60px var(--shadow),inset 0 0 40px rgba(255,255,255,.15);
  animation:avatarFloat 4s ease-in-out infinite}
@keyframes avatarFloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
@media (prefers-reduced-motion:reduce){.holo-frame::before,.holo-frame::after,.avatar{animation:none}}
@media (max-width:640px){.holo-frame{width:120px;height:120px}.avatar{width:110px;height:110px;font-size:42px}}

.typing-wrap{font-size:clamp(1rem,2.4vw,1.4rem);color:var(--accent-4);
  min-height:1.6em;font-weight:600;font-family:var(--font-mono),var(--font-body);
  text-align:center;letter-spacing:.02em}
.cursor-blink{display:inline-block;width:2px;height:1.1em;background:var(--accent-4);
  margin-inline-start:4px;vertical-align:middle;animation:blink 1s infinite;
  box-shadow:0 0 8px var(--accent-4)}
@keyframes blink{0%,50%{opacity:1}51%,100%{opacity:0}}

/* ============ FEATURE 5: SUPER PROFESSIONAL BUTTONS ============ */
.hero-btns{display:flex;gap:14px;flex-wrap:wrap;justify-content:center;margin-top:8px}
.btn{display:inline-flex;align-items:center;gap:8px;padding:14px 32px;
  border-radius:16px;text-decoration:none;font-weight:700;font-size:15px;
  border:none;cursor:pointer;font-family:inherit;
  transition:transform .25s,box-shadow .35s;position:relative;overflow:hidden;
  touch-action:manipulation;-webkit-tap-highlight-color:transparent;letter-spacing:.01em}
.btn::before{content:'';position:absolute;inset:0;opacity:0;
  background:radial-gradient(circle at var(--rx,50%) var(--ry,50%),
    rgba(255,255,255,.35),transparent 60%);
  transition:opacity .3s;pointer-events:none}
.btn:hover::before,.btn:focus-visible::before{opacity:1}
.btn:active{transform:scale(.96)}
.btn-primary{background:linear-gradient(135deg,var(--accent-1),var(--accent-3));color:#fff;
  box-shadow:0 8px 24px rgba(99,102,241,.4),
    inset 0 1px 0 rgba(255,255,255,.25),
    0 0 0 0 rgba(168,85,247,.6);
  animation:btnPulse 2.4s ease-in-out infinite}
.btn-primary:hover{box-shadow:0 14px 36px rgba(236,72,153,.5),
  inset 0 1px 0 rgba(255,255,255,.25);transform:translateY(-3px)}
@keyframes btnPulse{0%,100%{box-shadow:0 8px 24px rgba(99,102,241,.4),
  inset 0 1px 0 rgba(255,255,255,.25),0 0 0 0 rgba(168,85,247,.55)}
  50%{box-shadow:0 8px 24px rgba(99,102,241,.4),
  inset 0 1px 0 rgba(255,255,255,.25),0 0 0 12px rgba(168,85,247,0)}}
.btn-ghost{border:1px solid var(--border);color:var(--text);background:var(--card);
  backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px)}
.btn-ghost:hover{background:var(--bg-3);border-color:var(--accent-2);
  box-shadow:0 8px 20px var(--shadow);transform:translateY(-2px)}
@media (pointer:coarse){
  .btn::before{display:none}
  .btn-primary{animation:none;box-shadow:0 6px 18px rgba(99,102,241,.4),
    inset 0 1px 0 rgba(255,255,255,.25)}
  .btn:hover{transform:none}
}

/* ============ HERO SECTION ============ */
.hero{min-height:100vh;display:flex;flex-direction:column;align-items:center;
  justify-content:center;text-align:center;padding:110px 20px 60px;position:relative;overflow:hidden}
.hero-mesh{position:absolute;inset:0;z-index:-2;pointer-events:none;opacity:.45;filter:blur(50px);
  background:radial-gradient(circle at 20% 30%,var(--accent-1),transparent 40%),
    radial-gradient(circle at 80% 60%,var(--accent-3),transparent 40%)}
.hero-glow{position:absolute;width:600px;height:600px;border-radius:50%;
  background:radial-gradient(circle,rgba(99,102,241,.22),transparent 60%);
  top:20%;left:50%;transform:translateX(-50%);filter:blur(50px);
  pointer-events:none;z-index:-1;animation:glowPulse 6s ease-in-out infinite}
@keyframes glowPulse{0%,100%{opacity:.55}50%{opacity:.85}}
.hero-badge{display:inline-flex;align-items:center;gap:10px;padding:8px 18px;
  background:var(--card);border:1px solid var(--border);border-radius:999px;
  font-size:12px;color:var(--muted);font-family:var(--font-mono);margin-bottom:24px;
  backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}
.live-clock{color:var(--accent-4);font-weight:700}
.hero-desc{color:var(--muted);max-width:640px;margin:20px auto 8px;font-size:1.05rem;
  text-align:center;padding:0 8px}

/* ============ FEATURE 6: TECH MARQUEE ============ */
.marquee{overflow:hidden;padding:20px 0;border-block:1px solid var(--border);
  background:linear-gradient(90deg,transparent,var(--card),transparent);
  position:relative;margin-top:40px}
.marquee::before,.marquee::after{content:'';position:absolute;top:0;bottom:0;width:80px;
  z-index:2;pointer-events:none}
.marquee::before{left:0;background:linear-gradient(90deg,var(--bg),transparent)}
.marquee::after{right:0;background:linear-gradient(-90deg,var(--bg),transparent)}
.marquee-inner{display:flex;animation:marquee 40s linear infinite;white-space:nowrap;
  font-family:var(--font-mono);font-size:14px;direction:ltr;will-change:transform}
.marquee:hover .marquee-inner{animation-play-state:paused}
.marquee-inner span{padding:0 30px;display:inline-flex;align-items:center;gap:10px;
  color:var(--muted);font-weight:600;letter-spacing:.03em}
.marquee-inner span b{color:var(--accent-2);font-weight:800}
.marquee-inner span::after{content:'◆';color:var(--accent-1);margin-inline-start:30px;
  opacity:.5;font-size:10px}
@keyframes marquee{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@media (pointer:coarse){.marquee-inner{animation-duration:70s}}

/* ============ SECTION BASE ============ */
section:not(.hero){max-width:1140px;margin:0 auto;padding:90px 24px;position:relative;
  content-visibility:auto;contain-intrinsic-size:800px}
.section-tag{display:inline-flex;align-items:center;gap:8px;
  font-family:var(--font-mono);font-size:12px;color:var(--accent-4);
  padding:6px 14px;border:1px solid var(--border);border-radius:999px;margin-bottom:16px;
  background:var(--card);font-weight:600;letter-spacing:.05em}
.section-tag::before{content:'';width:6px;height:6px;border-radius:50%;
  background:var(--accent-4);box-shadow:0 0 10px var(--accent-4);
  animation:tagDot 1.5s infinite}
@keyframes tagDot{0%,100%{opacity:1}50%{opacity:.4}}
.section-title{font-size:clamp(1.8rem,4.2vw,2.6rem);font-weight:800;margin-bottom:8px;
  letter-spacing:-.01em}
.section-title .accent{color:var(--accent-2);position:relative}
.section-sub{color:var(--muted);margin-bottom:48px;max-width:560px}

/* ============ FEATURE 14: GLOWING SECTION DIVIDERS ============ */
.section-divider{display:flex;justify-content:center;padding:0 24px;margin:-30px 0;
  position:relative}
.section-divider::before{content:'';position:absolute;top:50%;left:10%;right:10%;height:2px;
  background:linear-gradient(90deg,transparent,var(--accent-2),transparent);
  filter:blur(6px);opacity:.6;transform:translateY(-50%)}
.section-divider svg{width:min(900px,90%);height:24px;position:relative;z-index:1}
.section-divider path{fill:none;stroke:url(#divGrad);stroke-width:2.5;
  stroke-dasharray:1200;stroke-dashoffset:1200;transition:stroke-dashoffset 2s ease;
  filter:drop-shadow(0 0 6px var(--accent-2))}
.section-divider.in-view path{stroke-dashoffset:0}

/* ============ REVEAL ============ */
.reveal{opacity:0;transform:translateY(30px);
  transition:opacity .7s var(--tr),transform .7s var(--tr)}
.reveal.show{opacity:1;transform:translateY(0)}
.reveal.d1{transition-delay:.08s}.reveal.d2{transition-delay:.16s}
.reveal.d3{transition-delay:.24s}.reveal.d4{transition-delay:.32s}

/* ============ ABOUT ============ */
.about-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:32px;align-items:start}
@media (max-width:800px){.about-grid{grid-template-columns:1fr}}
.about-card{background:linear-gradient(145deg,var(--card),rgba(168,85,247,.03));
  border:1px solid var(--border);border-radius:22px;padding:32px;
  font-size:1.02rem;line-height:2.1;position:relative;overflow:hidden}
.about-card b{color:var(--accent-2)}
.fun-fact-btn{margin-top:16px;padding:10px 20px;background:var(--bg-3);
  border:1px solid var(--border);border-radius:999px;color:var(--accent-2);
  font-family:inherit;font-size:13px;font-weight:700;cursor:pointer;
  transition:.3s;touch-action:manipulation}
.fun-fact-btn:hover{border-color:var(--accent-2);transform:translateY(-2px);
  box-shadow:0 6px 16px var(--shadow)}
.stats-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.stat{background:var(--card);border:1px solid var(--border);border-radius:16px;
  padding:20px;text-align:center;transition:.3s;position:relative;overflow:hidden}
.stat::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg,var(--accent-1),var(--accent-4));
  transform:scaleX(0);transition:transform .5s;transform-origin:left}
.stat:hover::before{transform:scaleX(1)}
.stat:hover{border-color:var(--border-h);transform:translateY(-4px);
  box-shadow:0 16px 36px var(--shadow)}
.stat-num{font-size:2rem;font-weight:800;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-4));
  -webkit-background-clip:text;background-clip:text;color:transparent;
  font-family:var(--font-mono);line-height:1.1;min-height:1.2em}
.stat-label{font-size:.82rem;color:var(--muted);margin-top:4px}

/* ============ FEATURE 7: GRAPHICAL SKILL CARDS ============ */
.skills-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));
  gap:24px;justify-items:center}
.skill-card{position:relative;width:100%;max-width:160px;padding:22px 16px;
  background:linear-gradient(145deg,var(--card),rgba(168,85,247,.03));
  border:1px solid var(--border);border-radius:22px;text-align:center;
  transition:transform .35s,border-color .35s,box-shadow .35s;
  display:flex;flex-direction:column;align-items:center;gap:14px}
.skill-card:hover{transform:translateY(-6px);border-color:var(--border-h);
  box-shadow:0 20px 44px var(--shadow)}
.skill-ring{width:100px;height:100px;position:relative;flex-shrink:0}
.skill-ring svg{width:100%;height:100%;transform:rotate(-90deg)}
.skill-bg{fill:none;stroke:var(--border);stroke-width:7}
.skill-fg{fill:none;stroke:url(#skillGrad);stroke-width:7;stroke-linecap:round;
  stroke-dasharray:264;stroke-dashoffset:264;transition:stroke-dashoffset 1.4s cubic-bezier(.4,0,.2,1);
  filter:drop-shadow(0 0 6px var(--accent-2))}
.skill-label{position:absolute;inset:0;display:flex;flex-direction:column;
  align-items:center;justify-content:center}
.skill-value{font-family:var(--font-mono);font-size:1.4rem;font-weight:800;
  color:var(--accent-4);line-height:1}
.skill-name{font-size:.9rem;font-weight:700;color:var(--text);margin-top:2px}
.skill-bar{width:100%;height:5px;background:var(--border);border-radius:99px;overflow:hidden}
.skill-bar-fill{height:100%;width:0;background:linear-gradient(90deg,var(--accent-1),var(--accent-3));
  border-radius:99px;transition:width 1.2s cubic-bezier(.4,0,.2,1);
  box-shadow:0 0 8px var(--accent-2)}

/* ============ FEATURE 8: GLOWING TIMELINE ============ */
.timeline{position:relative;padding-inline-start:44px}
.timeline::before{content:'';position:absolute;inset-inline-start:14px;top:0;bottom:0;
  width:2px;background:var(--border);border-radius:2px}
.timeline-fill{position:absolute;inset-inline-start:14px;top:0;width:2px;height:0;
  background:linear-gradient(180deg,var(--accent-1),var(--accent-2),var(--accent-3));
  border-radius:2px;transition:height .3s linear;
  box-shadow:0 0 10px var(--accent-2),0 0 20px var(--accent-2);max-height:100%}
.timeline-item{position:relative;margin-bottom:22px;background:linear-gradient(145deg,var(--card),rgba(168,85,247,.03));
  border:1px solid var(--border);padding:24px;border-radius:18px;
  transition:transform .3s,border-color .3s,box-shadow .3s}
.timeline-item:hover{border-color:var(--border-h);transform:translateX(6px);
  box-shadow:0 16px 36px var(--shadow)}
.timeline-item::before{content:'';position:absolute;inset-inline-start:-40px;top:28px;
  width:16px;height:16px;border-radius:50%;background:var(--accent-2);
  box-shadow:0 0 16px var(--accent-2),0 0 32px var(--accent-2),0 0 0 4px var(--bg);
  animation:timelineDot 2s ease-in-out infinite}
@keyframes timelineDot{0%,100%{box-shadow:0 0 16px var(--accent-2),0 0 32px var(--accent-2),0 0 0 4px var(--bg)}
  50%{box-shadow:0 0 24px var(--accent-2),0 0 48px var(--accent-3),0 0 0 4px var(--bg)}}
.timeline-item h3{font-size:1.05rem;margin-bottom:4px}
.timeline-item .meta{color:var(--accent-4);font-size:.82rem;margin-bottom:10px;
  font-family:var(--font-mono);font-weight:600}
.timeline-item p{color:var(--muted);font-size:.92rem}

/* ============ FEATURE 10: CINEMATIC PROJECT FILTER ============ */
.filters{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:32px}
.filters button{padding:9px 18px;border-radius:999px;background:var(--card);
  border:1px solid var(--border);color:var(--muted);font-family:inherit;
  font-size:13px;font-weight:600;cursor:pointer;transition:.3s;touch-action:manipulation}
.filters button:hover{border-color:var(--accent-2);color:var(--text)}
.filters button.active{background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  color:#fff;border-color:transparent;box-shadow:0 6px 18px rgba(99,102,241,.35)}

/* ============ FEATURE 9 + 11: PROJECT CARDS + IMAGES + FEATURED ============ */
.projects-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));
  gap:24px}
.project-card{background:linear-gradient(145deg,var(--card),rgba(168,85,247,.035));
  border:1px solid var(--border);border-radius:22px;padding:0;position:relative;
  overflow:hidden;cursor:pointer;text-decoration:none;color:inherit;
  display:flex;flex-direction:column;
  transition:transform .4s cubic-bezier(.4,0,.2,1),border-color .35s,box-shadow .35s,
    opacity .35s,scale .35s}
.project-card:hover{border-color:var(--border-h);transform:translateY(-6px);
  box-shadow:0 24px 52px var(--shadow)}
.project-card.card-exit{opacity:0;transform:scale(.94);pointer-events:none}
.project-card.card-hidden{display:none}

/* Project Thumbnail (Feature 9) */
.project-thumb{height:160px;position:relative;overflow:hidden;
  display:grid;place-items:center;font-size:56px;flex-shrink:0;
  border-bottom:1px solid var(--border)}
.project-thumb::before{content:'';position:absolute;inset:0;opacity:.18;
  background-size:24px 24px;
  mix-blend-mode:overlay}
.project-thumb[data-pattern="dots"]::before{
  background-image:radial-gradient(circle,var(--accent-4) 1.5px,transparent 2px)}
.project-thumb[data-pattern="grid"]::before{
  background-image:linear-gradient(var(--accent-4) 1px,transparent 1px),
    linear-gradient(90deg,var(--accent-4) 1px,transparent 1px);
  background-size:24px 24px}
.project-thumb[data-pattern="waves"]::before{
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='40' height='40' viewBox='0 0 40 40'%3E%3Cpath d='M0 20 Q10 10 20 20 T40 20' fill='none' stroke='%2322d3ee' stroke-width='1.5'/%3E%3C/svg%3E")}
.project-thumb[data-pattern="lines"]::before{
  background-image:repeating-linear-gradient(45deg,var(--accent-4) 0 1px,transparent 1px 14px)}
.project-thumb::after{content:'';position:absolute;inset:0;
  background:linear-gradient(120deg,transparent 40%,rgba(255,255,255,.15) 50%,transparent 60%);
  transform:translateX(-100%);transition:transform .8s ease;pointer-events:none}
.project-card:hover .project-thumb::after{transform:translateX(100%)}
.project-thumb .emoji{position:relative;z-index:1;filter:drop-shadow(0 6px 18px rgba(0,0,0,.35))}
.project-content{padding:22px 24px 26px;display:flex;flex-direction:column;gap:10px}
.project-content h3{font-size:1.15rem;font-weight:800}
.project-content p{color:var(--muted);font-size:.92rem;line-height:1.85}
.tags{display:flex;gap:8px;flex-wrap:wrap}
.tag{font-size:.72rem;padding:4px 12px;background:rgba(168,85,247,.12);
  border:1px solid rgba(168,85,247,.3);border-radius:999px;
  color:var(--accent-2);font-family:var(--font-mono);font-weight:600}

/* Featured Project (Feature 11) */
.project-card.featured{grid-column:1/-1;display:grid;
  grid-template-columns:1.2fr 1fr;gap:0;overflow:hidden}
.project-card.featured .project-thumb{height:100%;min-height:280px;
  border-bottom:none;border-inline-end:1px solid var(--border);font-size:96px}
.project-card.featured .project-content{padding:36px;justify-content:center;gap:14px}
.project-card.featured .project-content h3{font-size:1.5rem}
.project-card.featured .project-content p{font-size:1rem}
.project-badge{display:inline-flex;align-items:center;gap:6px;
  padding:5px 12px;border-radius:999px;font-size:11px;font-weight:800;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  color:#fff;letter-spacing:.06em;text-transform:uppercase;
  align-self:flex-start;box-shadow:0 4px 14px rgba(236,72,153,.4)}
@media (max-width:768px){
  .project-card.featured{grid-template-columns:1fr}
  .project-card.featured .project-thumb{height:180px;min-height:0;
    border-inline-end:none;border-bottom:1px solid var(--border);font-size:64px}
  .project-card.featured .project-content{padding:24px}
}

/* ============ FEATURE 12: PROFESSIONAL TESTIMONIAL SLIDER ============ */
.testimonials-slider{position:relative;background:linear-gradient(145deg,var(--card),rgba(168,85,247,.035));
  border:1px solid var(--border);border-radius:24px;padding:48px 40px 80px;
  overflow:hidden;min-height:280px;touch-action:pan-y}
.testimonial{display:none;text-align:center}
.testimonial.active{display:block;animation:tSlide .55s cubic-bezier(.34,1.56,.64,1)}
@keyframes tSlide{from{opacity:0;transform:translateX(var(--dir,40px)) scale(.96)}
  to{opacity:1;transform:none}}
.quote-mark{font-size:64px;color:var(--accent-2);line-height:1;font-family:Georgia,serif;
  margin-bottom:4px;opacity:.45;filter:drop-shadow(0 0 12px var(--accent-2))}
.quote-text{font-size:1.15rem;line-height:2;max-width:680px;margin:0 auto 26px;
  font-weight:500;color:var(--text)}
.testimonial-author{display:flex;align-items:center;gap:14px;justify-content:center}
.author-avatar{width:54px;height:54px;border-radius:50%;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  display:flex;align-items:center;justify-content:center;font-weight:800;color:#fff;
  font-size:20px;box-shadow:0 0 0 3px var(--bg),0 0 0 4px var(--accent-2),
    0 8px 22px rgba(168,85,247,.4);flex-shrink:0}
.author-name{font-weight:700;text-align:start;font-size:1rem}
.author-role{font-size:.85rem;color:var(--muted);text-align:start}
.slider-dots{position:absolute;bottom:24px;left:50%;transform:translateX(-50%);display:flex;gap:10px}
.slider-dots button{width:10px;height:10px;border-radius:50%;border:none;
  background:var(--border);cursor:pointer;transition:.3s;padding:0}
.slider-dots button.active{background:var(--accent-2);box-shadow:0 0 12px var(--accent-2);
  transform:scale(1.35);width:26px;border-radius:99px}
@media (max-width:640px){.testimonials-slider{padding:32px 20px 72px}
  .quote-text{font-size:1rem}.quote-mark{font-size:48px}}

/* ============ FEATURE 13: NEXT-GEN GLASS NAV ============ */
nav{position:fixed;top:20px;left:50%;transform:translateX(-50%);
  background:rgba(13,13,24,.7);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
  border:1px solid var(--border);border-radius:999px;padding:8px 8px 8px 16px;
  z-index:100;display:flex;gap:2px;align-items:center;white-space:nowrap;
  max-width:96vw;overflow-x:auto;transition:all .4s cubic-bezier(.4,0,.2,1);
  box-shadow:0 8px 24px rgba(0,0,0,.2)}
[dir="rtl"] nav{padding:8px 16px 8px 8px}
nav::-webkit-scrollbar{display:none}
nav.shrink{top:10px;padding:6px 6px 6px 12px;box-shadow:0 12px 32px rgba(0,0,0,.3)}
nav a.nav-link{color:var(--muted);text-decoration:none;font-size:13px;font-weight:600;
  padding:8px 14px;border-radius:999px;transition:.3s;flex-shrink:0;position:relative}
nav a.nav-link:hover{color:var(--text);background:var(--border)}
nav a.nav-link.active{color:#fff;background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  box-shadow:0 4px 14px rgba(99,102,241,.35)}

.mobile-nav{display:none;position:fixed;bottom:0;left:0;right:0;z-index:99;
  background:rgba(13,13,24,.92);backdrop-filter:blur(18px);-webkit-backdrop-filter:blur(18px);
  border-top:1px solid var(--border);
  padding:8px 10px calc(8px + env(safe-area-inset-bottom));
  justify-content:space-around;align-items:center}
.mobile-nav a{display:flex;flex-direction:column;align-items:center;gap:2px;
  padding:6px 10px;color:var(--muted);text-decoration:none;font-size:10px;
  border-radius:12px;transition:.25s;flex:1;font-weight:600}
.mobile-nav a .ico{font-size:18px;line-height:1}
.mobile-nav a.active{color:var(--accent-2);background:rgba(168,85,247,.12)}
@media (max-width:768px){
  nav{display:none}
  .mobile-nav{display:flex}
  body{padding-bottom:72px}
}

/* ============ FEATURE 15: ADVANCED COLOR PICKER PANEL ============ */
.customize-btn{position:fixed;inset-inline-start:14px;top:14px;z-index:9996;
  display:flex;align-items:center;gap:8px;padding:8px 14px;
  background:var(--card);border:1px solid var(--border);border-radius:999px;
  backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);cursor:pointer;
  font-family:inherit;font-size:12px;color:var(--text);font-weight:600;transition:.3s;
  box-shadow:0 4px 14px rgba(0,0,0,.15)}
.customize-btn:hover{border-color:var(--accent-2);transform:translateY(-2px);
  box-shadow:0 8px 22px var(--shadow)}
.customize-btn .ico{font-size:16px;display:inline-block;transition:transform .4s}
.customize-btn:active .ico{transform:rotate(180deg)}
@media (max-width:640px){
  .customize-btn{top:auto;bottom:82px;inset-inline-start:10px;padding:8px 12px}
  .customize-btn .label{display:none}
}
.customize-panel{position:fixed;inset-inline-start:14px;top:60px;z-index:9997;
  width:min(300px,calc(100vw - 28px));padding:20px;
  background:var(--bg-2);border:1px solid var(--border);border-radius:20px;
  box-shadow:0 24px 60px rgba(0,0,0,.45);
  opacity:0;visibility:hidden;transform:translateY(-10px) scale(.96);
  transition:opacity .25s,visibility .25s,transform .25s;transform-origin:top left}
[dir="rtl"] .customize-panel{transform-origin:top right}
.customize-panel.open{opacity:1;visibility:visible;transform:translateY(0) scale(1)}
@media (max-width:640px){.customize-panel{top:auto;bottom:136px;inset-inline-start:10px}}
.cp-section{margin-bottom:18px}
.cp-section:last-child{margin-bottom:0}
.cp-label{font-size:11px;color:var(--muted);font-weight:700;letter-spacing:.06em;
  text-transform:uppercase;margin-bottom:10px;display:block}
.cp-themes{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.cp-theme{padding:10px 8px;border-radius:12px;border:1px solid var(--border);
  background:var(--card);color:var(--text);cursor:pointer;font-family:inherit;
  font-size:12px;font-weight:600;transition:.25s;text-align:center;
  display:flex;flex-direction:column;align-items:center;gap:4px;touch-action:manipulation}
.cp-theme:hover{border-color:var(--accent-2);transform:translateY(-2px)}
.cp-theme.active{border-color:var(--accent-2);background:var(--bg-3);
  box-shadow:0 0 0 2px rgba(168,85,247,.25)}
.cp-theme .emoji{font-size:16px;line-height:1}
.cp-palettes{display:grid;grid-template-columns:repeat(7,1fr);gap:8px}
.cp-palette{aspect-ratio:1;border-radius:50%;border:2px solid var(--border);
  cursor:pointer;padding:0;transition:.25s;position:relative;overflow:hidden;
  touch-action:manipulation}
.cp-palette:hover{transform:scale(1.12);border-color:var(--text)}
.cp-palette.active{border-color:#fff;box-shadow:0 0 0 2px var(--accent-2),
  0 0 16px var(--accent-2);transform:scale(1.15)}
.cp-palette.auto{background:linear-gradient(135deg,#555,#888);
  display:grid;place-items:center;font-size:10px;color:#fff;font-weight:700}
.cp-palette.auto::before{content:'AUTO';font-size:8px;font-weight:900;letter-spacing:.02em}

/* ============ FEATURE 16: BIG SIGNATURE IN FOOTER ============ */
footer{position:relative;padding:60px 20px 40px;color:var(--muted);font-size:.9rem;
  border-top:1px solid var(--border);margin-top:60px;text-align:center;overflow:hidden;
  background:linear-gradient(180deg,transparent,rgba(168,85,247,.05))}
.footer-signature{font-family:var(--font-mono);font-size:clamp(4.5rem,20vw,15rem);
  font-weight:900;letter-spacing:-.06em;line-height:.85;color:transparent;
  -webkit-text-stroke:1.5px var(--accent-2);opacity:.16;text-align:center;
  pointer-events:none;user-select:none;margin:0 auto 20px;direction:ltr;
  background:linear-gradient(180deg,var(--accent-2),transparent 90%);
  -webkit-background-clip:text;background-clip:text;
  position:relative;z-index:0}
.footer-content{position:relative;z-index:1}
.footer-heart{color:var(--accent-3);display:inline-block;animation:pulse 1.5s infinite}

/* ============ FEATURE 17: PROFESSIONAL SCROLL PROGRESS ============ */
.scroll-progress{position:fixed;top:0;left:0;right:0;height:4px;z-index:9997;
  background:linear-gradient(90deg,var(--accent-1),var(--accent-2),var(--accent-3),var(--accent-4));
  background-size:200% 100%;animation:shimmerBg 3s linear infinite;
  transform-origin:left;transform:scaleX(0);transition:transform .1s linear;
  box-shadow:0 0 12px var(--accent-2),0 0 24px rgba(168,85,247,.5)}
@keyframes shimmerBg{to{background-position:200% 0}}
.scroll-pct{position:fixed;top:14px;inset-inline-end:14px;z-index:9996;
  padding:6px 12px;border-radius:999px;background:var(--card);
  border:1px solid var(--border);font-family:var(--font-mono);font-size:11px;
  font-weight:700;color:var(--accent-4);backdrop-filter:blur(10px);
  -webkit-backdrop-filter:blur(10px);min-width:52px;text-align:center;
  box-shadow:0 4px 14px rgba(0,0,0,.15)}
@media (max-width:640px){.scroll-pct{display:none}}

/* ============ FEATURE 18: MOUSE FOLLOWER LIGHT ============ */
.mouse-light{position:fixed;top:0;left:0;width:520px;height:520px;pointer-events:none;
  z-index:1;border-radius:50%;
  background:radial-gradient(circle,rgba(168,85,247,.16),rgba(99,102,241,.08) 40%,transparent 65%);
  transform:translate3d(var(--mx,-9999px),var(--my,-9999px),0) translate(-50%,-50%);
  will-change:transform;opacity:0;transition:opacity .4s;
  mix-blend-mode:screen}
@media (hover:none),(pointer:coarse){.mouse-light{display:none}}

/* ============ FEATURE 19: 3D BACK-TO-TOP BUTTON ============ */
.back-to-top{position:fixed;bottom:24px;inset-inline-end:24px;width:54px;height:54px;
  border-radius:50%;background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  color:#fff;border:none;cursor:pointer;font-size:20px;font-weight:700;z-index:99;
  opacity:0;visibility:hidden;transform:translateY(20px) rotateX(-90deg);
  transition:opacity .4s,visibility .4s,transform .5s cubic-bezier(.34,1.56,.64,1),
    box-shadow .4s;box-shadow:0 12px 32px rgba(99,102,241,.5);display:grid;
  place-items:center;perspective:400px;transform-style:preserve-3d}
.back-to-top.show{opacity:1;visibility:visible;transform:translateY(0) rotateX(0)}
.back-to-top:hover{transform:translateY(-4px) rotateX(8deg) scale(1.06);
  box-shadow:0 16px 40px rgba(236,72,153,.55)}
.back-to-top:active{transform:translateY(-2px) scale(.95)}
.back-to-top .ring{position:absolute;inset:-4px;width:62px;height:62px;pointer-events:none;
  transform:rotate(-90deg)}
.back-to-top .ring circle{fill:none;stroke-width:2.5;stroke-linecap:round}
.back-to-top .ring .bg{stroke:rgba(255,255,255,.15)}
.back-to-top .ring .fg{stroke:#fff;stroke-dasharray:157;stroke-dashoffset:157;
  transition:stroke-dashoffset .15s linear;
  filter:drop-shadow(0 0 4px var(--accent-4))}
@media (max-width:768px){.back-to-top{bottom:80px;inset-inline-end:14px;
  width:46px;height:46px;font-size:18px}
  .back-to-top .ring{width:54px;height:54px;inset:-4px}}

/* ============ FEATURE 20: DEDICATED CONTACT SECTION ============ */
#contact{position:relative;overflow:hidden}
#contact::before{content:'';position:absolute;inset:0;pointer-events:none;
  background:radial-gradient(ellipse 60% 80% at 50% 50%,
    rgba(168,85,247,.10),transparent 70%),
    radial-gradient(ellipse 40% 60% at 20% 30%,rgba(99,102,241,.12),transparent 60%),
    radial-gradient(ellipse 40% 60% at 80% 70%,rgba(236,72,153,.10),transparent 60%);
  z-index:-1}
.contact-wrap{display:grid;grid-template-columns:1fr 1.2fr;gap:32px;align-items:start;
  position:relative;z-index:1}
@media (max-width:800px){.contact-wrap{grid-template-columns:1fr}}
.contact-info{display:flex;flex-direction:column;gap:14px}
.contact-link{display:flex;align-items:center;gap:14px;padding:18px 22px;
  background:rgba(13,13,24,.55);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);
  border:1px solid var(--border);border-radius:18px;
  color:var(--text);text-decoration:none;font-weight:600;transition:.35s;
  cursor:pointer;position:relative;overflow:hidden}
.contact-link::before{content:'';position:absolute;inset:0;
  background:linear-gradient(135deg,transparent,rgba(168,85,247,.08),transparent);
  opacity:0;transition:opacity .3s;pointer-events:none}
.contact-link:hover::before{opacity:1}
.contact-link:hover{border-color:var(--accent-2);transform:translateX(6px);
  box-shadow:0 16px 40px var(--shadow)}
.contact-link .icon{width:44px;height:44px;display:flex;align-items:center;
  justify-content:center;background:rgba(168,85,247,.15);border-radius:12px;
  font-size:20px;flex-shrink:0}
.cl-label{font-size:11px;color:var(--muted);letter-spacing:.04em;
  text-transform:uppercase;font-weight:700}
.contact-form{background:rgba(13,13,24,.55);backdrop-filter:blur(16px);
  -webkit-backdrop-filter:blur(16px);border:1px solid var(--border);
  border-radius:22px;padding:32px;display:flex;flex-direction:column;gap:20px;
  box-shadow:0 20px 50px rgba(0,0,0,.15);position:relative;overflow:hidden}
.contact-form::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg,var(--accent-1),var(--accent-2),var(--accent-3));
  background-size:200% 100%;animation:shimmerBg 3s linear infinite}
.field{position:relative}
.field input,.field textarea{width:100%;background:var(--bg-3);border:1px solid var(--border);
  color:var(--text);padding:20px 16px 8px;border-radius:14px;font-family:inherit;
  font-size:14.5px;resize:none;transition:border-color .3s,box-shadow .3s}
.field textarea{min-height:120px}
.field label{position:absolute;inset-inline-start:16px;top:15px;font-size:14px;
  color:var(--muted);pointer-events:none;transition:all .2s;font-weight:500}
.field input:focus,.field textarea:focus{outline:none;border-color:var(--accent-2);
  box-shadow:0 0 0 3px rgba(168,85,247,.15)}
.field input:focus+label,.field input:not(:placeholder-shown)+label,
.field textarea:focus+label,.field textarea:not(:placeholder-shown)+label{
  top:7px;font-size:10.5px;color:var(--accent-4);font-weight:700;
  letter-spacing:.04em;text-transform:uppercase}
.contact-form button[type="submit"]{padding:15px 32px;border-radius:14px;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  color:#fff;border:none;cursor:pointer;font-family:inherit;font-weight:700;font-size:15px;
  transition:.3s;touch-action:manipulation;
  box-shadow:0 8px 24px rgba(99,102,241,.35)}
.contact-form button[type="submit"]:hover:not(:disabled){transform:translateY(-2px);
  box-shadow:0 14px 34px rgba(236,72,153,.45)}
.contact-form button[type="submit"]:disabled{opacity:.6;cursor:wait}
.form-msg{font-size:13.5px;text-align:center;min-height:20px;font-weight:600}
.form-msg.success{color:#10b981}
.form-msg.error{color:#ef4444}
@media (pointer:coarse){.contact-form,.contact-link{backdrop-filter:none;
  -webkit-backdrop-filter:none;background:var(--bg-2)}}

/* ============ MODAL + PALETTE + TERMINAL + TOAST ============ */
.project-modal{border:none;padding:0;background:transparent;max-width:820px;
  width:92vw;max-height:90vh;color:var(--text)}
.project-modal::backdrop{background:rgba(0,0,0,.75);backdrop-filter:blur(8px)}
.modal-content{background:var(--bg-2);border:1px solid var(--border);
  border-radius:22px;padding:32px;position:relative;overflow-y:auto;max-height:90vh}
.modal-close{position:absolute;top:14px;inset-inline-end:14px;width:38px;height:38px;
  border-radius:50%;background:var(--card);border:1px solid var(--border);
  color:var(--text);cursor:pointer;font-size:16px;transition:.3s;z-index:2}
.modal-close:hover{background:var(--accent-3);color:#fff;border-color:transparent}
.modal-hero{height:170px;border-radius:16px;display:flex;align-items:center;
  justify-content:center;font-size:72px;margin-bottom:22px}
.modal-title{font-size:1.6rem;font-weight:800;margin-bottom:10px}
.modal-desc{color:var(--muted);line-height:2;margin-bottom:20px}
.modal-tags{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px}
.modal-links{display:flex;gap:12px;flex-wrap:wrap}
.modal-links a{padding:11px 22px;border-radius:12px;text-decoration:none;
  font-weight:700;font-size:14px;transition:.3s}
.modal-links a.primary{background:linear-gradient(135deg,var(--accent-1),var(--accent-3));color:#fff}
.modal-links a:hover{transform:translateY(-2px)}

.toast-container{position:fixed;bottom:24px;inset-inline-end:24px;z-index:10003;
  display:flex;flex-direction:column;gap:10px;pointer-events:none}
.toast{background:var(--bg-2);border:1px solid var(--border);border-radius:12px;
  padding:14px 20px;font-size:14px;font-weight:600;pointer-events:auto;max-width:340px;
  box-shadow:0 12px 32px var(--shadow);border-inline-start:3px solid var(--accent-2);
  animation:toastIn .35s cubic-bezier(.34,1.56,.64,1)}
@keyframes toastIn{from{opacity:0;transform:translateX(50px) scale(.9)}
  to{opacity:1;transform:none}}
.toast.leaving{animation:toastOut .3s forwards}
@keyframes toastOut{to{opacity:0;transform:translateX(50px)}}
.toast.success{border-inline-start-color:#10b981}
.toast.error{border-inline-start-color:#ef4444}
@media (max-width:640px){.toast-container{bottom:86px;inset-inline:14px}
  .toast{max-width:100%}}

/* ============ MOBILE PERFORMANCE GUARD ============ */
@media (max-width:768px),(pointer:coarse){
  .hero-mesh,.hero-glow{display:none}
  .holo-frame::before,.holo-frame::after{animation-duration:20s}
  .avatar{animation:none}
  .preloader::before{display:none}
  .neon-name{animation:none;
    text-shadow:0 0 8px rgba(168,85,247,.8),0 0 20px rgba(168,85,247,.4)}
  .btn-primary{animation:none;box-shadow:0 6px 18px rgba(99,102,241,.4),
    inset 0 1px 0 rgba(255,255,255,.25)}
  .timeline-item::before{animation:none;
    box-shadow:0 0 12px var(--accent-2),0 0 0 4px var(--bg)}
  .scroll-progress{animation:none;background-size:100% 100%}
  .contact-form::before{animation:none;background-size:100% 100%}
  .project-thumb::after{display:none}
  .section-tag::before{animation:none}
  .footer-heart{animation:none}
  .cursor-blink{animation:none}
  .marquee-inner{animation-duration:80s}
}
@media (max-width:640px){
  section:not(.hero){padding:64px 16px}
  .about-card{padding:22px}
  .stat{padding:16px}.stat-num{font-size:1.6rem}
  .skills-grid{grid-template-columns:repeat(2,1fr);gap:14px}
  .skill-card{padding:16px 10px}
  .skill-ring{width:80px;height:80px}
  .skill-value{font-size:1.1rem}.skill-name{font-size:.78rem}
  .profile-card{padding:26px 20px 22px;max-width:100%}
  .hero h1,.neon-name{font-size:clamp(1.8rem,7vw,2.6rem)}
  .hero-badge{font-size:11px;padding:7px 14px}
  .section-divider{padding:0 12px;margin:-16px 0}
  .project-content{padding:20px}
  .modal-content{padding:22px}
  .customize-panel{padding:16px}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.01ms !important;
    animation-iteration-count:1 !important;transition-duration:.01ms !important}
  .marquee-inner,.avatar,.holo-frame::before,.holo-frame::after,
  .profile-card::before{animation:none !important}
}

/* ============ PRINT ============ */
@media print{
  *{box-shadow:none!important;animation:none!important;transition:none!important}
  body{background:#fff!important;color:#111!important;font-size:11pt}
  .preloader,.scroll-progress,.scroll-pct,nav,.mobile-nav,.customize-btn,
  .customize-panel,.back-to-top,.toast-container,.project-modal,
  .hero-btns,.filters,.contact-form,.section-tag,.section-divider,
  .fun-fact-btn,.marquee,.slider-dots,.footer-signature,.mouse-light,
  .hero-mesh,.hero-glow{display:none!important}
  section:not(.hero){padding:14px 0!important;content-visibility:visible!important}
  .section-title{font-size:14pt!important;color:#111!important}
  .section-title .accent{color:#a855f7!important}
  .about-card,.stat,.timeline-item,.project-card,.testimonials-slider,.contact-link,
  .profile-card{background:#fafafa!important;border:1px solid #ddd!important;
    color:#111!important;page-break-inside:avoid;backdrop-filter:none!important}
  .avatar{background:#a855f7!important;-webkit-print-color-adjust:exact;
    print-color-adjust:exact}
  .neon-name{color:#111!important;text-shadow:none!important}
  .typing-wrap{color:#666!important}
  .testimonial{display:block!important;margin-bottom:10px;text-align:start!important;
    opacity:1!important}
  .author-avatar{background:#a855f7!important;-webkit-print-color-adjust:exact;
    print-color-adjust:exact}
  a{color:#7c3aed!important;text-decoration:none!important}
  .project-card.featured{grid-column:auto!important;display:block!important}
  .project-card.featured .project-thumb{height:80px!important;min-height:0!important;
    border:none!important;font-size:32px!important;border-bottom:1px solid #ddd!important}
  .project-thumb{height:60px!important;font-size:32px!important;background:#f0f0f0!important}
  .project-thumb::before{display:none!important}
}
"""

# ============================================================ HTML TEMPLATE
HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="{{lang}}" dir="{{t.dir}}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#07070d">
<title>{{t.meta_title}}</title>
<meta name="description" content="{{t.meta_desc}}">
<meta name="keywords" content="{{t.meta_keywords}}">
<meta property="og:title" content="{{t.meta_title}}">
<meta property="og:description" content="{{t.meta_desc}}">
<meta property="og:locale" content="{{t.og_locale}}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{{ css|safe }}</style>
</head>
<body data-theme="dark" data-lang="{{lang}}">

<!-- FEATURE 1: Cinematic Preloader -->
<div class="preloader" id="preloader">
  <div class="preloader-name">{{r.name}}</div>
  <div class="preloader-bar"><div class="preloader-fill" id="preloaderFill"></div></div>
</div>

<!-- FEATURE 17: Scroll Progress -->
<div class="scroll-progress" id="scrollProgress"></div>
<div class="scroll-pct" id="scrollPct">0%</div>

<!-- FEATURE 18: Mouse Light -->
<div class="mouse-light" id="mouseLight" aria-hidden="true"></div>

<!-- FEATURE 15: Customize Button + Panel -->
<button class="customize-btn" id="customizeBtn" aria-label="{{t.customize}}">
  <span class="ico">⚙️</span><span class="label">{{t.customize}}</span>
</button>
<div class="customize-panel" id="customizePanel" role="dialog" aria-label="{{t.customize}}">
  <div class="cp-section">
    <span class="cp-label">{{t.theme_label}}</span>
    <div class="cp-themes" id="themeGrid"></div>
  </div>
  <div class="cp-section">
    <span class="cp-label">{{t.palette_label}}</span>
    <div class="cp-palettes" id="paletteGrid"></div>
  </div>
</div>

<!-- FEATURE 13: Next-gen Glass Nav -->
<nav id="nav">
  <a href="#hero" class="nav-link active">{{t.nav_home}}</a>
  <a href="#about" class="nav-link">{{t.nav_about}}</a>
  <a href="#skills" class="nav-link">{{t.nav_skills}}</a>
  <a href="#experience" class="nav-link">{{t.nav_experience}}</a>
  <a href="#projects" class="nav-link">{{t.nav_projects}}</a>
  <a href="#testimonials" class="nav-link">{{t.nav_testimonials}}</a>
  <a href="#contact" class="nav-link">{{t.nav_contact}}</a>
  <a href="?lang={{'en' if lang=='fa' else 'fa'}}" class="nav-link">{{t.lang_switch}}</a>
</nav>
<div class="mobile-nav" id="mobileNav">
  <a href="#hero" data-section="hero" class="active"><span class="ico">🏠</span>{{t.nav_home}}</a>
  <a href="#about" data-section="about"><span class="ico">👤</span>{{t.nav_about}}</a>
  <a href="#skills" data-section="skills"><span class="ico">⚡</span>{{t.nav_skills}}</a>
  <a href="#projects" data-section="projects"><span class="ico">💼</span>{{t.nav_projects}}</a>
  <a href="#contact" data-section="contact"><span class="ico">✉️</span>{{t.nav_contact}}</a>
</div>

<!-- FEATURE 1 + 2 + 3 + 4 + 5: Hero with all effects -->
<section class="hero" id="hero">
  <div class="hero-mesh"></div>
  <div class="hero-glow"></div>
  <div class="hero-badge">
    <span id="greeting">{{t.greeting_morning}}</span>
    <span style="opacity:.4">·</span>
    <span class="live-clock" id="clock">--:--</span>
  </div>
  <div class="profile-card" id="profileCard">
    <div class="holo-frame"><div class="avatar">{{r.initial}}</div></div>
    <h1 class="neon-name">{{r.name}}</h1>
    <div class="typing-wrap"><span id="typing"></span><span class="cursor-blink"></span></div>
  </div>
  <p class="hero-desc">{{r.hero_desc}}</p>
  <div class="hero-btns">
    <a href="#contact" class="btn btn-primary">{{t.btn_contact}}</a>
    <a href="#projects" class="btn btn-ghost">{{t.btn_projects}}</a>
  </div>
</section>

<!-- FEATURE 6: Tech Marquee -->
<div class="marquee" aria-hidden="true">
  <div class="marquee-inner" id="marqueeInner">
    {% for s in r.skills %}<span><b>{{s.name}}</b> {{s.percent}}%</span>{% endfor %}
  </div>
</div>

<!-- ABOUT -->
<section id="about">
  <div class="section-tag">{{t.tag_about}}</div>
  <h2 class="section-title">{{t.title_about}} <span class="accent">{{t.title_about_accent}}</span></h2>
  <p class="section-sub">{{t.sub_about}}</p>
  <div class="about-grid">
    <div class="about-card reveal">
      <p>{{ r.bio|safe }}</p>
      <button class="fun-fact-btn" id="funFactBtn">{{t.btn_fun_fact}}</button>
    </div>
    <div class="stats-grid">
      {% for s in r.stats %}
      <div class="stat reveal d{{loop.index}}">
        <div class="stat-num" data-target="{{s.value}}" data-suffix="{{s.suffix}}">0</div>
        <div class="stat-label">{{ t[s.label_key] }}</div>
      </div>
      {% endfor %}
    </div>
  </div>
</section>

<!-- FEATURE 14: Glowing Divider -->
<div class="section-divider">
  <svg viewBox="0 0 900 24" preserveAspectRatio="none">
    <defs><linearGradient id="divGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="var(--accent-1)"/>
      <stop offset="50%" stop-color="var(--accent-2)"/>
      <stop offset="100%" stop-color="var(--accent-3)"/>
    </linearGradient></defs>
    <path d="M0,12 Q225,0 450,12 T900,12"/>
  </svg>
</div>

<!-- FEATURE 7: Skill Cards -->
<section id="skills">
  <div class="section-tag">{{t.tag_skills}}</div>
  <h2 class="section-title">{{t.title_skills}} <span class="accent">{{t.title_skills_accent}}</span></h2>
  <p class="section-sub">{{t.sub_skills}}</p>
  <div class="skills-grid">
    {% for s in r.skills %}
    <div class="skill-card reveal d{{loop.index}}" data-percent="{{s.percent}}">
      <div class="skill-ring">
        <svg viewBox="0 0 100 100">
          <defs>
            <linearGradient id="skillGrad{{loop.index}}" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0%" stop-color="var(--accent-1)"/>
              <stop offset="100%" stop-color="var(--accent-3)"/>
            </linearGradient>
          </defs>
          <circle class="skill-bg" cx="50" cy="50" r="42"/>
          <circle class="skill-fg" cx="50" cy="50" r="42"
            stroke="url(#skillGrad{{loop.index}})"/>
        </svg>
        <div class="skill-label">
          <div class="skill-value">{{s.percent}}%</div>
        </div>
      </div>
      <div class="skill-name">{{s.name}}</div>
      <div class="skill-bar"><div class="skill-bar-fill"></div></div>
    </div>
    {% endfor %}
  </div>
</section>

<!-- FEATURE 8: Glowing Timeline -->
<section id="experience">
  <div class="section-tag">{{t.tag_experience}}</div>
  <h2 class="section-title">{{t.title_experience}} <span class="accent">{{t.title_experience_accent}}</span></h2>
  <p class="section-sub">{{t.sub_experience}}</p>
  <div class="timeline" id="timeline">
    <div class="timeline-fill" id="timelineFill"></div>
    {% for e in r.experience %}
    <div class="timeline-item reveal d{{loop.index}}">
      <h3>{{e.role}}</h3>
      <div class="meta">{{e.company}} · {{e.date}}</div>
      <p>{{e.desc}}</p>
    </div>
    {% endfor %}
  </div>
</section>

<!-- FEATURES 9 + 10 + 11: Projects -->
<section id="projects">
  <div class="section-tag">{{t.tag_projects}}</div>
  <h2 class="section-title">{{t.title_projects}} <span class="accent">{{t.title_projects_accent}}</span></h2>
  <p class="section-sub">{{t.sub_projects}}</p>
  <div class="filters" id="filters">
    <button class="active" data-filter="all">{{t.filter_all}}</button>
    {% set all_tags = [] %}
    {% for p in r.projects %}{% for tg in p.tags %}
      {% if tg not in all_tags %}{% set _ = all_tags.append(tg) %}{% endif %}
    {% endfor %}{% endfor %}
    {% for tg in all_tags %}<button data-filter="{{tg}}">{{tg}}</button>{% endfor %}
  </div>
  <div class="projects-grid" id="projectsGrid">
    {% for p in r.projects %}
    <article class="project-card {% if p.featured %}featured{% endif %} reveal d{{loop.index}}"
      data-id="{{p.id}}" data-tags="{{p.tags|join(',')}}">
      <div class="project-thumb" data-pattern="{{p.pattern}}"
        style="background:linear-gradient({{p.color}})">
        <span class="emoji">{{p.icon}}</span>
      </div>
      <div class="project-content">
        {% if p.featured %}<span class="project-badge">⭐ {{t.featured_badge}}</span>{% endif %}
        <h3>{{p.name}}</h3>
        <p>{{p.short}}</p>
        <div class="tags">
          {% for tg in p.tags %}<span class="tag">{{tg}}</span>{% endfor %}
        </div>
      </div>
    </article>
    {% endfor %}
  </div>
</section>

<!-- FEATURE 12: Testimonial Slider -->
<section id="testimonials">
  <div class="section-tag">{{t.tag_testimonials}}</div>
  <h2 class="section-title">{{t.title_testimonials}} <span class="accent">{{t.title_testimonials_accent}}</span></h2>
  <p class="section-sub">{{t.sub_testimonials}}</p>
  <div class="testimonials-slider" id="testimonialsSlider">
    {% for tm in r.testimonials %}
    <div class="testimonial {% if loop.first %}active{% endif %}">
      <div class="quote-mark">"</div>
      <p class="quote-text">{{tm.quote}}</p>
      <div class="testimonial-author">
        <div class="author-avatar">{{tm.initial}}</div>
        <div>
          <div class="author-name">{{tm.name}}</div>
          <div class="author-role">{{tm.role}}</div>
        </div>
      </div>
    </div>
    {% endfor %}
    <div class="slider-dots" id="sliderDots">
      {% for tm in r.testimonials %}
        <button class="{% if loop.first %}active{% endif %}"
          data-i="{{loop.index0}}" aria-label="slide {{loop.index}}"></button>
      {% endfor %}
    </div>
  </div>
</section>

<!-- FEATURE 20: Dedicated Contact -->
<section id="contact">
  <div class="section-tag">{{t.tag_contact}}</div>
  <h2 class="section-title">{{t.title_contact}} <span class="accent">{{t.title_contact_accent}}</span></h2>
  <p class="section-sub">{{t.sub_contact}}</p>
  <div class="contact-wrap">
    <div class="contact-info">
      <a class="contact-link" id="copyEmailBtn" href="mailto:{{r.contact.email}}">
        <div class="icon">📧</div>
        <div>
          <div class="cl-label">{{t.contact_email_label}}</div>
          <div>{{r.contact.email}}</div>
        </div>
      </a>
      <a class="contact-link" href="{{r.contact.telegram}}" target="_blank" rel="noopener">
        <div class="icon">✈️</div>
        <div>
          <div class="cl-label">{{t.contact_telegram_label}}</div>
          <div>{{r.contact.telegram_label}}</div>
        </div>
      </a>
      <button class="contact-link" id="shareBtn" type="button">
        <div class="icon">🔗</div>
        <div>
          <div class="cl-label">{{t.btn_share}}</div>
          <div>{{t.toast_copied_url}}</div>
        </div>
      </button>
    </div>
    <form class="contact-form" id="contactForm" novalidate>
      <div class="field">
        <input type="text" id="nameInput" placeholder=" " required maxlength="120"
          autocomplete="name">
        <label for="nameInput">{{t.form_name}}</label>
      </div>
      <div class="field">
        <input type="email" id="emailInput" placeholder=" " required maxlength="200"
          autocomplete="email">
        <label for="emailInput">{{t.form_email}}</label>
      </div>
      <div class="field">
        <textarea id="msgInput" placeholder=" " required maxlength="2000"></textarea>
        <label for="msgInput">{{t.form_message}}</label>
      </div>
      <button type="submit" id="sendBtn">{{t.btn_send}}</button>
      <div class="form-msg" id="formMsg"></div>
    </form>
  </div>
</section>

<!-- FEATURE 16: Big Signature Footer -->
<footer>
  <div class="footer-signature" aria-hidden="true">AMIN</div>
  <div class="footer-content">
    <div>{{t.footer_made}} <span class="footer-heart">♥</span> {{t.footer_by}} {{r.name}}</div>
  </div>
</footer>

<!-- FEATURE 19: 3D Back to Top -->
<button class="back-to-top" id="backToTop" aria-label="{{t.btn_back_top}}">
  <svg class="ring" viewBox="0 0 62 62">
    <circle class="bg" cx="31" cy="31" r="25"/>
    <circle class="fg" id="backTopRing" cx="31" cy="31" r="25"/>
  </svg>
  ↑
</button>

<!-- Project Modal -->
<dialog class="project-modal" id="projectModal">
  <div class="modal-content">
    <button class="modal-close" id="modalClose">✕</button>
    <div class="modal-hero" id="modalHero"></div>
    <h3 class="modal-title" id="modalTitle"></h3>
    <p class="modal-desc" id="modalDesc"></p>
    <div class="modal-tags" id="modalTags"></div>
    <div class="modal-links" id="modalLinks"></div>
  </div>
</dialog>

<div class="toast-container" id="toastContainer"></div>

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
<meta name="theme-color" content="#07070d">
<title>{{t.notfound_title}} | {{r.name}}</title>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;600;700;800;900&family=JetBrains+Mono:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>{{ css|safe }}</style>
<style>
.nf{min-height:100vh;display:flex;flex-direction:column;align-items:center;
  justify-content:center;text-align:center;padding:40px 20px;gap:16px}
.nf-code{font-family:var(--font-mono);font-size:clamp(5rem,20vw,10rem);font-weight:900;
  line-height:1;background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  -webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 0 24px rgba(168,85,247,.45))}
.nf h1{font-size:clamp(1.3rem,3.5vw,2rem);font-weight:800}
.nf p{color:var(--muted);max-width:440px}
.nf a{margin-top:10px;padding:13px 30px;border-radius:14px;text-decoration:none;
  font-weight:700;color:#fff;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  box-shadow:0 8px 24px rgba(99,102,241,.4);transition:transform .25s,box-shadow .3s}
.nf a:hover{transform:translateY(-3px);box-shadow:0 14px 34px rgba(236,72,153,.5)}
</style>
</head>
<body data-theme="dark">
<div class="nf">
  <div class="nf-code">404</div>
  <h1>{{t.notfound_title}}</h1>
  <p>{{t.notfound_desc}}</p>
  <a href="/?lang={{lang}}">{{t.notfound_back}}</a>
</div>
</body>
</html>"""

# ============================================================ JS
MAIN_JS = r"""
(function(){
'use strict';
var D = window.__DATA__ || {};
var T = window.__T__ || {};
var IS_TOUCH = matchMedia('(pointer:coarse)').matches;
var REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;
var LANG = window.__LANG__ || 'fa';

function esc(s){
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
}

/* ---------- Toast ---------- */
var toastBox = document.getElementById('toastContainer');
function toast(msg, kind){
  if (!toastBox || !msg) return;
  var t = document.createElement('div');
  t.className = 'toast' + (kind ? ' ' + kind : '');
  t.textContent = msg;
  toastBox.appendChild(t);
  setTimeout(function(){
    t.classList.add('leaving');
    setTimeout(function(){ t.remove(); }, 320);
  }, 2800);
}

/* ---------- Themes + Palettes (Feature 15) ---------- */
var THEMES = [
  {id:'dark', icon:'🌙', label:'Dark'},
  {id:'light', icon:'☀️', label:'Light'},
  {id:'cyberpunk', icon:'⚡', label:'Cyber'},
  {id:'matrix', icon:'🟢', label:'Matrix'},
  {id:'sunset', icon:'🌅', label:'Sunset'},
  {id:'ocean', icon:'🌊', label:'Ocean'}
];
var PALETTES = [
  {id:'indigo', c1:'#6366f1', c2:'#a855f7', c3:'#ec4899', c4:'#22d3ee'},
  {id:'emerald', c1:'#10b981', c2:'#34d399', c3:'#6ee7b7', c4:'#a7f3d0'},
  {id:'orange', c1:'#f97316', c2:'#fb923c', c3:'#fdba74', c4:'#fed7aa'},
  {id:'rose', c1:'#f43f5e', c2:'#fb7185', c3:'#fda4af', c4:'#fecdd3'},
  {id:'sky', c1:'#0ea5e9', c2:'#38bdf8', c3:'#7dd3fc', c4:'#bae6fd'},
  {id:'violet', c1:'#8b5cf6', c2:'#a78bfa', c3:'#c4b5fd', c4:'#ddd6fe'}
];

var savedTheme = localStorage.getItem('nx_theme') || 'dark';
var savedPalette = localStorage.getItem('nx_palette') || 'auto';

function applyTheme(id){
  document.body.dataset.theme = id;
  try { localStorage.setItem('nx_theme', id); } catch(e){}
  updateThemeUI();
  var meta = document.querySelector('meta[name="theme-color"]');
  if (meta){
    var bg = getComputedStyle(document.body).backgroundColor || '#07070d';
    meta.setAttribute('content', bg);
  }
}
function applyPalette(id){
  try { localStorage.setItem('nx_palette', id); } catch(e){}
  if (id === 'auto'){
    document.body.style.removeProperty('--accent-1');
    document.body.style.removeProperty('--accent-2');
    document.body.style.removeProperty('--accent-3');
    document.body.style.removeProperty('--accent-4');
  } else {
    var p = PALETTES.filter(function(x){ return x.id === id; })[0];
    if (p){
      document.body.style.setProperty('--accent-1', p.c1);
      document.body.style.setProperty('--accent-2', p.c2);
      document.body.style.setProperty('--accent-3', p.c3);
      document.body.style.setProperty('--accent-4', p.c4);
    }
  }
  updatePaletteUI();
}

var themeGrid = document.getElementById('themeGrid');
var paletteGrid = document.getElementById('paletteGrid');

function buildThemeGrid(){
  if (!themeGrid) return;
  themeGrid.innerHTML = '';
  THEMES.forEach(function(t){
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'cp-theme';
    btn.dataset.themeId = t.id;
    btn.innerHTML = '<span class="emoji">' + t.icon + '</span>' + t.label;
    btn.addEventListener('click', function(){
      applyTheme(t.id);
      toast(T.toast_theme || 'Theme changed');
    });
    themeGrid.appendChild(btn);
  });
}
function updateThemeUI(){
  if (!themeGrid) return;
  var cur = document.body.dataset.theme;
  Array.prototype.forEach.call(themeGrid.querySelectorAll('.cp-theme'), function(b){
    b.classList.toggle('active', b.dataset.themeId === cur);
  });
}

function buildPaletteGrid(){
  if (!paletteGrid) return;
  paletteGrid.innerHTML = '';
  var auto = document.createElement('button');
  auto.type = 'button';
  auto.className = 'cp-palette auto';
  auto.dataset.paletteId = 'auto';
  auto.title = T.palette_auto || 'Auto';
  auto.addEventListener('click', function(){
    applyPalette('auto');
    toast(T.toast_palette || 'Color changed');
  });
  paletteGrid.appendChild(auto);
  PALETTES.forEach(function(p){
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'cp-palette';
    b.dataset.paletteId = p.id;
    b.style.background = 'linear-gradient(135deg,' + p.c1 + ',' + p.c3 + ')';
    b.title = p.id;
    b.addEventListener('click', function(){
      applyPalette(p.id);
      toast(T.toast_palette || 'Color changed');
    });
    paletteGrid.appendChild(b);
  });
}
function updatePaletteUI(){
  if (!paletteGrid) return;
  var cur = localStorage.getItem('nx_palette') || 'auto';
  Array.prototype.forEach.call(paletteGrid.querySelectorAll('.cp-palette'), function(b){
    b.classList.toggle('active', b.dataset.paletteId === cur);
  });
}

buildThemeGrid();
buildPaletteGrid();
applyTheme(savedTheme);
applyPalette(savedPalette);
updatePaletteUI();

/* Customize panel toggle */
var customizeBtn = document.getElementById('customizeBtn');
var customizePanel = document.getElementById('customizePanel');
if (customizeBtn && customizePanel){
  customizeBtn.addEventListener('click', function(e){
    e.stopPropagation();
    customizePanel.classList.toggle('open');
  });
  document.addEventListener('click', function(e){
    if (customizePanel.classList.contains('open') &&
        !customizePanel.contains(e.target) && e.target !== customizeBtn){
      customizePanel.classList.remove('open');
    }
  });
  document.addEventListener('keydown', function(e){
    if (e.key === 'Escape') customizePanel.classList.remove('open');
  });
}

/* ---------- Feature 1: Preloader + Hero Reveal ---------- */
var pl = document.getElementById('preloader');
var plFill = document.getElementById('preloaderFill');
function startHeroReveal(){
  document.body.classList.add('hero-ready');
}
if (pl){
  var p = 0;
  var iv = setInterval(function(){
    p += 14 + Math.random() * 16;
    if (p >= 100){ p = 100; clearInterval(iv); }
    if (plFill) plFill.style.width = p + '%';
    if (p >= 100){
      setTimeout(function(){
        pl.classList.add('done');
        startHeroReveal();
        setTimeout(function(){ if (pl && pl.parentNode) pl.remove(); }, 900);
      }, 250);
    }
  }, 120);
  setTimeout(function(){
    if (!pl.classList.contains('done')){
      clearInterval(iv);
      if (plFill) plFill.style.width = '100%';
      pl.classList.add('done');
      startHeroReveal();
      setTimeout(function(){ if (pl && pl.parentNode) pl.remove(); }, 900);
    }
  }, 2600);
} else {
  startHeroReveal();
}

/* ---------- Feature 2: 3D Profile Card Tilt ---------- */
var profileCard = document.getElementById('profileCard');
if (profileCard && !IS_TOUCH && !REDUCED){
  var cardRaf = 0;
  profileCard.addEventListener('pointermove', function(e){
    if (cardRaf) return;
    cardRaf = requestAnimationFrame(function(){
      var r = profileCard.getBoundingClientRect();
      var x = (e.clientX - r.left) / r.width - 0.5;
      var y = (e.clientY - r.top) / r.height - 0.5;
      var rx = y * -12;
      var ry = x * 12;
      profileCard.style.transform =
        'perspective(1000px) rotateX(' + rx + 'deg) rotateY(' + ry +
        'deg) translateZ(10px)';
      cardRaf = 0;
    });
  }, {passive: true});
  profileCard.addEventListener('pointerleave', function(){
    profileCard.style.transform = '';
  });
}

/* ---------- Clock + Greeting ---------- */
function tickClock(){
  var now = new Date();
  var hh = String(now.getHours()).padStart(2, '0');
  var mm = String(now.getMinutes()).padStart(2, '0');
  var clock = document.getElementById('clock');
  if (clock) clock.textContent = hh + ':' + mm;
  var hr = now.getHours();
  var g = T.greeting_morning;
  if (hr >= 12 && hr < 17) g = T.greeting_afternoon;
  else if (hr >= 17 && hr < 21) g = T.greeting_evening;
  else if (hr >= 21 || hr < 5) g = T.greeting_night;
  var el = document.getElementById('greeting');
  if (el) el.textContent = g;
}
tickClock();
setInterval(tickClock, 30000);

/* ---------- Typing Effect ---------- */
var typingEl = document.getElementById('typing');
if (typingEl && D.title_typing && D.title_typing.length){
  var ti = 0, ci = 0, del = false;
  function typeStep(){
    var cur = D.title_typing[ti];
    if (!del){
      ci++;
      typingEl.textContent = cur.slice(0, ci);
      if (ci >= cur.length){ del = true; setTimeout(typeStep, 1700); return; }
    } else {
      ci--;
      typingEl.textContent = cur.slice(0, ci);
      if (ci <= 0){ del = false; ti = (ti + 1) % D.title_typing.length; }
    }
    setTimeout(typeStep, del ? 35 : 75);
  }
  typeStep();
}

/* ---------- Feature 5: Button Ripple on pointer ---------- */
Array.prototype.forEach.call(document.querySelectorAll('.btn'), function(btn){
  btn.addEventListener('pointermove', function(e){
    var r = btn.getBoundingClientRect();
    btn.style.setProperty('--rx', ((e.clientX - r.left) / r.width * 100) + '%');
    btn.style.setProperty('--ry', ((e.clientY - r.top) / r.height * 100) + '%');
  }, {passive: true});
});

/* ---------- Reveal + Counters + Rings + Timeline + Divider ---------- */
var io = new IntersectionObserver(function(entries){
  entries.forEach(function(en){
    if (!en.isIntersecting) return;
    var el = en.target;
    el.classList.add('show');
    if (el.classList.contains('stat-num')) animateCounter(el);
    if (el.classList.contains('skill-card')) animateSkill(el);
    if (el.classList.contains('section-divider')) el.classList.add('in-view');
    io.unobserve(el);
  });
}, {threshold: 0.15, rootMargin: '0px 0px -50px 0px'});
Array.prototype.forEach.call(
  document.querySelectorAll('.reveal, .stat-num, .skill-card, .section-divider'),
  function(el){ io.observe(el); }
);

function animateCounter(el){
  if (el.dataset.done) return;
  el.dataset.done = '1';
  var target = parseInt(el.dataset.target || '0', 10);
  var suffix = el.dataset.suffix || '';
  var start = performance.now(), dur = 1500;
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
  var fg = card.querySelector('.skill-fg');
  var bar = card.querySelector('.skill-bar-fill');
  if (fg){
    var total = 2 * Math.PI * 42;
    fg.style.strokeDasharray = total;
    fg.style.strokeDashoffset = total;
    requestAnimationFrame(function(){
      requestAnimationFrame(function(){
        fg.style.strokeDashoffset = total * (1 - pct / 100);
      });
    });
  }
  if (bar){
    requestAnimationFrame(function(){
      requestAnimationFrame(function(){ bar.style.width = pct + '%'; });
    });
  }
}

/* ---------- Feature 17 + 19 + 8 + 13: scroll handlers ---------- */
var sp = document.getElementById('scrollProgress');
var spPct = document.getElementById('scrollPct');
var nav = document.getElementById('nav');
var btt = document.getElementById('backToTop');
var bttRing = document.getElementById('backTopRing');
var bttTotal = 2 * Math.PI * 25;
var tl = document.getElementById('timeline');
var tlFill = document.getElementById('timelineFill');

var scrollRaf = 0;
function onScroll(){
  var st = scrollY || document.documentElement.scrollTop;
  var h = document.documentElement.scrollHeight - innerHeight;
  var p = h > 0 ? Math.min(1, st / h) : 0;

  if (sp) sp.style.transform = 'scaleX(' + p + ')';
  if (spPct) spPct.textContent = Math.round(p * 100) + '%';
  if (nav) nav.classList.toggle('shrink', st > 60);
  if (btt) btt.classList.toggle('show', st > 400);
  if (bttRing){
    bttRing.style.strokeDasharray = bttTotal;
    bttRing.style.strokeDashoffset = bttTotal * (1 - p);
  }
  if (tl && tlFill){
    var r = tl.getBoundingClientRect();
    var vh = innerHeight;
    var vis = (vh - r.top) / (r.height + vh * 0.4);
    tlFill.style.height = Math.max(0, Math.min(1, vis)) * 100 + '%';
  }
}
addEventListener('scroll', function(){
  if (!scrollRaf){
    scrollRaf = requestAnimationFrame(function(){ onScroll(); scrollRaf = 0; });
  }
}, {passive: true});
onScroll();

if (btt) btt.addEventListener('click', function(){
  scrollTo({top: 0, behavior: REDUCED ? 'auto' : 'smooth'});
});

/* ---------- Nav active section ---------- */
var sections = ['hero','about','skills','experience','projects','testimonials','contact'];
var navLinks = document.querySelectorAll('nav a.nav-link[href^="#"]');
var mobileLinks = document.querySelectorAll('.mobile-nav a[data-section]');

var sectionIO = new IntersectionObserver(function(entries){
  entries.forEach(function(en){
    if (!en.isIntersecting) return;
    var id = en.target.id;
    Array.prototype.forEach.call(navLinks, function(a){
      a.classList.toggle('active', a.getAttribute('href') === '#' + id);
    });
    Array.prototype.forEach.call(mobileLinks, function(a){
      a.classList.toggle('active', a.dataset.section === id);
    });
  });
}, {rootMargin: '-45% 0px -50% 0px', threshold: 0});
sections.forEach(function(id){
  var el = document.getElementById(id);
  if (el) sectionIO.observe(el);
});

/* ---------- Feature 6: Marquee duplication (seamless loop) ---------- */
var marqueeInner = document.getElementById('marqueeInner');
if (marqueeInner && marqueeInner.children.length){
  marqueeInner.innerHTML = marqueeInner.innerHTML + marqueeInner.innerHTML;
}

/* ---------- Feature 10: Project filters ---------- */
var filterBtns = Array.prototype.slice.call(document.querySelectorAll('#filters button'));
var projectCards = Array.prototype.slice.call(document.querySelectorAll('.project-card'));

filterBtns.forEach(function(btn){
  btn.addEventListener('click', function(){
    filterBtns.forEach(function(b){ b.classList.remove('active'); });
    btn.classList.add('active');
    var f = btn.dataset.filter;
    projectCards.forEach(function(card){
      var tags = (card.dataset.tags || '').split(',').map(function(s){ return s.trim(); });
      var match = (f === 'all') || tags.indexOf(f) !== -1;
      if (match){
        card.classList.remove('card-hidden');
        requestAnimationFrame(function(){
          card.classList.remove('card-exit');
        });
      } else {
        card.classList.add('card-exit');
        setTimeout(function(){
          if (card.classList.contains('card-exit')) card.classList.add('card-hidden');
        }, 320);
      }
    });
  });
});

/* ---------- Project Modal (Features 9 + 11) ---------- */
var modal = document.getElementById('projectModal');
var modalHero = document.getElementById('modalHero');
var modalTitle = document.getElementById('modalTitle');
var modalDesc = document.getElementById('modalDesc');
var modalTags = document.getElementById('modalTags');
var modalLinks = document.getElementById('modalLinks');

function closeModal(){
  if (!modal) return;
  if (typeof modal.close === 'function') { if (modal.open) modal.close(); }
  else modal.removeAttribute('open');
}

function openProject(id){
  var list = D.projects || [];
  var p = null;
  for (var i = 0; i < list.length; i++){
    if (list[i].id === id){ p = list[i]; break; }
  }
  if (!p || !modal) return;

  if (modalHero){
    modalHero.style.background =
      'linear-gradient(' + (p.color || '135deg,#6366f1,#ec4899') + ')';
    modalHero.textContent = p.icon || '📦';
  }
  if (modalTitle) modalTitle.textContent = p.name || '';
  if (modalDesc) modalDesc.textContent = p.long || p.short || '';
  if (modalTags){
    modalTags.innerHTML = (p.tags || []).map(function(tg){
      return '<span class="tag">' + esc(tg) + '</span>';
    }).join('');
  }
  if (modalLinks){
    modalLinks.innerHTML = p.demo
      ? '<a class="primary" href="' + esc(p.demo) +
        '" target="_blank" rel="noopener">' + esc(T.modal_visit || 'Visit') + '</a>'
      : '';
  }
  if (typeof modal.showModal === 'function'){
    if (!modal.open) modal.showModal();
  } else {
    modal.setAttribute('open', '');
  }
}

projectCards.forEach(function(card){
  card.setAttribute('role', 'button');
  card.setAttribute('tabindex', '0');
  card.addEventListener('click', function(){ openProject(card.dataset.id); });
  card.addEventListener('keydown', function(e){
    if (e.key === 'Enter' || e.key === ' '){
      e.preventDefault();
      openProject(card.dataset.id);
    }
  });
});

if (modal){
  var modalClose = document.getElementById('modalClose');
  if (modalClose) modalClose.addEventListener('click', closeModal);
  modal.addEventListener('click', function(e){
    if (e.target === modal) closeModal();
  });
}

/* ---------- Feature 12: Testimonial slider ---------- */
var slides = Array.prototype.slice.call(document.querySelectorAll('.testimonial'));
var dots = Array.prototype.slice.call(document.querySelectorAll('#sliderDots button'));
var curSlide = 0;
var slideTimer = null;

function restartAuto(){
  if (slideTimer) clearInterval(slideTimer);
  if (REDUCED || slides.length < 2) return;
  slideTimer = setInterval(function(){
    goSlide(curSlide + 1);
  }, 6000);
}

function goSlide(i, dir){
  if (!slides.length) return;
  var n = slides.length;
  var next = ((i % n) + n) % n;
  if (next === curSlide) return;
  var d = dir || (next > curSlide ? 1 : -1);
  slides[curSlide].classList.remove('active');
  if (dots[curSlide]) dots[curSlide].classList.remove('active');
  curSlide = next;
  slides[curSlide].style.setProperty('--dir', (d > 0 ? '40px' : '-40px'));
  slides[curSlide].classList.add('active');
  if (dots[curSlide]) dots[curSlide].classList.add('active');
  restartAuto();
}

dots.forEach(function(dot, i){
  dot.addEventListener('click', function(){
    goSlide(i, i > curSlide ? 1 : -1);
  });
});

var sliderEl = document.getElementById('testimonialsSlider');
if (sliderEl){
  sliderEl.addEventListener('mouseenter', function(){
    if (slideTimer) clearInterval(slideTimer);
  });
  sliderEl.addEventListener('mouseleave', restartAuto);

  var sx = 0, sy = 0, tracking = false;
  sliderEl.addEventListener('touchstart', function(e){
    if (e.touches.length !== 1) return;
    sx = e.touches[0].clientX;
    sy = e.touches[0].clientY;
    tracking = true;
  }, {passive: true});
  sliderEl.addEventListener('touchend', function(e){
    if (!tracking) return;
    tracking = false;
    var t = e.changedTouches[0];
    var dx = t.clientX - sx;
    var dy = t.clientY - sy;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)){
      var rtl = (document.documentElement.dir === 'rtl');
      var forward = rtl ? (dx > 0) : (dx < 0);
      goSlide(curSlide + (forward ? 1 : -1), forward ? 1 : -1);
    }
  }, {passive: true});
}
restartAuto();

/* ---------- Clipboard helper ---------- */
function legacyCopy(text){
  try {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '-1000px';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    ta.remove();
  } catch(e){}
}
function copyText(text){
  if (navigator.clipboard && navigator.clipboard.writeText){
    return navigator.clipboard.writeText(text).catch(function(){
      legacyCopy(text);
    });
  }
  legacyCopy(text);
  return Promise.resolve();
}

/* ---------- Email copy ---------- */
var copyEmailBtn = document.getElementById('copyEmailBtn');
if (copyEmailBtn){
  copyEmailBtn.addEventListener('click', function(e){
    var email = D.contact && D.contact.email;
    if (!email) return;
    e.preventDefault();
    copyText(email).then(function(){
      toast(T.toast_copied_email || 'Email copied!', 'success');
    });
  });
}

/* ---------- Share ---------- */
var shareBtn = document.getElementById('shareBtn');
if (shareBtn){
  shareBtn.addEventListener('click', function(){
    var url = location.href;
    if (navigator.share){
      navigator.share({title: document.title, url: url}).catch(function(){});
    } else {
      copyText(url).then(function(){
        toast(T.toast_copied_url || 'Link copied!', 'success');
      });
    }
  });
}

/* ---------- Fun fact ---------- */
var funFactBtn = document.getElementById('funFactBtn');
if (funFactBtn && D.fun_facts && D.fun_facts.length){
  var factBox = null;
  funFactBtn.addEventListener('click', function(){
    var fact = D.fun_facts[Math.floor(Math.random() * D.fun_facts.length)];
    if (!factBox){
      factBox = document.createElement('div');
      factBox.className = 'fun-fact-text';
      factBox.style.cssText =
        'margin-top:14px;color:var(--accent-4);font-size:.9rem;' +
        'line-height:1.9;min-height:1.4em;transition:opacity .3s';
      if (funFactBtn.parentNode) funFactBtn.parentNode.appendChild(factBox);
    }
    factBox.style.opacity = '0';
    setTimeout(function(){
      factBox.textContent = fact;
      factBox.style.opacity = '1';
    }, 150);
  });
}

/* ---------- Contact form ---------- */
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

    if (!name || !email || !message ||
        !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)){
      if (formMsg){
        formMsg.textContent = T.form_error || 'Error';
        formMsg.className = 'form-msg error';
      }
      return;
    }

    if (sendBtn){
      sendBtn.disabled = true;
      sendBtn.textContent = T.btn_sending || '...';
    }
    if (formMsg){
      formMsg.textContent = '';
      formMsg.className = 'form-msg';
    }

    fetch('/api/contact', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        name: name, email: email, message: message, lang: LANG
      })
    })
    .then(function(res){ return res.json().catch(function(){ return {ok:false}; }); })
    .then(function(res){
      if (res && res.ok){
        if (formMsg){
          formMsg.textContent = T.form_success || 'OK';
          formMsg.className = 'form-msg success';
        }
        contactForm.reset();
        toast(T.form_success || 'OK', 'success');
      } else {
        if (formMsg){
          formMsg.textContent = (res && res.error) || T.form_error || 'Error';
          formMsg.className = 'form-msg error';
        }
      }
    })
    .catch(function(){
      if (formMsg){
        formMsg.textContent = T.form_network_error || 'Network error';
        formMsg.className = 'form-msg error';
      }
    })
    .then(function(){
      if (sendBtn){
        sendBtn.disabled = false;
        sendBtn.textContent = T.btn_send || 'Send';
      }
    });
  });
}

/* ---------- Feature 18: Mouse follower light ---------- */
var ml = document.getElementById('mouseLight');
if (ml && !IS_TOUCH && !REDUCED){
  var mlRaf = 0, mx = 0, my = 0;
  addEventListener('pointermove', function(e){
    mx = e.clientX;
    my = e.clientY;
    if (!mlRaf){
      mlRaf = requestAnimationFrame(function(){
        ml.style.setProperty('--mx', mx + 'px');
        ml.style.setProperty('--my', my + 'px');
        ml.style.opacity = '1';
        mlRaf = 0;
      });
    }
  }, {passive: true});
  document.addEventListener('mouseleave', function(){
    ml.style.opacity = '0';
  });
}

})();
"""

# ============================================================ ROUTES
def _lang():
    lang = (request.args.get('lang') or 'fa').lower()
    return lang if lang in ALLOWED_LANGS else 'fa'


@app.route("/")
def index():
    lang = _lang()
    return render_template_string(
        HTML_TEMPLATE,
        lang=lang,
        t=TRANSLATIONS[lang],
        r=RESUME[lang],
        css=MAIN_CSS,
        js=MAIN_JS,
    )


@app.route("/favicon.svg")
def favicon():
    return Response(FAVICON_SVG, mimetype="image/svg+xml")


@app.route("/api/contact", methods=["POST"])
def api_contact():
    data = request.get_json(silent=True) or {}
    lang = data.get("lang") if data.get("lang") in ALLOWED_LANGS else "fa"
    errs = CONTACT_ERRORS[lang]

    name = str(data.get("name", "")).strip()[:120]
    email = str(data.get("email", "")).strip()[:200]
    message = str(data.get("message", "")).strip()[:2000]

    if not name or not email or not message:
        return jsonify(ok=False, error=errs["missing"]), 400
    if not EMAIL_RE.match(email):
        return jsonify(ok=False, error=errs["email"]), 400

    try:
        is_new = not MESSAGES_FILE.exists()
        with MESSAGES_FILE.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            if is_new:
                w.writerow(["timestamp", "name", "email", "message"])
            w.writerow([
                datetime.utcnow().isoformat(timespec="seconds"),
                name, email, message,
            ])
    except OSError:
        return jsonify(ok=False, error=errs["save"]), 500

    return jsonify(ok=True, message=TRANSLATIONS[lang]["form_success"])


@app.errorhandler(404)
def _404(_e):
    lang = _lang()
    return render_template_string(
        NOT_FOUND_TEMPLATE,
        lang=lang,
        t=TRANSLATIONS[lang],
        r=RESUME[lang],
        css=MAIN_CSS,
    ), 404


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    host = os.environ.get("HOST", "0.0.0.0")
    app.run(host=host, port=port, debug=os.environ.get("DEBUG", "0") == "1")
