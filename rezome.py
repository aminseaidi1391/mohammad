# -*- coding: utf-8 -*-
"""
رزومه محمد امین سعیدی — نسخه تک‌فایلی
اجرا: pip install flask && python app.py
"""
from flask import (
    Flask, render_template_string, request, jsonify,
    redirect, session, abort, Response
)
import os
import csv
from datetime import datetime
from pathlib import Path

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-change-me')
BASE_URL = os.environ.get('BASE_URL', 'http://localhost:5000').rstrip('/')
MESSAGES_FILE = Path('messages.csv')
ALLOWED_LANGS = ('fa', 'en')


# ============================================================
#  1) داده‌ها و ترجمه‌ها
# ============================================================
TRANSLATIONS = {
    "fa": {
        "dir": "rtl", "nav_home": "خانه", "nav_about": "درباره",
        "nav_skills": "مهارت‌ها", "nav_experience": "تجربه",
        "nav_projects": "پروژه‌ها", "nav_testimonials": "نظرات",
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
        "form_name": "نام شما", "form_email": "ایمیل شما",
        "form_message": "پیام شما...", "form_success": "پیام شما ثبت شد. ممنون!",
        "form_error": "خطا در ارسال", "form_network_error": "خطای شبکه",
        "filter_all": "همه",
        "contact_email_label": "ایمیل", "contact_github_label": "گیت‌هاب",
        "contact_linkedin_label": "لینکدین", "contact_telegram_label": "تلگرام",
        "modal_visit": "مشاهده آنلاین", "modal_github": "مشاهده در گیت‌هاب",
        "modal_close": "بستن",
        "footer_made": "ساخته‌شده با", "footer_by": "توسط",
        "years_exp": "سال تجربه", "projects_done": "پروژه",
        "clients": "مشتری", "commitment": "تعهد",
        "lang_switch": "English",
        "notfound_title": "صفحه پیدا نشد",
        "notfound_desc": "به نظر می‌رسه این آدرس وجود نداره یا حذف شده.",
        "notfound_back": "برگشت به خانه",
    },
    "en": {
        "dir": "ltr", "nav_home": "Home", "nav_about": "About",
        "nav_skills": "Skills", "nav_experience": "Experience",
        "nav_projects": "Projects", "nav_testimonials": "Testimonials",
        "nav_contact": "Contact",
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
        "form_name": "Your name", "form_email": "Your email",
        "form_message": "Your message...", "form_success": "Message sent. Thanks!",
        "form_error": "Send error", "form_network_error": "Network error",
        "filter_all": "All",
        "contact_email_label": "Email", "contact_github_label": "GitHub",
        "contact_linkedin_label": "LinkedIn", "contact_telegram_label": "Telegram",
        "modal_visit": "Visit online", "modal_github": "View on GitHub",
        "modal_close": "Close",
        "footer_made": "Made with", "footer_by": "by",
        "years_exp": "Years exp", "projects_done": "Projects",
        "clients": "Clients", "commitment": "Commitment",
        "lang_switch": "فارسی",
        "notfound_title": "Page not found",
        "notfound_desc": "This address doesn't exist or has been removed.",
        "notfound_back": "Back home",
    },
}

RESUME = {
    "fa": {
        "name": "محمد امین سعیدی", "initial": "م",
        "title_typing": [
            "توسعه‌دهنده بک‌اند 🐍", "متخصص Flask 🌶️",
            "عاشق طراحی وب 🎨", "حل‌کننده مسئله 🧩",
        ],
        "hero_desc": "توسعه‌دهنده وب و علاقه‌مند به ساخت تجربه‌های دیجیتال مدرن. عاشق پایتون، فلاسک و طراحی رابط‌های کاربری زیبا.",
        "bio": "سلام! من <b>محمد امین سعیدی</b> هستم، یک توسعه‌دهنده وب که عاشق حل مسئله با کد است. تجربه کار با <b>Python</b>، <b>Flask</b>، <b>HTML/CSS/JS</b> و پایگاه‌داده‌ها رو دارم و همیشه در حال یادگیری تکنولوژی‌های جدیده‌ام. هدفم ساخت محصولاتیه که هم سریع باشن و هم تجربه‌ی کاربری لذت‌بخشی داشته باشن.",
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
            {"id": "shop", "icon": "🌐", "name": "وب‌سایت فروشگاهی",
             "color": "135deg, #6366f1, #ec4899",
             "short": "فروشگاه آنلاین با Flask و درگاه پرداخت، شامل پنل مدیریت و سبد خرید.",
             "long": "یک فروشگاه اینترنتی کامل با احراز هویت کاربر، سبد خرید، درگاه پرداخت Stripe، پنل مدیریت برای افزودن محصولات و مشاهده سفارشات. طراحی واکنش‌گرا با Tailwind و API RESTful با Flask.",
             "tags": ["Flask", "SQLite", "Python", "Stripe", "Tailwind"],
             "github": "https://github.com/username/shop",
             "demo": "https://shop-demo.example.com"},
            {"id": "dash", "icon": "📊", "name": "داشبورد تحلیلی",
             "color": "135deg, #22d3ee, #6366f1",
             "short": "داشبورد تعاملی با نمودارهای زنده و فیلترهای پویا.",
             "long": "داشبورد مدیریتی برای نمایش داده‌های فروش، ترافیک و کاربران. شامل نمودارهای Chart.js، فیلتر بازه زمانی، خروجی CSV و طراحی دارک/لایت.",
             "tags": ["JavaScript", "Chart.js", "REST API", "CSS Grid"],
             "github": "https://github.com/username/dashboard",
             "demo": "https://dash-demo.example.com"},
            {"id": "bot", "icon": "🤖", "name": "ربات تلگرام",
             "color": "135deg, #a855f7, #22d3ee",
             "short": "ربات هوشمند با پایتون برای پاسخ خودکار و اتصال به سرویس‌های خارجی.",
             "long": "ربات تلگرام با aiogram که به سرویس‌های خارجی متصل می‌شه، پاسخ‌های هوشمند می‌ده، سفارشات رو ثبت می‌کنه و اعلان‌ها رو به ادمین می‌فرسته.",
             "tags": ["Python", "aiogram", "Redis", "PostgreSQL"],
             "github": "https://github.com/username/bot", "demo": ""},
            {"id": "blog", "icon": "✍️", "name": "وبلاگ شخصی",
             "color": "135deg, #ec4899, #a855f7",
             "short": "سیستم مدیریت محتوای سبک با Flask و Markdown.",
             "long": "CMS ساده برای نوشتن و انتشار مقاله با پشتیبانی Markdown، دسته‌بندی، جستجو و کامنت. سرعت بالا و سئوی بهینه با تولید خودکار sitemap.",
             "tags": ["Flask", "Markdown", "SQLite", "SEO"],
             "github": "https://github.com/username/blog",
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
        "contact": {
            "email": "you@example.com",
            "github": "https://github.com/username",
            "github_label": "github.com/username",
            "linkedin": "https://linkedin.com/in/username",
            "linkedin_label": "linkedin.com/in/username",
            "telegram": "https://t.me/username",
            "telegram_label": "@username",
        },
    },
    "en": {
        "name": "Mohammad Amin Saeedi", "initial": "M",
        "title_typing": [
            "Backend Developer 🐍", "Flask Specialist 🌶️",
            "Web Design Lover 🎨", "Problem Solver 🧩",
        ],
        "hero_desc": "Web developer passionate about crafting modern digital experiences. I love Python, Flask, and beautiful user interfaces.",
        "bio": "Hi! I'm <b>Mohammad Amin Saeedi</b>, a web developer who loves solving problems with code. I have experience with <b>Python</b>, <b>Flask</b>, <b>HTML/CSS/JS</b>, and databases, and I'm always learning new technologies. My goal is to build products that are fast and delightful to use.",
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
            {"id": "shop", "icon": "🌐", "name": "E-commerce Website",
             "color": "135deg, #6366f1, #ec4899",
             "short": "Online store with Flask and payment gateway, admin panel, and cart.",
             "long": "A complete online store with user auth, cart, Stripe payment gateway, and admin panel for managing products and orders. Responsive design with Tailwind and RESTful API with Flask.",
             "tags": ["Flask", "SQLite", "Python", "Stripe", "Tailwind"],
             "github": "https://github.com/username/shop",
             "demo": "https://shop-demo.example.com"},
            {"id": "dash", "icon": "📊", "name": "Analytics Dashboard",
             "color": "135deg, #22d3ee, #6366f1",
             "short": "Interactive dashboard with live charts and dynamic filters.",
             "long": "Management dashboard for displaying sales, traffic, and user data. Includes Chart.js charts, date range filter, CSV export, and dark/light design.",
             "tags": ["JavaScript", "Chart.js", "REST API", "CSS Grid"],
             "github": "https://github.com/username/dashboard",
             "demo": "https://dash-demo.example.com"},
            {"id": "bot", "icon": "🤖", "name": "Telegram Bot",
             "color": "135deg, #a855f7, #22d3ee",
             "short": "Smart bot with Python for auto-replies and external services.",
             "long": "Telegram bot using aiogram that connects to external services, provides smart replies, records orders, and sends notifications to the admin.",
             "tags": ["Python", "aiogram", "Redis", "PostgreSQL"],
             "github": "https://github.com/username/bot", "demo": ""},
            {"id": "blog", "icon": "✍️", "name": "Personal Blog",
             "color": "135deg, #ec4899, #a855f7",
             "short": "Lightweight CMS with Flask and Markdown.",
             "long": "Simple CMS for writing and publishing articles with Markdown support, categories, search, and comments. Fast and SEO-optimized with auto-generated sitemap.",
             "tags": ["Flask", "Markdown", "SQLite", "SEO"],
             "github": "https://github.com/username/blog",
             "demo": "https://blog.example.com"},
        ],
        "testimonials": [
            {"quote": "Working with Mohammad Amin was fantastic. The code he delivered was clean, readable, and well-documented. We'll definitely work together again.",
             "name": "Ali Rezaei", "role": "CTO, Startup B", "initial": "A"},
            {"quote": "High precision, deadline commitment, and creative problem solving. Exactly what every team needs.",
             "name": "Sara Mohammadi", "role": "Product Manager, Company A", "initial": "S"},
            {"quote": "Best collaboration experience I've had so far. Deep understanding of Flask and UI design.",
             "name": "Reza Karimi", "role": "Founder, Gamma Agency", "initial": "R"},
        ],
        "contact": {
            "email": "you@example.com",
            "github": "https://github.com/username",
            "github_label": "github.com/username",
            "linkedin": "https://linkedin.com/in/username",
            "linkedin_label": "linkedin.com/in/username",
            "telegram": "https://t.me/username",
            "telegram_label": "@username",
        },
    },
}


# ============================================================
#  2) فاویکون SVG
# ============================================================
FAVICON_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#6366f1"/><stop offset="50%" stop-color="#a855f7"/>
<stop offset="100%" stop-color="#ec4899"/></linearGradient></defs>
<circle cx="32" cy="32" r="30" fill="url(#g)"/>
<text x="32" y="43" text-anchor="middle" font-family="Vazirmatn,Arial,sans-serif"
font-size="32" font-weight="900" fill="#fff">M</text></svg>'''


# ============================================================
#  3) CSS
# ============================================================
MAIN_CSS = r"""
:root{
  --accent-1:#6366f1;--accent-2:#a855f7;--accent-3:#ec4899;--accent-4:#22d3ee;
  --tr:cubic-bezier(.4,0,.2,1);
  --font-body:'Vazirmatn',system-ui,sans-serif;
  --font-mono:'JetBrains Mono',monospace;
}
[data-theme="dark"]{
  --bg:#07070d;--bg-2:#0d0d18;--bg-3:#12121f;--text:#e5e7eb;--muted:#94a3b8;
  --border:rgba(255,255,255,.08);--border-h:rgba(168,85,247,.5);
  --card:rgba(255,255,255,.03);--shadow:rgba(99,102,241,.15);
}
[data-theme="light"]{
  --bg:#fafbff;--bg-2:#fff;--bg-3:#f1f5f9;--text:#0f172a;--muted:#64748b;
  --border:rgba(0,0,0,.08);--border-h:rgba(147,51,234,.5);
  --card:rgba(0,0,0,.02);--shadow:rgba(99,102,241,.12);
}
*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:var(--font-body);background:var(--bg);color:var(--text);
  overflow-x:hidden;line-height:1.9;
  transition:background .5s var(--tr),color .5s var(--tr)}
::-webkit-scrollbar{width:10px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,var(--accent-1),var(--accent-3));border-radius:10px}
::selection{background:var(--accent-2);color:#fff}

.noise{position:fixed;inset:0;z-index:9998;pointer-events:none;opacity:.03;
  background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.particles{position:fixed;inset:0;z-index:-1;pointer-events:none}

.preloader{position:fixed;inset:0;z-index:10000;background:var(--bg);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;
  transition:opacity .8s var(--tr),visibility .8s}
.preloader.done{opacity:0;visibility:hidden}
.preloader-name{font-size:clamp(1.4rem,4vw,2rem);font-weight:900;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-2),var(--accent-4));
  -webkit-background-clip:text;background-clip:text;color:transparent;
  animation:pulse 1.5s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
.preloader-bar{width:200px;height:3px;background:var(--border);border-radius:3px;overflow:hidden}
.preloader-fill{height:100%;width:0;background:linear-gradient(90deg,var(--accent-1),var(--accent-3));transition:width .1s linear}
.preloader-percent{font-family:var(--font-mono);font-size:13px;color:var(--muted)}

.cursor-dot,.cursor-ring{position:fixed;top:0;left:0;pointer-events:none;
  z-index:9999;border-radius:50%;mix-blend-mode:difference}
.cursor-dot{width:6px;height:6px;background:#fff;transform:translate(-50%,-50%)}
.cursor-ring{width:34px;height:34px;border:1.5px solid rgba(255,255,255,.6);
  transform:translate(-50%,-50%);transition:width .3s,height .3s,border-color .3s}
.cursor-ring.hover{width:60px;height:60px;border-color:#fff}
@media (pointer:coarse),(hover:none){.cursor-dot,.cursor-ring{display:none}}

.scroll-progress{position:fixed;top:0;left:0;right:0;height:3px;z-index:9997;
  background:linear-gradient(90deg,var(--accent-1),var(--accent-2),var(--accent-3));
  transform-origin:right;transform:scaleX(0)}

nav{position:fixed;top:20px;left:50%;transform:translateX(-50%);
  background:var(--card);backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
  border:1px solid var(--border);border-radius:999px;padding:8px 8px 8px 16px;
  z-index:100;display:flex;gap:2px;align-items:center;white-space:nowrap;
  flex-wrap:nowrap;max-width:96vw;overflow-x:auto}
nav::-webkit-scrollbar{display:none}
nav a.nav-link{color:var(--muted);text-decoration:none;font-size:13px;
  font-weight:500;padding:8px 12px;border-radius:999px;transition:.3s var(--tr)}
nav a.nav-link:hover{color:var(--text);background:var(--border)}
nav a.nav-link.active{color:#fff;background:linear-gradient(135deg,var(--accent-1),var(--accent-3))}
.theme-toggle{background:var(--card);border:1px solid var(--border);
  width:38px;height:38px;border-radius:50%;cursor:pointer;font-size:16px;
  display:flex;align-items:center;justify-content:center;transition:.3s;
  color:var(--text);flex-shrink:0}
.theme-toggle:hover{border-color:var(--accent-2);transform:rotate(20deg)}

.section-dots{position:fixed;right:24px;top:50%;transform:translateY(-50%);
  z-index:90;display:flex;flex-direction:column;gap:14px}
.section-dots a{width:10px;height:10px;border-radius:50%;background:var(--border);
  transition:.4s var(--tr);position:relative}
.section-dots a.active{background:var(--accent-2);box-shadow:0 0 12px var(--accent-2);transform:scale(1.3)}
.section-dots a::after{content:attr(data-label);position:absolute;right:22px;top:50%;
  transform:translateY(-50%) translateX(6px);font-size:11px;color:var(--muted);
  background:var(--bg-3);padding:3px 8px;border-radius:6px;border:1px solid var(--border);
  white-space:nowrap;opacity:0;pointer-events:none;transition:.3s}
.section-dots a:hover::after{opacity:1;transform:translateY(-50%) translateX(0)}
@media (max-width:900px){.section-dots{display:none}}

.hero{min-height:100vh;display:flex;flex-direction:column;
  align-items:center;justify-content:center;text-align:center;
  padding:130px 20px 60px;position:relative;overflow:hidden}
.hero-glow{position:absolute;width:700px;height:700px;border-radius:50%;
  background:radial-gradient(circle,rgba(99,102,241,.25),transparent 60%);
  top:20%;left:50%;transform:translateX(-50%);filter:blur(60px);
  pointer-events:none;z-index:-1;animation:glow 6s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:.6;transform:translateX(-50%) scale(1)}
  50%{opacity:1;transform:translateX(-50%) scale(1.15)}}

.avatar-wrap{position:relative;margin-bottom:32px;animation:float 5s ease-in-out infinite}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-12px)}}
.avatar{width:150px;height:150px;border-radius:50%;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  display:flex;align-items:center;justify-content:center;
  font-size:58px;font-weight:900;color:#fff;position:relative;z-index:1}
.avatar-wrap::before{content:'';position:absolute;inset:-6px;border-radius:50%;
  background:conic-gradient(from 0deg,var(--accent-1),var(--accent-2),var(--accent-3),var(--accent-4),var(--accent-1));
  animation:rotate 4s linear infinite;z-index:0;filter:blur(2px)}
@keyframes rotate{to{transform:rotate(360deg)}}
.avatar-wrap::after{content:'';position:absolute;inset:-3px;border-radius:50%;background:var(--bg);z-index:0}

.hero h1{font-size:clamp(2.5rem,6.5vw,5rem);font-weight:900;line-height:1.15;
  background:linear-gradient(135deg,var(--text) 0%,var(--accent-2) 50%,var(--accent-4) 100%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  margin-bottom:16px;position:relative;z-index:1}
.typing{font-size:clamp(1.05rem,2.5vw,1.5rem);color:var(--accent-4);
  min-height:2em;font-weight:500;font-family:var(--font-mono),var(--font-body)}
.cursor-blink{display:inline-block;width:2px;height:1.1em;background:var(--accent-4);
  margin-inline-start:4px;vertical-align:middle;animation:blink 1s infinite}
@keyframes blink{0%,50%{opacity:1}51%,100%{opacity:0}}
.hero-desc{color:var(--muted);max-width:640px;margin:22px auto 36px;font-size:1.05rem}
.hero-btns{display:flex;gap:14px;flex-wrap:wrap;justify-content:center}

.btn{display:inline-flex;align-items:center;gap:8px;padding:14px 32px;
  border-radius:14px;text-decoration:none;font-weight:600;font-size:15px;
  border:none;cursor:pointer;font-family:inherit;position:relative;overflow:hidden;
  transition:transform .4s var(--tr),box-shadow .4s,background .3s}
.btn-primary{background:linear-gradient(135deg,var(--accent-1),var(--accent-3));color:#fff;
  box-shadow:0 10px 30px rgba(99,102,241,.4)}
.btn-primary:hover{box-shadow:0 18px 48px rgba(236,72,153,.55)}
.btn-ghost{border:1px solid var(--border);color:var(--text);background:var(--card)}
.btn-ghost:hover{background:var(--bg-3);border-color:var(--accent-2)}

section:not(.hero){max-width:1140px;margin:0 auto;padding:110px 24px;position:relative}
.section-tag{display:inline-flex;align-items:center;gap:8px;
  font-family:var(--font-mono);font-size:12px;color:var(--accent-4);
  padding:5px 12px;border:1px solid var(--border);border-radius:999px;margin-bottom:16px}
.section-tag::before{content:'';width:6px;height:6px;border-radius:50%;
  background:var(--accent-4);box-shadow:0 0 10px var(--accent-4);animation:pulse 1.5s infinite}
.section-title{font-size:clamp(1.8rem,4.2vw,2.6rem);font-weight:800;margin-bottom:8px}
.section-title .scramble{color:var(--accent-2)}
.section-sub{color:var(--muted);margin-bottom:56px;max-width:560px}

.reveal{opacity:0;transform:translateY(40px);
  transition:opacity .9s var(--tr),transform .9s var(--tr)}
.reveal.show{opacity:1;transform:translateY(0)}
.reveal.d1{transition-delay:.1s}.reveal.d2{transition-delay:.2s}.reveal.d3{transition-delay:.3s}

.about-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:start}
@media (max-width:800px){.about-grid{grid-template-columns:1fr}}
.about-card{background:var(--card);border:1px solid var(--border);
  border-radius:22px;padding:36px;font-size:1.02rem;line-height:2.1;
  position:relative;overflow:hidden}
.about-card b{color:var(--accent-2)}
.about-card::before{content:'';position:absolute;top:0;right:0;width:120px;height:120px;
  background:radial-gradient(circle,var(--accent-1),transparent 70%);opacity:.15;filter:blur(20px)}
.stats-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.stat{background:var(--card);border:1px solid var(--border);border-radius:16px;
  padding:22px;text-align:center;transition:.4s var(--tr)}
.stat:hover{border-color:var(--border-h);transform:translateY(-4px);box-shadow:0 20px 40px var(--shadow)}
.stat-num{font-size:2rem;font-weight:800;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-4));
  -webkit-background-clip:text;background-clip:text;color:transparent;
  font-family:var(--font-mono)}
.stat-label{font-size:.85rem;color:var(--muted);margin-top:4px}

.skills-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));
  gap:28px;justify-items:center}
.skill-ring{width:140px;height:140px;position:relative;cursor:pointer;transition:transform .4s var(--tr)}
.skill-ring:hover{transform:scale(1.08)}
.skill-ring svg{width:100%;height:100%;transform:rotate(-90deg)}
.skill-bg{fill:none;stroke:var(--border);stroke-width:6}
.skill-fg{fill:none;stroke:url(#skillGrad);stroke-width:6;stroke-linecap:round;
  transition:stroke-dashoffset .1s;filter:drop-shadow(0 0 6px var(--accent-2))}
.skill-label{position:absolute;inset:0;display:flex;flex-direction:column;
  align-items:center;justify-content:center;text-align:center}
.skill-name{font-weight:600;font-size:.85rem}
.skill-value{font-family:var(--font-mono);font-size:1.1rem;font-weight:700;
  color:var(--accent-4);margin-top:2px}

.timeline{position:relative;padding-inline-start:40px}
.timeline::before{content:'';position:absolute;inset-inline-start:12px;top:0;bottom:0;
  width:2px;background:linear-gradient(180deg,var(--accent-1),var(--accent-2),var(--accent-3));border-radius:2px}
.timeline-item{position:relative;margin-bottom:24px;background:var(--card);
  border:1px solid var(--border);padding:26px;border-radius:18px;transition:.4s var(--tr)}
.timeline-item:hover{border-color:var(--border-h);transform:translateX(6px);
  box-shadow:0 20px 40px var(--shadow)}
.timeline-item::before{content:'';position:absolute;inset-inline-start:-36px;top:30px;
  width:16px;height:16px;border-radius:50%;background:var(--accent-2);
  box-shadow:0 0 20px var(--accent-2),0 0 40px var(--accent-2);animation:pulse 2s infinite}
.timeline-item h3{font-size:1.1rem;margin-bottom:4px}
.timeline-item .meta{color:var(--accent-4);font-size:.85rem;
  margin-bottom:12px;font-family:var(--font-mono)}
.timeline-item p{color:var(--muted);font-size:.95rem}

.filters{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:36px}
.filters button{padding:8px 18px;border-radius:999px;background:var(--card);
  border:1px solid var(--border);color:var(--muted);font-family:inherit;
  font-size:13.5px;font-weight:500;cursor:pointer;transition:.3s var(--tr)}
.filters button:hover{border-color:var(--accent-2);color:var(--text)}
.filters button.active{background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  color:#fff;border-color:transparent}

.projects-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px}
.project-card{background:var(--card);border:1px solid var(--border);
  border-radius:22px;padding:30px;position:relative;overflow:hidden;
  cursor:pointer;text-decoration:none;color:inherit;display:block;
  transform-style:preserve-3d;will-change:transform;
  transition:transform .4s var(--tr),border-color .4s,box-shadow .4s,opacity .3s}
.project-card:hover{border-color:var(--border-h);box-shadow:0 30px 60px var(--shadow)}
.project-card::after{content:'';position:absolute;inset:0;
  background:radial-gradient(400px circle at var(--mx,50%) var(--my,50%),rgba(168,85,247,.15),transparent 60%);
  opacity:0;transition:opacity .4s;pointer-events:none;border-radius:inherit}
.project-card:hover::after{opacity:1}
.proj-icon{width:52px;height:52px;display:flex;align-items:center;
  justify-content:center;font-size:24px;border-radius:14px;margin-bottom:18px}
.project-card h3{font-size:1.18rem;margin-bottom:10px;position:relative}
.project-card p{color:var(--muted);font-size:.94rem;margin-bottom:18px;position:relative}
.tags{display:flex;gap:8px;flex-wrap:wrap;position:relative}
.tag{font-size:.75rem;padding:4px 12px;background:rgba(168,85,247,.12);
  border:1px solid rgba(168,85,247,.3);border-radius:999px;
  color:var(--accent-2);font-family:var(--font-mono)}

.testimonials-slider{position:relative;background:var(--card);
  border:1px solid var(--border);border-radius:22px;
  padding:48px 40px 80px;overflow:hidden;min-height:260px}
.testimonial{display:none;text-align:center;animation:fadeIn .5s var(--tr)}
.testimonial.active{display:block}
@keyframes fadeIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
.quote-mark{font-size:64px;color:var(--accent-2);line-height:1;
  font-family:Georgia,serif;margin-bottom:8px;opacity:.5}
.quote-text{font-size:1.15rem;line-height:2;max-width:700px;margin:0 auto 28px}
.testimonial-author{display:flex;align-items:center;gap:14px;justify-content:center}
.author-avatar{width:52px;height:52px;border-radius:50%;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  display:flex;align-items:center;justify-content:center;
  font-weight:700;color:#fff;font-size:20px}
.author-name{font-weight:600;text-align:start}
.author-role{font-size:.85rem;color:var(--muted);text-align:start}
.slider-dots{position:absolute;bottom:24px;left:50%;transform:translateX(-50%);
  display:flex;gap:10px}
.slider-dots button{width:10px;height:10px;border-radius:50%;
  border:none;background:var(--border);cursor:pointer;transition:.3s var(--tr);padding:0}
.slider-dots button.active{background:var(--accent-2);
  box-shadow:0 0 10px var(--accent-2);transform:scale(1.3)}

.contact-wrap{display:grid;grid-template-columns:1fr 1.2fr;gap:40px;align-items:start}
@media (max-width:800px){.contact-wrap{grid-template-columns:1fr}}
.contact-info{display:flex;flex-direction:column;gap:14px}
.contact-link{display:flex;align-items:center;gap:14px;padding:18px 24px;
  background:var(--card);border:1px solid var(--border);border-radius:16px;
  color:var(--text);text-decoration:none;font-weight:500;transition:.4s var(--tr)}
.contact-link:hover{border-color:var(--accent-2);transform:translateX(6px);
  box-shadow:0 16px 36px var(--shadow)}
.contact-link .icon{width:40px;height:40px;display:flex;align-items:center;
  justify-content:center;background:rgba(168,85,247,.15);border-radius:10px;font-size:18px}
.cl-label{font-size:12px;color:var(--muted)}
.contact-form{background:var(--card);border:1px solid var(--border);
  border-radius:22px;padding:32px;display:flex;flex-direction:column;gap:16px}
.contact-form input,.contact-form textarea{background:var(--bg-3);
  border:1px solid var(--border);color:var(--text);padding:14px 16px;
  border-radius:12px;font-family:inherit;font-size:14px;resize:none;
  transition:.3s var(--tr)}
.contact-form input:focus,.contact-form textarea:focus{outline:none;
  border-color:var(--accent-2);box-shadow:0 0 0 3px rgba(168,85,247,.15)}
.contact-form textarea{min-height:130px}
.contact-form button{padding:14px 32px;border-radius:12px;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  color:#fff;border:none;cursor:pointer;font-family:inherit;
  font-weight:600;font-size:15px;transition:.4s var(--tr)}
.contact-form button:hover:not(:disabled){transform:translateY(-2px);
  box-shadow:0 16px 36px rgba(236,72,153,.4)}
.contact-form button:disabled{opacity:.6;cursor:wait}
.form-msg{font-size:14px;text-align:center;min-height:20px}
.form-msg.success{color:#10b981}.form-msg.error{color:#ef4444}

footer{text-align:center;padding:50px 20px;color:var(--muted);
  font-size:.9rem;border-top:1px solid var(--border);margin-top:60px}
footer .heart{color:var(--accent-3);display:inline-block;animation:pulse 1.5s infinite}

.back-to-top{position:fixed;bottom:30px;left:30px;width:48px;height:48px;
  border-radius:50%;background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  color:#fff;border:none;cursor:pointer;font-size:20px;font-weight:700;
  z-index:99;opacity:0;visibility:hidden;transform:translateY(20px);
  transition:.4s var(--tr);box-shadow:0 10px 30px rgba(99,102,241,.5)}
.back-to-top.show{opacity:1;visibility:visible;transform:translateY(0)}
.back-to-top:hover{transform:translateY(-4px);box-shadow:0 18px 40px rgba(236,72,153,.6)}
@media (max-width:640px){.back-to-top{bottom:20px;left:20px;width:44px;height:44px}}

.project-modal{border:none;padding:0;background:transparent;max-width:900px;
  width:90vw;max-height:90vh;color:var(--text)}
.project-modal::backdrop{background:rgba(0,0,0,.7);backdrop-filter:blur(6px)}
.project-modal .modal-content{background:var(--bg-2);border:1px solid var(--border);
  border-radius:22px;padding:40px;position:relative;overflow-y:auto;max-height:90vh}
.project-modal .modal-close{position:absolute;top:16px;inset-inline-end:16px;
  width:38px;height:38px;border-radius:50%;background:var(--card);
  border:1px solid var(--border);color:var(--text);cursor:pointer;
  font-size:16px;transition:.3s;z-index:2}
.project-modal .modal-close:hover{background:var(--accent-3);color:#fff;border-color:transparent}
.modal-hero{height:180px;border-radius:16px;display:flex;align-items:center;
  justify-content:center;font-size:72px;margin-bottom:24px}
.modal-title{font-size:1.8rem;font-weight:800;margin-bottom:12px}
.modal-desc{color:var(--muted);line-height:2;margin-bottom:24px}
.modal-tags{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:24px}
.modal-links{display:flex;gap:12px;flex-wrap:wrap}
.modal-links a{padding:11px 22px;border-radius:12px;text-decoration:none;
  font-weight:600;font-size:14px;transition:.3s var(--tr)}
.modal-links a.primary{background:linear-gradient(135deg,var(--accent-1),var(--accent-3));color:#fff}
.modal-links a.ghost{background:var(--card);border:1px solid var(--border);color:var(--text)}
.modal-links a:hover{transform:translateY(-2px)}

.nf-body{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:40px 20px}
.nf-wrap{text-align:center;max-width:500px}
.nf-code{font-size:clamp(6rem,20vw,12rem);font-weight:900;line-height:1;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  -webkit-background-clip:text;background-clip:text;color:transparent;margin-bottom:12px}
.nf-wrap h1{font-size:1.6rem;margin-bottom:12px}
.nf-wrap p{color:var(--muted);margin-bottom:32px}

@media (max-width:640px){
  nav{top:10px;padding:6px 6px 6px 10px}
  nav a.nav-link{font-size:11px;padding:6px 8px}
  .theme-toggle{width:32px;height:32px;font-size:13px}
  section:not(.hero){padding:70px 16px}
  .about-card{padding:24px}
  .avatar{width:120px;height:120px;font-size:46px}
  .testimonials-slider{padding:32px 20px 70px}
  .quote-text{font-size:1rem}
  .project-modal .modal-content{padding:24px}
}

@media print{
  @page{margin:1.5cm}
  *{box-shadow:none!important;text-shadow:none!important;
    animation:none!important;transition:none!important}
  body{background:#fff!important;color:#111!important;font-size:11pt;line-height:1.6}
  .noise,.particles,.scroll-progress,.cursor-dot,.cursor-ring,.preloader,
  nav,.section-dots,.back-to-top,.theme-toggle,.hero-glow,.hero-btns,
  .filters,.contact-form,.section-tag,#downloadPdfBtn,.modal-close,
  .slider-dots,.project-card::after,.timeline-item::before,.testimonials-slider{
    display:none!important}
  .hero{min-height:auto!important;padding:0 0 20px!important;text-align:center}
  .avatar-wrap{animation:none!important;margin:0 auto 12px!important;width:90px;height:90px}
  .avatar{width:90px!important;height:90px!important;font-size:36px!important;
    background:#a855f7!important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .avatar-wrap::before,.avatar-wrap::after{display:none!important}
  .hero h1{font-size:24pt!important;color:#111!important;background:none!important;
    -webkit-text-fill-color:#111!important;margin-bottom:6px!important}
  .typing{color:#666!important;font-size:12pt!important;min-height:auto!important}
  .hero-desc{color:#444!important;font-size:10pt!important;margin:8px 0 12px!important}
  section:not(.hero){padding:14px 0!important;max-width:100%!important;
    page-break-inside:avoid;border-top:1px solid #ddd}
  .section-title{font-size:14pt!important;color:#111!important;margin-bottom:6px!important}
  .section-title .scramble{color:#a855f7!important}
  .section-sub{color:#666!important;margin-bottom:10px!important;font-size:9pt!important}
  .about-card{background:#f9f9f9!important;border:1px solid #ddd!important;
    color:#111!important;padding:12px!important;font-size:10pt!important}
  .about-card b{color:#7c3aed!important}
  .about-grid{display:block!important}
  .stats-grid{display:flex!important;gap:8px!important;margin-top:10px!important}
  .stat{flex:1!important;padding:8px!important;border:1px solid #ddd!important;
    background:#fafafa!important}
  .stat-num{font-size:14pt!important;color:#7c3aed!important;
    background:none!important;-webkit-text-fill-color:#7c3aed!important}
  .stat-label{font-size:8pt!important;color:#666!important}
  .skills-grid{display:flex!important;flex-wrap:wrap!important;gap:8px!important}
  .skill-ring{width:auto!important;height:auto!important;background:#f5f5f5!important;
    padding:4px 12px!important;border-radius:8px!important;border:1px solid #ddd}
  .skill-ring svg{display:none!important}
  .skill-label{position:static!important;display:block!important;text-align:start!important}
  .skill-name{font-size:9pt!important;color:#111!important}
  .skill-value{font-size:9pt!important;color:#7c3aed!important;display:inline!important;
    margin-inline-start:4px}
  .timeline{padding-inline-start:14px!important}
  .timeline::before{background:#a855f7!important;-webkit-print-color-adjust:exact}
  .timeline-item{background:#fafafa!important;border:1px solid #ddd!important;
    padding:10px 14px!important;margin-bottom:8px!important;color:#111!important;
    page-break-inside:avoid}
  .timeline-item h3{font-size:11pt!important;color:#111!important}
  .timeline-item .meta{color:#7c3aed!important;font-size:8.5pt!important;margin-bottom:4px!important}
  .timeline-item p{color:#444!important;font-size:9pt!important}
  .projects-grid{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px!important}
  .project-card{background:#fafafa!important;border:1px solid #ddd!important;
    padding:10px!important;page-break-inside:avoid;transform:none!important}
  .project-card h3{font-size:10pt!important;color:#111!important;margin-bottom:4px!important}
  .project-card p{font-size:8.5pt!important;color:#555!important;margin-bottom:6px!important}
  .proj-icon{width:28px!important;height:28px!important;font-size:16px!important;margin-bottom:6px!important}
  .tag{font-size:7pt!important;padding:2px 6px!important;background:#ede9fe!important;
    color:#6d28d9!important;border-color:#c4b5fd!important}
  .testimonials-slider{background:#fafafa!important;border:1px solid #ddd!important;
    padding:10px!important;min-height:auto!important}
  .testimonial{display:block!important;opacity:1!important;text-align:start!important;
    margin-bottom:10px!important;page-break-inside:avoid}
  .testimonial:not(.active){display:block!important}
  .quote-mark{display:none!important}
  .quote-text{font-size:9pt!important;color:#333!important;margin:0 0 6px!important;
    text-align:start!important}
  .testimonial-author{justify-content:flex-start!important;gap:8px!important}
  .author-avatar{width:24px!important;height:24px!important;font-size:10pt!important;
    background:#a855f7!important;-webkit-print-color-adjust:exact}
  .author-name{font-size:9pt!important;color:#111!important}
  .author-role{font-size:8pt!important;color:#666!important}
  .contact-wrap{display:block!important}
  .contact-info{display:flex!important;flex-direction:row!important;
    flex-wrap:wrap!important;gap:8px!important}
  .contact-link{background:#fafafa!important;border:1px solid #ddd!important;
    color:#111!important;padding:6px 10px!important;font-size:9pt!important}
  .contact-link .icon{width:18px!important;height:18px!important;font-size:11px!important}
  .cl-label{font-size:7.5pt!important;color:#888!important}
  footer{color:#888!important;padding:10px!important;margin-top:10px!important;font-size:8pt!important}
  a{text-decoration:none!important;color:#7c3aed!important}
}
"""


# ============================================================
#  4) JavaScript
# ============================================================
MAIN_JS = r"""
(function () {
  'use strict';
  const LANG = window.__LANG__ || 'fa';
  const T = window.__T__ || {};
  const PROJECTS = window.__PROJECTS__ || {};
  const TYPING_ROLES = window.__TYPING_ROLES__ || [];

  // Preloader
  (function () {
    const pre = document.querySelector('.preloader');
    if (!pre) return;
    const fill = pre.querySelector('.preloader-fill');
    const pct = pre.querySelector('.preloader-percent');
    let p = 0;
    const iv = setInterval(() => {
      p += Math.random() * 14;
      if (p >= 100) {
        p = 100; clearInterval(iv);
        setTimeout(() => pre.classList.add('done'), 350);
      }
      fill.style.width = p + '%';
      pct.textContent = Math.floor(p) + '%';
    }, 80);
  })();

  // Custom cursor
  if (matchMedia('(pointer: fine)').matches) {
    const dot = document.querySelector('.cursor-dot');
    const ring = document.querySelector('.cursor-ring');
    if (dot && ring) {
      let mx = innerWidth / 2, my = innerHeight / 2, rx = mx, ry = my;
      document.addEventListener('mousemove', e => {
        mx = e.clientX; my = e.clientY;
        dot.style.transform = `translate(${mx}px,${my}px) translate(-50%,-50%)`;
      });
      (function loop() {
        rx += (mx - rx) * 0.18;
        ry += (my - ry) * 0.18;
        ring.style.transform = `translate(${rx}px,${ry}px) translate(-50%,-50%)`;
        requestAnimationFrame(loop);
      })();
      document.querySelectorAll(
        'a,button,.skill-ring,.project-card,.contact-link,.testimonial,input,textarea'
      ).forEach(el => {
        el.addEventListener('mouseenter', () => ring.classList.add('hover'));
        el.addEventListener('mouseleave', () => ring.classList.remove('hover'));
      });
    }
  }

  // Particles
  (function () {
    const canvas = document.querySelector('.particles');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const parts = [];
    function resize() {
      canvas.width = innerWidth;
      canvas.height = innerHeight;
    }
    resize();
    addEventListener('resize', resize);
    const N = innerWidth < 768 ? 40 : 75;
    for (let i = 0; i < N; i++) {
      parts.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 0.35,
        vy: (Math.random() - 0.5) * 0.35,
        r: Math.random() * 1.5 + 0.6
      });
    }
    (function draw() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
      const color = isDark ? 'rgba(168,85,247,0.7)' : 'rgba(147,51,234,0.5)';
      for (const p of parts) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
      for (let i = 0; i < parts.length; i++) {
        for (let j = i + 1; j < parts.length; j++) {
          const dx = parts[i].x - parts[j].x;
          const dy = parts[i].y - parts[j].y;
          const d = Math.hypot(dx, dy);
          if (d < 130) {
            const a = 0.15 * (1 - d / 130);
            ctx.strokeStyle = isDark
              ? `rgba(99,102,241,${a})`
              : `rgba(79,70,229,${a})`;
            ctx.beginPath();
            ctx.moveTo(parts[i].x, parts[i].y);
            ctx.lineTo(parts[j].x, parts[j].y);
            ctx.stroke();
          }
        }
      }
      requestAnimationFrame(draw);
    })();
  })();

  // Theme toggle
  (function () {
    const btn = document.querySelector('.theme-toggle');
    if (!btn) return;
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

  // Scroll progress
  (function () {
    const bar = document.querySelector('.scroll-progress');
    if (!bar) return;
    addEventListener('scroll', () => {
      const h = document.documentElement.scrollHeight - innerHeight;
      const p = h > 0 ? scrollY / h : 0;
      bar.style.transform = `scaleX(${p})`;
    }, { passive: true });
  })();

  // Typing
  (function () {
    const el = document.getElementById('typing');
    if (!el || !TYPING_ROLES.length) return;
    let ri = 0, ci = 0, del = false;
    (function run() {
      const cur = TYPING_ROLES[ri];
      if (!del) {
        el.textContent = cur.slice(0, ++ci);
        if (ci === cur.length) { del = true; return setTimeout(run, 1800); }
      } else {
        el.textContent = cur.slice(0, --ci);
        if (ci === 0) { del = false; ri = (ri + 1) % TYPING_ROLES.length; }
      }
      setTimeout(run, del ? 45 : 95);
    })();
  })();

  // Text scramble
  class Scrambler {
    constructor(el) {
      this.el = el;
      this.original = el.textContent;
      this.chars = '!<>-_\\/[]{}=+*^?#';
    }
    run() {
      const L = this.original.length;
      let f = 0;
      const total = 28;
      const tick = () => {
        let out = '';
        const p = f / total;
        for (let i = 0; i < L; i++) {
          if (i < p * L) out += this.original[i];
          else if (this.original[i] === ' ') out += ' ';
          else out += this.chars[Math.floor(Math.random() * this.chars.length)];
        }
        this.el.textContent = out;
        if (++f <= total) requestAnimationFrame(tick);
        else this.el.textContent = this.original;
      };
      tick();
    }
  }
  document.querySelectorAll('.scramble').forEach(el => {
    const obs = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) {
        new Scrambler(el).run();
        obs.disconnect();
      }
    }, { threshold: 0.5 });
    obs.observe(el);
  });

  // Reveal on scroll
  const revealObs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('show');
        revealObs.unobserve(e.target);
      }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));

  // Magnetic buttons
  document.querySelectorAll('[data-magnetic]').forEach(el => {
    el.addEventListener('mousemove', e => {
      const r = el.getBoundingClientRect();
      const x = e.clientX - r.left - r.width / 2;
      const y = e.clientY - r.top - r.height / 2;
      el.style.transform = `translate(${x * 0.3}px,${y * 0.3}px)`;
    });
    el.addEventListener('mouseleave', () => { el.style.transform = ''; });
  });

  // Skill rings
  document.querySelectorAll('.skill-fg').forEach(c => {
    const percent = +c.dataset.percent;
    const C = 2 * Math.PI * 42;
    c.style.strokeDasharray = C;
    c.style.strokeDashoffset = C;
    const obs = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) {
        const start = performance.now();
        const target = C * (1 - percent / 100);
        const dur = 1600;
        (function anim(now) {
          const t = Math.min((now - start) / dur, 1);
          const e = 1 - Math.pow(1 - t, 3);
          c.style.strokeDashoffset = C - (C - target) * e;
          if (t < 1) requestAnimationFrame(anim);
        })(start);
        obs.disconnect();
      }
    }, { threshold: 0.5 });
    obs.observe(c);
  });

  // Counter animation
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = +el.dataset.count;
    const obs = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) {
        const start = performance.now();
        const dur = 1800;
        (function anim(now) {
          const t = Math.min((now - start) / dur, 1);
          const e = 1 - Math.pow(1 - t, 3);
          el.textContent = Math.floor(target * e);
          if (t < 1) requestAnimationFrame(anim);
          else el.textContent = target;
        })(start);
        obs.disconnect();
      }
    }, { threshold: 0.5 });
    obs.observe(el);
  });

  // 3D tilt + spotlight
  document.querySelectorAll('[data-tilt]').forEach(el => {
    el.addEventListener('mousemove', e => {
      const r = el.getBoundingClientRect();
      const x = e.clientX - r.left;
      const y = e.clientY - r.top;
      el.style.setProperty('--mx', x + 'px');
      el.style.setProperty('--my', y + 'px');
      const cx = r.width / 2, cy = r.height / 2;
      const rx = ((y - cy) / cy) * -8;
      const ry = ((x - cx) / cx) * 8;
      el.style.transform = `perspective(1000px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-8px)`;
    });
    el.addEventListener('mouseleave', () => { el.style.transform = ''; });
  });

  // Project filter
  const filterBtns = document.querySelectorAll('.filters button');
  if (filterBtns.length) {
    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const f = btn.dataset.filter;
        document.querySelectorAll('.project-card').forEach(card => {
          const tags = (card.dataset.filterTags || '').toLowerCase();
          if (f === 'all' || tags.includes(f)) {
            card.style.display = '';
            requestAnimationFrame(() => { card.style.opacity = '1'; });
          } else {
            card.style.opacity = '0';
            setTimeout(() => { card.style.display = 'none'; }, 250);
          }
        });
      });
    });
  }

  // Project modal
  const modal = document.getElementById('projectModal');
  const modalBody = document.getElementById('modalBody');
  const modalClose = modal && modal.querySelector('.modal-close');
  if (modal && modalBody) {
    document.querySelectorAll('.project-card[data-project-id]').forEach(card => {
      card.addEventListener('click', () => {
        const id = card.dataset.projectId;
        const p = PROJECTS[id];
        if (!p) return;
        const tagsHtml = (p.tags || []).map(t => `<span class="tag">${t}</span>`).join('');
        const links = [];
        if (p.demo) links.push(`<a class="primary" href="${p.demo}" target="_blank" rel="noopener">${T.modal_visit || 'Visit'} ↗</a>`);
        if (p.github) links.push(`<a class="ghost" href="${p.github}" target="_blank" rel="noopener">${T.modal_github || 'GitHub'}</a>`);
        modalBody.innerHTML = `
          <div class="modal-hero" style="background:linear-gradient(${p.color});">${p.icon || '📁'}</div>
          <h2 class="modal-title">${p.name}</h2>
          <div class="modal-tags">${tagsHtml}</div>
          <p class="modal-desc">${p.long || p.short}</p>
          <div class="modal-links">${links.join('')}</div>
        `;
        if (modal.showModal) modal.showModal();
        else modal.setAttribute('open', '');
      });
    });
    if (modalClose) modalClose.addEventListener('click', () => {
      if (modal.close) modal.close();
      else modal.removeAttribute('open');
    });
    modal.addEventListener('click', e => {
      if (e.target === modal) {
        if (modal.close) modal.close();
        else modal.removeAttribute('open');
      }
    });
  }

  // Testimonials slider
  (function () {
    const slider = document.querySelector('.testimonials-slider');
    if (!slider) return;
    const slides = slider.querySelectorAll('.testimonial');
    const dots = slider.querySelectorAll('.slider-dots button');
    if (slides.length < 2) return;
    let idx = 0;
    function go(i) {
      idx = i;
      slides.forEach((s, k) => s.classList.toggle('active', k === i));
      dots.forEach((d, k) => d.classList.toggle('active', k === i));
    }
    dots.forEach((d, i) => d.addEventListener('click', () => go(i)));
    setInterval(() => go((idx + 1) % slides.length), 6000);
  })();

  // Nav highlight + section dots
  (function () {
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav-link');
    const dots = document.querySelectorAll('.section-dots a');
    if (!sections.length) return;
    addEventListener('scroll', () => {
      let current = '';
      sections.forEach(s => {
        if (scrollY >= s.offsetTop - 200) current = s.id;
      });
      navLinks.forEach(a => {
        const href = a.getAttribute('href') || '';
        a.classList.toggle('active', href === '#' + current);
      });
      dots.forEach(d => d.classList.toggle('active', d.dataset.target === current));
    }, { passive: true });
  })();

  // Back to top
  (function () {
    const btn = document.getElementById('backToTop');
    if (!btn) return;
    addEventListener('scroll', () => {
      btn.classList.toggle('show', scrollY > 600);
    }, { passive: true });
    btn.addEventListener('click', () => scrollTo({ top: 0, behavior: 'smooth' }));
  })();

  // Contact form
  const form = document.getElementById('contactForm');
  if (form) {
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const msg = document.getElementById('formMsg');
      const lang = form.dataset.lang || LANG;
      const sendLabel = btn.dataset.sendLabel || btn.textContent;
      const sendingLabel = btn.dataset.sendingLabel || 'Sending...';
      const data = Object.fromEntries(new FormData(form));
      data.lang = lang;
      btn.disabled = true;
      btn.textContent = sendingLabel;
      msg.className = 'form-msg';
      msg.textContent = '';
      try {
        const res = await fetch('/api/contact', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(data),
        });
        const j = await res.json();
        if (j.ok) {
          msg.classList.add('success');
          msg.textContent = '✅ ' + j.message;
          form.reset();
        } else {
          msg.classList.add('error');
          msg.textContent = '❌ ' + (j.error || (T.form_error || 'Error'));
        }
      } catch (err) {
        msg.classList.add('error');
        msg.textContent = '❌ ' + (T.form_network_error || 'Network error');
      } finally {
        btn.disabled = false;
        btn.textContent = sendLabel;
      }
    });
  }

  // PDF download via print
  const pdfBtn = document.getElementById('downloadPdfBtn');
  if (pdfBtn) {
    pdfBtn.addEventListener('click', () => {
      document.querySelectorAll('.reveal').forEach(el => el.classList.add('show'));
      setTimeout(() => window.print(), 100);
    });
  }
})();
"""


# ============================================================
#  5) قالب اصلی (Jinja)
# ============================================================
INDEX_TEMPLATE = r"""<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ t.dir }}" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ meta.title }}</title>
<meta name="description" content="{{ meta.description }}">
<meta name="keywords" content="{{ meta.keywords }}">
<meta name="author" content="{{ r.name }}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{{ meta.canonical }}">
<meta name="theme-color" content="#a855f7">

<meta property="og:type" content="profile">
<meta property="og:title" content="{{ meta.title }}">
<meta property="og:description" content="{{ meta.description }}">
<meta property="og:url" content="{{ meta.canonical }}">
<meta property="og:image" content="{{ meta.og_image }}">
<meta property="og:locale" content="{{ meta.og_locale }}">
<meta property="og:locale:alternate" content="{{ meta.og_locale_alt }}">
<meta property="og:site_name" content="{{ r.name }}">

<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{{ meta.title }}">
<meta name="twitter:description" content="{{ meta.description }}">
<meta name="twitter:image" content="{{ meta.og_image }}">

<link rel="alternate" hreflang="fa" href="{{ base_url }}/fa">
<link rel="alternate" hreflang="en" href="{{ base_url }}/en">
<link rel="alternate" hreflang="x-default" href="{{ base_url }}/fa">

<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="apple-touch-icon" href="/favicon.svg">
<link rel="manifest" href="/manifest.json">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700;900&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/style.css">

<script type="application/ld+json">{{ schema|tojson }}</script>
</head>
<body>

<div class="noise"></div>
<canvas class="particles"></canvas>
<div class="scroll-progress"></div>
<div class="cursor-dot"></div>
<div class="cursor-ring"></div>

<div class="preloader">
  <div class="preloader-name">{{ r.name }}</div>
  <div class="preloader-bar"><div class="preloader-fill"></div></div>
  <div class="preloader-percent">0%</div>
</div>

<nav>
  <a href="#hero" class="nav-link">{{ t.nav_home }}</a>
  <a href="#about" class="nav-link">{{ t.nav_about }}</a>
  <a href="#skills" class="nav-link">{{ t.nav_skills }}</a>
  <a href="#experience" class="nav-link">{{ t.nav_experience }}</a>
  <a href="#projects" class="nav-link">{{ t.nav_projects }}</a>
  <a href="#testimonials" class="nav-link">{{ t.nav_testimonials }}</a>
  <a href="#contact" class="nav-link">{{ t.nav_contact }}</a>
  <a href="/{{ other_lang }}" class="nav-link" title="Switch language">{{ other_lang_label }}</a>
  <button class="theme-toggle" aria-label="Toggle theme">🌙</button>
</nav>

<div class="section-dots">
  <a href="#hero" data-target="hero" data-label="{{ t.nav_home }}"></a>
  <a href="#about" data-target="about" data-label="{{ t.nav_about }}"></a>
  <a href="#skills" data-target="skills" data-label="{{ t.nav_skills }}"></a>
  <a href="#experience" data-target="experience" data-label="{{ t.nav_experience }}"></a>
  <a href="#projects" data-target="projects" data-label="{{ t.nav_projects }}"></a>
  <a href="#testimonials" data-target="testimonials" data-label="{{ t.nav_testimonials }}"></a>
  <a href="#contact" data-target="contact" data-label="{{ t.nav_contact }}"></a>
</div>

<section id="hero" class="hero">
  <div class="hero-glow"></div>
  <div class="avatar-wrap"><div class="avatar">{{ r.initial }}</div></div>
  <h1>{{ r.name }}</h1>
  <div class="typing"><span id="typing"></span><span class="cursor-blink"></span></div>
  <p class="hero-desc">{{ r.hero_desc }}</p>
  <div class="hero-btns">
    <a href="#contact" class="btn btn-primary" data-magnetic>{{ t.btn_contact }} ↗</a>
    <a href="#projects" class="btn btn-ghost" data-magnetic>{{ t.btn_projects }}</a>
    <button id="downloadPdfBtn" class="btn btn-ghost" data-magnetic>📄 {{ t.btn_download_pdf }}</button>
  </div>
</section>

<section id="about">
  <div class="section-tag">{{ t.tag_about }}</div>
  <h2 class="section-title">{{ t.title_about }} <span class="scramble">{{ t.title_about_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_about }}</p>
  <div class="about-grid">
    <div class="about-card reveal">{{ r.bio|safe }}</div>
    <div class="stats-grid">
      {% for s in r.stats %}
      <div class="stat reveal d{{ loop.index0 % 3 + 1 }}">
        <div class="stat-num"><span data-count="{{ s.value }}">0</span>{{ s.suffix }}</div>
        <div class="stat-label">{{ t[s.label_key] }}</div>
      </div>
      {% endfor %}
    </div>
  </div>
</section>

<section id="skills">
  <div class="section-tag">{{ t.tag_skills }}</div>
  <h2 class="section-title">{{ t.title_skills }} <span class="scramble">{{ t.title_skills_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_skills }}</p>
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
    {% for s in r.skills %}
    <div class="skill-ring reveal">
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="42" class="skill-bg"/>
        <circle cx="50" cy="50" r="42" class="skill-fg" data-percent="{{ s.percent }}"/>
      </svg>
      <div class="skill-label">
        <div class="skill-name">{{ s.name }}</div>
        <div class="skill-value">{{ s.percent }}%</div>
      </div>
    </div>
    {% endfor %}
  </div>
</section>

<section id="experience">
  <div class="section-tag">{{ t.tag_experience }}</div>
  <h2 class="section-title">{{ t.title_experience }} <span class="scramble">{{ t.title_experience_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_experience }}</p>
  <div class="timeline">
    {% for e in r.experience %}
    <div class="timeline-item reveal">
      <h3>{{ e.role }}</h3>
      <div class="meta">{{ e.company }} — {{ e.date }}</div>
      <p>{{ e.desc }}</p>
    </div>
    {% endfor %}
  </div>
</section>

<section id="projects">
  <div class="section-tag">{{ t.tag_projects }}</div>
  <h2 class="section-title">{{ t.title_projects }} <span class="scramble">{{ t.title_projects_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_projects }}</p>
  <div class="filters">
    <button data-filter="all" class="active">{{ t.filter_all }}</button>
    <button data-filter="flask">Flask</button>
    <button data-filter="python">Python</button>
    <button data-filter="js">JavaScript</button>
  </div>
  <div class="projects-grid">
    {% for p in r.projects %}
    <div class="project-card reveal d{{ loop.index0 % 3 }}"
         data-tilt data-spotlight data-project-id="{{ p.id }}"
         data-filter-tags="{{ p.tags|join(' ')|lower }}">
      <div class="proj-icon" style="background:linear-gradient({{ p.color }});color:#fff;">{{ p.icon }}</div>
      <h3>{{ p.name }}</h3>
      <p>{{ p.short }}</p>
      <div class="tags">
        {% for tag in p.tags %}<span class="tag">{{ tag }}</span>{% endfor %}
      </div>
    </div>
    {% endfor %}
  </div>
</section>

<section id="testimonials">
  <div class="section-tag">{{ t.tag_testimonials }}</div>
  <h2 class="section-title">{{ t.title_testimonials }} <span class="scramble">{{ t.title_testimonials_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_testimonials }}</p>
  <div class="testimonials-slider reveal">
    {% for tm in r.testimonials %}
    <div class="testimonial {% if loop.first %}active{% endif %}" data-index="{{ loop.index0 }}">
      <div class="quote-mark">"</div>
      <p class="quote-text">{{ tm.quote }}</p>
      <div class="testimonial-author">
        <div class="author-avatar">{{ tm.initial }}</div>
        <div>
          <div class="author-name">{{ tm.name }}</div>
          <div class="author-role">{{ tm.role }}</div>
        </div>
      </div>
    </div>
    {% endfor %}
    <div class="slider-dots">
      {% for tm in r.testimonials %}
      <button data-slide="{{ loop.index0 }}" {% if loop.first %}class="active"{% endif %}></button>
      {% endfor %}
    </div>
  </div>
</section>

<section id="contact">
  <div class="section-tag">{{ t.tag_contact }}</div>
  <h2 class="section-title">{{ t.title_contact }} <span class="scramble">{{ t.title_contact_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_contact }}</p>
  <div class="contact-wrap">
    <div class="contact-info">
      <a href="mailto:{{ r.contact.email }}" class="contact-link reveal">
        <div class="icon">✉️</div>
        <div><div class="cl-label">{{ t.contact_email_label }}</div>{{ r.contact.email }}</div>
      </a>
      <a href="{{ r.contact.github }}" target="_blank" rel="noopener" class="contact-link reveal d1">
        <div class="icon">🐙</div>
        <div><div class="cl-label">{{ t.contact_github_label }}</div>{{ r.contact.github_label }}</div>
      </a>
      <a href="{{ r.contact.linkedin }}" target="_blank" rel="noopener" class="contact-link reveal d2">
        <div class="icon">💼</div>
        <div><div class="cl-label">{{ t.contact_linkedin_label }}</div>{{ r.contact.linkedin_label }}</div>
      </a>
      <a href="{{ r.contact.telegram }}" target="_blank" rel="noopener" class="contact-link reveal d3">
        <div class="icon">✈️</div>
        <div><div class="cl-label">{{ t.contact_telegram_label }}</div>{{ r.contact.telegram_label }}</div>
      </a>
    </div>
    <form class="contact-form reveal" id="contactForm" data-lang="{{ lang }}">
      <input type="text" name="name" placeholder="{{ t.form_name }}" required>
      <input type="email" name="email" placeholder="{{ t.form_email }}" required>
      <textarea name="message" placeholder="{{ t.form_message }}" required></textarea>
      <button type="submit" data-send-label="{{ t.btn_send }}" data-sending-label="{{ t.btn_sending }}">{{ t.btn_send }} ↗</button>
      <div class="form-msg" id="formMsg"></div>
    </form>
  </div>
</section>

<footer>
  {{ t.footer_made }} <span class="heart">❤️</span> {{ t.footer_by }} {{ r.name }} © {{ year }}
</footer>

<button id="backToTop" class="back-to-top" aria-label="{{ t.btn_back_top }}" title="{{ t.btn_back_top }}">↑</button>

<dialog id="projectModal" class="project-modal">
  <div class="modal-content">
    <button class="modal-close" aria-label="{{ t.modal_close }}">✕</button>
    <div class="modal-body" id="modalBody"></div>
  </div>
</dialog>

<script>
  window.__PROJECTS__ = {{ projects_json|tojson }};
  window.__LANG__ = "{{ lang }}";
  window.__T__ = {{ t|tojson }};
  window.__TYPING_ROLES__ = {{ r.title_typing|tojson }};
</script>
<script src="/static/main.js"></script>
</body>
</html>"""


# ============================================================
#  6) قالب 404
# ============================================================
NOT_FOUND_TEMPLATE = r"""<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ t.dir }}" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>404 | {{ t.notfound_title }}</title>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/static/style.css">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
</head>
<body class="nf-body">
  <div class="nf-wrap">
    <div class="nf-code">404</div>
    <h1>{{ t.notfound_title }}</h1>
    <p>{{ t.notfound_desc }}</p>
    <a href="/{{ lang }}" class="btn btn-primary">{{ t.notfound_back }} ↗</a>
  </div>
</body>
</html>"""


# ============================================================
#  7) کمک‌تابع‌ها
# ============================================================
def build_meta(lang):
    r = RESUME[lang]
    return {
        "title": f"{r['name']} | {'رزومه' if lang == 'fa' else 'Resume'}",
        "description": r['hero_desc'],
        "canonical": f"{BASE_URL}/{lang}",
        "og_image": f"{BASE_URL}/favicon.svg",
        "og_locale": "fa_IR" if lang == "fa" else "en_US",
        "og_locale_alt": "en_US" if lang == "fa" else "fa_IR",
        "keywords": (
            "محمد امین سعیدی, توسعه‌دهنده وب, Flask, Python, برنامه‌نویس, رزومه"
            if lang == "fa" else
            "Mohammad Amin Saeedi, web developer, Flask, Python, resume, portfolio"
        ),
    }


def build_schema(lang):
    r = RESUME[lang]
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": r["name"],
        "url": f"{BASE_URL}/{lang}",
        "email": r["contact"]["email"],
        "jobTitle": r["title_typing"][0].replace("🐍", "").replace("🌶️", "").strip(),
        "image": f"{BASE_URL}/favicon.svg",
        "sameAs": [
            r["contact"]["github"],
            r["contact"]["linkedin"],
            r["contact"]["telegram"],
        ],
        "knowsAbout": [s["name"] for s in r["skills"]],
        "description": r["hero_desc"],
    }


# ============================================================
#  8) Routes
# ============================================================
@app.route('/')
def root():
    return redirect('/fa')


@app.route('/<lang>')
def index(lang):
    if lang not in ALLOWED_LANGS:
        abort(404)
    session['lang'] = lang
    other = 'en' if lang == 'fa' else 'fa'
    year = "۱۴۰۴" if lang == "fa" else "2026"
    return render_template_string(
        INDEX_TEMPLATE,
        lang=lang,
        t=TRANSLATIONS[lang],
        r=RESUME[lang],
        meta=build_meta(lang),
        schema=build_schema(lang),
        base_url=BASE_URL,
        other_lang=other,
        other_lang_label=TRANSLATIONS[lang]["lang_switch"],
        year=year,
        projects_json={p["id"]: p for p in RESUME[lang]["projects"]},
    )


@app.route('/api/contact', methods=['POST'])
def contact():
    try:
        data = request.get_json(silent=True) or {}
        name = (data.get('name') or '').strip()
        email = (data.get('email') or '').strip()
        msg = (data.get('message') or '').strip()
        lang = data.get('lang', 'fa')

        if not name or not email or not msg:
            err = "همه فیلدها الزامی هستند" if lang == "fa" else "All fields are required"
            return jsonify(ok=False, error=err), 400
        if '@' not in email or '.' not in email.split('@')[-1]:
            err = "ایمیل نامعتبر است" if lang == "fa" else "Invalid email"
            return jsonify(ok=False, error=err), 400

        new_file = not MESSAGES_FILE.exists()
        with MESSAGES_FILE.open('a', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            if new_file:
                w.writerow(['timestamp', 'name', 'email', 'message', 'lang'])
            w.writerow([datetime.now().isoformat(), name, email, msg, lang])

        ok_msg = "پیام شما ثبت شد. ممنون!" if lang == "fa" else "Message received. Thanks!"
        return jsonify(ok=True, message=ok_msg)
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 500


@app.route('/static/style.css')
def serve_css():
    return Response(
        MAIN_CSS,
        mimetype='text/css; charset=utf-8',
        headers={'Cache-Control': 'public, max-age=300'}
    )


@app.route('/static/main.js')
def serve_js():
    return Response(
        MAIN_JS,
        mimetype='application/javascript; charset=utf-8',
        headers={'Cache-Control': 'public, max-age=300'}
    )


@app.route('/favicon.svg')
def serve_favicon():
    return Response(
        FAVICON_SVG,
        mimetype='image/svg+xml; charset=utf-8',
        headers={'Cache-Control': 'public, max-age=86400'}
    )


@app.route('/robots.txt')
def robots():
    body = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /api/\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n"
    )
    return Response(body, mimetype='text/plain')


@app.route('/sitemap.xml')
def sitemap():
    now = datetime.now().strftime('%Y-%m-%d')
    urls = []
    for lang in ALLOWED_LANGS:
        urls.append(
            f"  <url>\n"
            f"    <loc>{BASE_URL}/{lang}</loc>\n"
            f"    <lastmod>{now}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>1.0</priority>\n"
            f"  </url>"
        )
    body = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) +
        '\n</urlset>'
    )
    return Response(body, mimetype='application/xml')


@app.route('/manifest.json')
def manifest():
    return jsonify({
        "name": "Mohammad Amin Saeedi | Resume",
        "short_name": "MAS",
        "description": "Personal resume of Mohammad Amin Saeedi",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#07070d",
        "theme_color": "#a855f7",
        "icons": [{
            "src": "/favicon.svg",
            "sizes": "any",
            "type": "image/svg+xml",
            "purpose": "any maskable"
        }],
    })


@app.errorhandler(404)
def not_found(e):
    lang = session.get('lang', 'fa')
    if lang not in ALLOWED_LANGS:
        lang = 'fa'
    return render_template_string(
        NOT_FOUND_TEMPLATE,
        lang=lang,
        t=TRANSLATIONS[lang],
    ), 404


# ============================================================
#  9) Run
# ============================================================
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
