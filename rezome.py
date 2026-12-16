# -*- coding: utf-8 -*-
"""
NEXORA STUDIO NEXUS PRO — رزومه + سایت‌ساز حرفه‌ای
اجرا: pip install Flask && python NEXORA_STUDIO_NEXUS_PRO.py
"""
from flask import Flask, render_template_string, request, jsonify, redirect, Response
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
    if request.method in {"POST","PUT","PATCH","DELETE"} and request.path.startswith("/api/"):
        origin = request.headers.get("Origin")
        if origin:
            try:
                if urlsplit(origin).netloc.lower() != request.host.lower():
                    return jsonify(ok=False, error="درخواست بین‌دامنه‌ای مجاز نیست."), 403
            except ValueError:
                return jsonify(ok=False, error="مبدأ نامعتبر"), 403

@app.after_request
def _headers(r):
    r.headers.setdefault("X-Content-Type-Options","nosniff")
    r.headers.setdefault("Referrer-Policy","strict-origin-when-cross-origin")
    r.headers.setdefault("X-Frame-Options","SAMEORIGIN")
    r.headers.setdefault("Permissions-Policy","camera=(), microphone=(), geolocation=()")
    r.headers.setdefault("Cross-Origin-Resource-Policy","same-origin")
    return r

@app.errorhandler(413)
def _413(_e):
    return jsonify(ok=False, error="حجم درخواست بیش از حد مجاز است."), 413

@app.route("/healthz")
def health():
    return jsonify(ok=True, service="NEXORA STUDIO NEXUS PRO")

MESSAGES_FILE = Path('messages.csv')
ALLOWED_LANGS = ('fa','en')
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

# ============================================================
#  ترجمه‌ها
# ============================================================
TRANSLATIONS = {
  "fa": {
    "dir":"rtl","nav_home":"خانه","nav_about":"درباره","nav_skills":"مهارت‌ها",
    "nav_experience":"تجربه","nav_projects":"پروژه‌ها","nav_testimonials":"نظرات",
    "nav_contact":"تماس",
    "tag_about":"۰۱ — درباره من","tag_skills":"۰۲ — مهارت‌ها",
    "tag_experience":"۰۳ — تجربه کاری","tag_projects":"۰۴ — پروژه‌ها",
    "tag_testimonials":"۰۵ — نظرات","tag_contact":"۰۶ — تماس",
    "title_about":"درباره","title_about_accent":"من",
    "title_skills":"مهارت","title_skills_accent":"ها",
    "title_experience":"تجربه","title_experience_accent":"کاری",
    "title_projects":"پروژه","title_projects_accent":"ها",
    "title_testimonials":"نظرات","title_testimonials_accent":"دیگران",
    "title_contact":"با من در","title_contact_accent":"تماس",
    "sub_about":"یک نگاه کوتاه به مسیر و علایقم",
    "sub_skills":"ابزارها و تکنولوژی‌هایی که با آن‌ها کار می‌کنم",
    "sub_experience":"مسیری که تا اینجا طی کردم",
    "sub_projects":"چند نمونه از کارهای من — روی هر کارت کلیک کن",
    "sub_testimonials":"چیزی که همکاران و کارفرمایان می‌گن",
    "sub_contact":"خوشحال می‌شم با هم همکاری کنیم",
    "btn_contact":"تماس با من","btn_projects":"مشاهده پروژه‌ها",
    "btn_download_pdf":"دانلود رزومه (PDF)","btn_send":"ارسال پیام",
    "btn_sending":"در حال ارسال...","btn_back_top":"بازگشت به بالا",
    "btn_fun_fact":"🎲 فکت تصادفی","btn_share":"اشتراک‌گذاری",
    "btn_terminal":"ترمینال","btn_cmd":"جستجو",
    "form_name":"نام شما","form_email":"ایمیل شما","form_message":"پیام شما...",
    "form_success":"پیام شما ثبت شد. ممنون!","form_error":"خطا در ارسال",
    "form_network_error":"خطای شبکه","filter_all":"همه",
    "contact_email_label":"ایمیل","contact_telegram_label":"تلگرام",
    "modal_visit":"مشاهده آنلاین","modal_close":"بستن",
    "footer_made":"ساخته‌شده با","footer_by":"توسط",
    "years_exp":"سال تجربه","projects_done":"پروژه","clients":"مشتری","commitment":"تعهد",
    "lang_switch":"English","notfound_title":"صفحه پیدا نشد",
    "notfound_desc":"به نظر می‌رسه این آدرس وجود نداره یا حذف شده.",
    "notfound_back":"برگشت به خانه",
    "cmd_placeholder":"جستجو یا اجرای دستور... (Ctrl+K)","cmd_navigate":"پیمایش",
    "cmd_select":"انتخاب","cmd_close":"بستن","cmd_empty":"نتیجه‌ای پیدا نشد",
    "cmd_terminal":"باز کردن ترمینال","cmd_fact":"فکت تصادفی",
    "cmd_copy_email":"کپی ایمیل","cmd_copy_url":"کپی آدرس صفحه",
    "theme_prefix":"تم","term_title":"ترمینال محمد امین — v1.0",
    "term_welcome_1":"به ترمینال محمد امین سعیدی خوش آمدید",
    "term_welcome_2":"برای دیدن دستورات help را تایپ کنید",
    "term_cmd_not_found":"دستور پیدا نشد","toast_copied":"کپی شد!",
    "toast_theme":"تم تغییر کرد","toast_secret":"🎮 حالت مخفی فعال شد!",
    "toast_shared":"لینک کپی شد!","greeting_morning":"صبح بخیر ☀️",
    "greeting_afternoon":"ظهر بخیر 🌤️","greeting_evening":"عصر بخیر 🌆",
    "greeting_night":"شب بخیر 🌙","fact_title":"فکت تصادفی",
    "studio_link":"✨ سایت‌ساز",
    "meta_title":"محمد امین سعیدی | توسعه‌دهنده وب و پایتون",
    "meta_desc":"رزومه حرفه‌ای محمد امین سعیدی — توسعه‌دهنده Python و Flask",
    "meta_keywords":"محمد امین سعیدی, توسعه‌دهنده, پایتون, Flask, رزومه",
    "og_locale":"fa_IR","og_locale_alt":"en_US",
  },
  "en": {
    "dir":"ltr","nav_home":"Home","nav_about":"About","nav_skills":"Skills",
    "nav_experience":"Experience","nav_projects":"Projects","nav_testimonials":"Testimonials",
    "nav_contact":"Contact",
    "tag_about":"01 — About","tag_skills":"02 — Skills","tag_experience":"03 — Experience",
    "tag_projects":"04 — Projects","tag_testimonials":"05 — Testimonials","tag_contact":"06 — Contact",
    "title_about":"About","title_about_accent":"me","title_skills":"My","title_skills_accent":"skills",
    "title_experience":"Work","title_experience_accent":"experience",
    "title_projects":"My","title_projects_accent":"projects",
    "title_testimonials":"What","title_testimonials_accent":"others say",
    "title_contact":"Get in","title_contact_accent":"touch",
    "sub_about":"A quick look at my path and passions",
    "sub_skills":"Tools and technologies I work with",
    "sub_experience":"The path I've walked so far",
    "sub_projects":"A few samples of my work — click any card",
    "sub_testimonials":"What colleagues and employers say",
    "sub_contact":"I'd love to collaborate with you",
    "btn_contact":"Contact me","btn_projects":"View projects",
    "btn_download_pdf":"Download resume (PDF)","btn_send":"Send message",
    "btn_sending":"Sending...","btn_back_top":"Back to top",
    "btn_fun_fact":"🎲 Random fact","btn_share":"Share",
    "btn_terminal":"Terminal","btn_cmd":"Search",
    "form_name":"Your name","form_email":"Your email","form_message":"Your message...",
    "form_success":"Message sent. Thanks!","form_error":"Send error","form_network_error":"Network error",
    "filter_all":"All","contact_email_label":"Email","contact_telegram_label":"Telegram",
    "modal_visit":"Visit online","modal_close":"Close",
    "footer_made":"Made with","footer_by":"by",
    "years_exp":"Years exp","projects_done":"Projects","clients":"Clients","commitment":"Commitment",
    "lang_switch":"فارسی","notfound_title":"Page not found",
    "notfound_desc":"This address doesn't exist or has been removed.",
    "notfound_back":"Back home",
    "cmd_placeholder":"Search or run a command... (Ctrl+K)","cmd_navigate":"Navigate",
    "cmd_select":"Select","cmd_close":"Close","cmd_empty":"No results",
    "cmd_terminal":"Open terminal","cmd_fact":"Random fact",
    "cmd_copy_email":"Copy email","cmd_copy_url":"Copy page URL",
    "theme_prefix":"Theme","term_title":"Mohammad Amin Terminal — v1.0",
    "term_welcome_1":"Welcome to Mohammad Amin Saeedi's terminal",
    "term_welcome_2":"Type help to see available commands",
    "term_cmd_not_found":"Command not found","toast_copied":"Copied!",
    "toast_theme":"Theme changed","toast_secret":"🎮 Secret mode activated!",
    "toast_shared":"Link copied!","greeting_morning":"Good morning ☀️",
    "greeting_afternoon":"Good afternoon 🌤️","greeting_evening":"Good evening 🌆",
    "greeting_night":"Good night 🌙","fact_title":"Random fact",
    "studio_link":"✨ Studio",
    "meta_title":"Mohammad Amin Saeedi | Web & Python Developer",
    "meta_desc":"Professional resume of Mohammad Amin Saeedi — Python & Flask developer",
    "meta_keywords":"Mohammad Amin Saeedi, developer, Python, Flask, resume",
    "og_locale":"en_US","og_locale_alt":"fa_IR",
  },
}

# ============================================================
#  داده‌ها
# ============================================================
RESUME = {
  "fa": {
    "name":"محمد امین سعیدی","initial":"م",
    "title_typing":["توسعه‌دهنده بک‌اند 🐍","متخصص Flask 🌶️","عاشق طراحی وب 🎨","حل‌کننده مسئله 🧩"],
    "hero_desc":"توسعه‌دهنده وب و علاقه‌مند به ساخت تجربه‌های دیجیتال مدرن. عاشق پایتون، فلاسک و طراحی رابط‌های کاربری زیبا.",
    "bio":"سلام! من <b>محمد امین سعیدی</b> هستم، یک توسعه‌دهنده وب که عاشق حل مسئله با کد است. تجربه کار با <b>Python</b>، <b>Flask</b>، <b>HTML/CSS/JS</b> و پایگاه‌داده‌ها رو دارم و همیشه در حال یادگیری تکنولوژی‌های جدیده‌ام.",
    "fun_facts":[
      "قهوه رو با شیر دوست دارم ☕","اولین خط کدم یه print('Hello World') بود 👶",
      "موقع کدنویسی به Lo-Fi گوش می‌دم 🎵","با Vim هم کد می‌زنم 🖤",
      "بیشترین کدی که تو یه فایل زدم ۱۵۰۰ خط بود 😅","طرفدار سرسخت تست‌نویسی هستم ✅",
      "روزانه حدود ۵ فنجون چای می‌خورم 🍵","بازی Hollow Knight رو ۵ بار تموم کردم 🎮",
      "به نظرم توضیح دادن کد از نوشتنش سخت‌تره 😄","یه بار ۳ ساعت دنبال یه سمی‌کالن گم‌شده گشتم 🐛",
    ],
    "stats":[
      {"value":4,"label_key":"years_exp","suffix":"+"},
      {"value":25,"label_key":"projects_done","suffix":"+"},
      {"value":15,"label_key":"clients","suffix":"+"},
      {"value":100,"label_key":"commitment","suffix":"%"},
    ],
    "skills":[
      {"name":"Python","percent":90},{"name":"Flask","percent":88},
      {"name":"HTML/CSS","percent":92},{"name":"JavaScript","percent":82},
      {"name":"SQL","percent":78},{"name":"Docker","percent":75},
    ],
    "experience":[
      {"role":"توسعه‌دهنده بک‌اند","company":"شرکت الف","date":"۱۴۰۲ تا امروز",
       "desc":"توسعه API با Flask، طراحی پایگاه‌داده و بهینه‌سازی عملکرد سرویس‌ها."},
      {"role":"توسعه‌دهنده فول‌استک","company":"استارتاپ ب","date":"۱۴۰۱ تا ۱۴۰۲",
       "desc":"ساخت رابط‌های کاربری با HTML/CSS/JS و اتصال به بک‌اند پایتون."},
      {"role":"کارآموز برنامه‌نویسی","company":"شرکت ج","date":"۱۴۰۰ تا ۱۴۰۱",
       "desc":"یادگیری اصول مهندسی نرم‌افزار و مشارکت در پروژه‌های کوچک."},
    ],
    "projects":[
      {"id":"shop","icon":"🌐","name":"وب‌سایت فروشگاهی",
       "color":"135deg, #6366f1, #ec4899",
       "short":"فروشگاه آنلاین با Flask و درگاه پرداخت، شامل پنل مدیریت و سبد خرید.",
       "long":"یک فروشگاه اینترنتی کامل با احراز هویت، سبد خرید، درگاه پرداخت Stripe، پنل مدیریت و API RESTful با Flask.",
       "tags":["Flask","SQLite","Python","Stripe","Tailwind"],
       "demo":"https://shop-demo.example.com"},
      {"id":"dash","icon":"📊","name":"داشبورد تحلیلی",
       "color":"135deg, #22d3ee, #6366f1",
       "short":"داشبورد تعاملی با نمودارهای زنده و فیلترهای پویا.",
       "long":"داشبورد مدیریتی برای نمایش داده‌های فروش، ترافیک و کاربران با Chart.js و خروجی CSV.",
       "tags":["JavaScript","Chart.js","REST API","CSS Grid"],
       "demo":"https://dash-demo.example.com"},
      {"id":"bot","icon":"🤖","name":"ربات تلگرام",
       "color":"135deg, #a855f7, #22d3ee",
       "short":"ربات هوشمند با پایتون برای پاسخ خودکار و اتصال به سرویس‌های خارجی.",
       "long":"ربات تلگرام با aiogram که به سرویس‌های خارجی متصل می‌شه، پاسخ هوشمند می‌ده و سفارشات رو ثبت می‌کنه.",
       "tags":["Python","aiogram","Redis","PostgreSQL"],"demo":""},
      {"id":"blog","icon":"✍️","name":"وبلاگ شخصی",
       "color":"135deg, #ec4899, #a855f7",
       "short":"سیستم مدیریت محتوای سبک با Flask و Markdown.",
       "long":"CMS ساده برای نوشتن و انتشار مقاله با پشتیبانی Markdown، دسته‌بندی، جستجو و کامنت. سرعت بالا و سئوی بهینه.",
       "tags":["Flask","Markdown","SQLite","SEO"],
       "demo":"https://blog.example.com"},
    ],
    "testimonials":[
      {"quote":"کار با محمد امین فوق‌العاده بود. کدی که تحویل داد تمیز، خوانا و مستند بود. حتماً دوباره همکاری می‌کنیم.",
       "name":"علی رضایی","role":"مدیر فنی، استارتاپ ب","initial":"ع"},
      {"quote":"دقت بالا، تعهد به ددلاین و خلاقیت در حل مسئله. دقیقاً چیزی که هر تیمی نیاز داره.",
       "name":"سارا محمدی","role":"Product Manager، شرکت الف","initial":"س"},
      {"quote":"بهترین تجربه همکاری که تا حالا داشتم. درک عمیق از Flask و طراحی رابط کاربری.",
       "name":"رضا کریمی","role":"بنیان‌گذار، آژانس گاما","initial":"ر"},
    ],
    "contact":{"email":"madmaminsaeidi1391@gmail.com",
      "telegram":"https://t.me/Amin_handala","telegram_label":"@Amin_handala"},
  },
  "en": {
    "name":"Mohammad Amin Saeedi","initial":"M",
    "title_typing":["Backend Developer 🐍","Flask Specialist 🌶️","Web Design Lover 🎨","Problem Solver 🧩"],
    "hero_desc":"Web developer passionate about crafting modern digital experiences. I love Python, Flask, and beautiful user interfaces.",
    "bio":"Hi! I'm <b>Mohammad Amin Saeedi</b>, a web developer who loves solving problems with code. I have experience with <b>Python</b>, <b>Flask</b>, <b>HTML/CSS/JS</b>, and databases.",
    "fun_facts":[
      "I like my coffee with milk ☕","My first line of code was print('Hello World') 👶",
      "I code to Lo-Fi music 🎵","I use Vim for coding too 🖤",
      "The longest file I wrote was 1500 lines 😅","Hardcore unit test enthusiast ✅",
      "I drink about 5 cups of tea a day 🍵","Beat Hollow Knight 5 times 🎮",
      "Explaining code is harder than writing it 😄","Once spent 3 hours hunting a missing semicolon 🐛",
    ],
    "stats":[
      {"value":4,"label_key":"years_exp","suffix":"+"},
      {"value":25,"label_key":"projects_done","suffix":"+"},
      {"value":15,"label_key":"clients","suffix":"+"},
      {"value":100,"label_key":"commitment","suffix":"%"},
    ],
    "skills":[
      {"name":"Python","percent":90},{"name":"Flask","percent":88},
      {"name":"HTML/CSS","percent":92},{"name":"JavaScript","percent":82},
      {"name":"SQL","percent":78},{"name":"Docker","percent":75},
    ],
    "experience":[
      {"role":"Backend Developer","company":"Company A","date":"2023 – Present",
       "desc":"Developed Flask APIs, designed databases, and optimized service performance."},
      {"role":"Full-Stack Developer","company":"Startup B","date":"2022 – 2023",
       "desc":"Built user interfaces with HTML/CSS/JS and connected them to Python backends."},
      {"role":"Software Engineering Intern","company":"Company C","date":"2021 – 2022",
       "desc":"Learned software engineering principles and contributed to small projects."},
    ],
    "projects":[
      {"id":"shop","icon":"🌐","name":"E-commerce Website","color":"135deg, #6366f1, #ec4899",
       "short":"Online store with Flask, payment gateway, admin panel, and cart.",
       "long":"A complete online store with user auth, cart, Stripe payment gateway, admin panel, and RESTful API with Flask.",
       "tags":["Flask","SQLite","Python","Stripe","Tailwind"],
       "demo":"https://shop-demo.example.com"},
      {"id":"dash","icon":"📊","name":"Analytics Dashboard","color":"135deg, #22d3ee, #6366f1",
       "short":"Interactive dashboard with live charts and dynamic filters.",
       "long":"Management dashboard showing sales, traffic, and user data with Chart.js and CSV export.",
       "tags":["JavaScript","Chart.js","REST API","CSS Grid"],
       "demo":"https://dash-demo.example.com"},
      {"id":"bot","icon":"🤖","name":"Telegram Bot","color":"135deg, #a855f7, #22d3ee",
       "short":"Smart bot with Python for auto-replies and external services.",
       "long":"Telegram bot using aiogram that connects to external services, replies smartly, and records orders.",
       "tags":["Python","aiogram","Redis","PostgreSQL"],"demo":""},
      {"id":"blog","icon":"✍️","name":"Personal Blog","color":"135deg, #ec4899, #a855f7",
       "short":"Lightweight CMS with Flask and Markdown.",
       "long":"Simple CMS for writing and publishing articles with Markdown support, categories, search, and comments.",
       "tags":["Flask","Markdown","SQLite","SEO"],
       "demo":"https://blog.example.com"},
    ],
    "testimonials":[
      {"quote":"Working with Mohammad Amin was fantastic. The code he delivered was clean, readable, and well-documented.",
       "name":"Ali Rezaei","role":"CTO, Startup B","initial":"A"},
      {"quote":"High precision, deadline commitment, and creative problem solving. Exactly what every team needs.",
       "name":"Sara Mohammadi","role":"Product Manager, Company A","initial":"S"},
      {"quote":"Best collaboration experience I've had so far. Deep understanding of Flask and UI design.",
       "name":"Reza Karimi","role":"Founder, Gamma Agency","initial":"R"},
    ],
    "contact":{"email":"madmaminsaeidi1391@gmail.com",
      "telegram":"https://t.me/Amin_handala","telegram_label":"@Amin_handala"},
  },
}

FAVICON_SVG = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0%" stop-color="#6366f1"/><stop offset="50%" stop-color="#a855f7"/>
<stop offset="100%" stop-color="#ec4899"/></linearGradient></defs>
<circle cx="32" cy="32" r="30" fill="url(#g)"/>
<text x="32" y="43" text-anchor="middle" font-family="Vazirmatn,Arial,sans-serif"
font-size="32" font-weight="900" fill="#fff">M</text></svg>'''

# ============================================================
#  CSS
# ============================================================
MAIN_CSS = r"""
/* ===== @property registrations ===== */
@property --mx1 { syntax: '<percentage>'; inherits: false; initial-value: 20%; }
@property --my1 { syntax: '<percentage>'; inherits: false; initial-value: 30%; }
@property --mx2 { syntax: '<percentage>'; inherits: false; initial-value: 75%; }
@property --my2 { syntax: '<percentage>'; inherits: false; initial-value: 60%; }
@property --mx3 { syntax: '<percentage>'; inherits: false; initial-value: 50%; }
@property --my3 { syntax: '<percentage>'; inherits: false; initial-value: 80%; }
@property --angle { syntax: '<angle>'; inherits: false; initial-value: 0deg; }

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
[data-theme="cyberpunk"]{
  --accent-1:#ff0080;--accent-2:#00ffea;--accent-3:#ffcc00;--accent-4:#ff00ff;
  --bg:#0a0014;--bg-2:#12001f;--bg-3:#1a002b;--text:#e0e0ff;--muted:#9980cc;
  --border:rgba(255,0,200,.15);--border-h:rgba(0,255,234,.5);
  --card:rgba(255,0,200,.04);--shadow:rgba(255,0,200,.2);
}
[data-theme="matrix"]{
  --accent-1:#00ff41;--accent-2:#00cc33;--accent-3:#00ff88;--accent-4:#00ffaa;
  --bg:#000;--bg-2:#0a0a0a;--bg-3:#0f1a0f;--text:#c0ffc0;--muted:#509050;
  --border:rgba(0,255,65,.15);--border-h:rgba(0,255,65,.5);
  --card:rgba(0,255,65,.03);--shadow:rgba(0,255,65,.2);
}
[data-theme="sunset"]{
  --accent-1:#ff6b35;--accent-2:#f7931e;--accent-3:#ff0040;--accent-4:#ffaa00;
  --bg:#1a0a05;--bg-2:#240e08;--bg-3:#2e120b;--text:#ffe8d6;--muted:#b08060;
  --border:rgba(255,107,53,.15);--border-h:rgba(255,170,0,.5);
  --card:rgba(255,107,53,.04);--shadow:rgba(255,107,53,.2);
}
[data-theme="ocean"]{
  --accent-1:#00b4d8;--accent-2:#0077b6;--accent-3:#03045e;--accent-4:#48cae4;
  --bg:#001220;--bg-2:#001a2e;--bg-3:#00223c;--text:#caf0f8;--muted:#4a90b8;
  --border:rgba(0,180,216,.15);--border-h:rgba(72,202,228,.5);
  --card:rgba(0,180,216,.04);--shadow:rgba(0,180,216,.2);
}

*{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:var(--font-body);background:var(--bg);color:var(--text);
  overflow-x:hidden;line-height:1.9;
  transition:background .6s var(--tr),color .6s var(--tr)}
::-webkit-scrollbar{width:10px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,var(--accent-1),var(--accent-3));border-radius:10px}
::selection{background:var(--accent-2);color:#fff}

.noise{position:fixed;inset:0;z-index:9998;pointer-events:none;opacity:.03;
  background-image:url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
.dot-grid,.particles{position:fixed;inset:0;pointer-events:none}
.dot-grid{z-index:-2;opacity:.5}
.particles{z-index:-1}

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
  background-size:200% 100%;
  animation:shimmer 3s ease-in-out infinite;
  transform-origin:left;transform:scaleX(0)}
@keyframes shimmer{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}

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
.studio-nav-link{color:#fff!important;background:linear-gradient(135deg,#7c3aed,#2563eb);box-shadow:0 6px 22px #7c3aed55}
.icon-btn{background:var(--card);border:1px solid var(--border);
  width:38px;height:38px;border-radius:50%;cursor:pointer;font-size:16px;
  display:flex;align-items:center;justify-content:center;transition:.3s;
  color:var(--text);flex-shrink:0;position:relative;overflow:hidden}
.icon-btn:hover{border-color:var(--accent-2);transform:rotate(20deg)}
.theme-toggle.cycling{animation:spin .5s var(--tr)}
@keyframes spin{to{transform:rotate(360deg)}}

.btn, .icon-btn, .filters button, .contact-form button, .fun-fact-btn {
  position: relative; overflow: hidden;
}
.ripple {
  position: absolute; border-radius: 50%;
  background: rgba(255,255,255,.4); pointer-events: none;
  transform: scale(0);
  animation: rippleAnim .6s ease-out forwards;
  mix-blend-mode: overlay;
}
@keyframes rippleAnim { to { transform: scale(4); opacity: 0; } }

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

.hero-mesh{position:absolute;inset:0;z-index:-2;pointer-events:none;
  opacity:.55;filter:blur(40px);
  background:
    radial-gradient(circle at var(--mx1) var(--my1), var(--mesh-c1, #6366f1), transparent 35%),
    radial-gradient(circle at var(--mx2) var(--my2), var(--mesh-c2, #ec4899), transparent 35%),
    radial-gradient(circle at var(--mx3) var(--my3), var(--mesh-c3, #22d3ee), transparent 35%);
  animation: meshAnim 18s ease-in-out infinite;
}
@keyframes meshAnim{
  0%,100%{--mx1:20%;--my1:30%;--mx2:75%;--my2:60%;--mx3:50%;--my3:80%}
  33%{--mx1:60%;--my1:70%;--mx2:30%;--my2:40%;--mx3:70%;--my3:30%}
  66%{--mx1:40%;--my1:50%;--mx2:60%;--my2:30%;--mx3:30%;--my3:60%}
}
.hero-glow{position:absolute;width:700px;height:700px;border-radius:50%;
  background:radial-gradient(circle,rgba(99,102,241,.25),transparent 60%);
  top:20%;left:50%;transform:translateX(-50%);filter:blur(60px);
  pointer-events:none;z-index:-1;animation:glow 6s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:.6;transform:translateX(-50%) scale(1)}
  50%{opacity:1;transform:translateX(-50%) scale(1.15)}}

.hero-badge, .avatar-wrap, .hero h1, .typing, .hero-desc, .hero-btns {
  translate: var(--px, 0) var(--py, 0);
  transition: translate .08s linear;
}

.hero-badge{display:inline-flex;align-items:center;gap:10px;padding:8px 18px;
  background:var(--card);border:1px solid var(--border);border-radius:999px;
  font-size:13px;color:var(--muted);font-family:var(--font-mono);
  margin-bottom:24px;animation:revealBadge .8s var(--tr) .3s both}
@keyframes revealBadge{from{opacity:0;transform:translateY(-10px)}to{opacity:1;transform:translateY(0)}}
.hero-badge-sep{opacity:.4}
.live-clock{color:var(--accent-4)}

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
  background:linear-gradient(135deg,var(--text) 0%,var(--accent-2) 35%,var(--accent-4) 60%,var(--accent-3) 85%,var(--text) 100%);
  background-size:250% 100%;
  -webkit-background-clip:text;background-clip:text;color:transparent;
  margin-bottom:16px;position:relative;z-index:1;
  animation:gradientShimmer 8s ease-in-out infinite;
  transition:transform .3s var(--tr),filter .3s var(--tr)}
@keyframes gradientShimmer{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.hero h1:hover{transform:scale(1.02);filter:drop-shadow(0 0 24px var(--accent-2))}

.typing{font-size:clamp(1.05rem,2.5vw,1.5rem);color:var(--accent-4);
  min-height:2em;font-weight:500;font-family:var(--font-mono),var(--font-body)}
.cursor-blink{display:inline-block;width:2px;height:1.1em;background:var(--accent-4);
  margin-inline-start:4px;vertical-align:middle;animation:blink 1s infinite}
@keyframes blink{0%,50%{opacity:1}51%,100%{opacity:0}}
.hero-desc{color:var(--muted);max-width:640px;margin:22px auto 36px;font-size:1.05rem}
.hero-btns{display:flex;gap:14px;flex-wrap:wrap;justify-content:center}

.btn{display:inline-flex;align-items:center;gap:8px;padding:14px 32px;
  border-radius:14px;text-decoration:none;font-weight:600;font-size:15px;
  border:none;cursor:pointer;font-family:inherit;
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

.section-sub .word { color: var(--muted); transition: color .5s var(--tr); display: inline; }
.section-sub .word.active { color: var(--text); }
.section-sub .word.active + .word.active { transition-delay: .05s; }

.reveal{opacity:0;transform:translateY(40px);
  transition:opacity .9s var(--tr),transform .9s var(--tr)}
.reveal.show{opacity:1;transform:translateY(0)}
.reveal.d1{transition-delay:.1s}.reveal.d2{transition-delay:.2s}.reveal.d3{transition-delay:.3s}

.section-divider{display:flex;justify-content:center;padding:0 24px;margin:-40px 0}
.section-divider svg{width:min(900px,90%);height:24px;overflow:visible}
.section-divider path{
  fill:none;stroke:url(#divGrad);stroke-width:2;stroke-linecap:round;
  stroke-dasharray:1200;stroke-dashoffset:1200;
  transition:stroke-dashoffset 2s cubic-bezier(.4,0,.2,1);
}
.section-divider.in-view path{stroke-dashoffset:0}

.marquee{overflow:hidden;padding:20px 0;border-top:1px solid var(--border);
  border-bottom:1px solid var(--border);background:var(--card);position:relative}
.marquee::before,.marquee::after{content:'';position:absolute;top:0;bottom:0;width:80px;z-index:2;pointer-events:none}
.marquee::before{left:0;background:linear-gradient(90deg,var(--bg),transparent)}
.marquee::after{right:0;background:linear-gradient(-90deg,var(--bg),transparent)}
.marquee-inner{display:flex;gap:0;animation:marquee 40s linear infinite;
  white-space:nowrap;font-family:var(--font-mono);font-size:15px;
  color:var(--text-muted);will-change:transform;direction:ltr}
.marquee:hover .marquee-inner{animation-play-state:paused}
.marquee-inner span{padding:0 32px;display:inline-flex;align-items:center;gap:10px;color:var(--muted)}
.marquee-inner span b{color:var(--accent-2);font-weight:700}
.marquee-inner span::after{content:'◆';color:var(--accent-1);margin-inline-start:32px;opacity:.4;font-size:10px}
@keyframes marquee{from{transform:translateX(0)}to{transform:translateX(-50%)}}

.about-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:start}
@media (max-width:800px){.about-grid{grid-template-columns:1fr}}
.about-card{background:var(--card);border:1px solid var(--border);
  border-radius:22px;padding:36px;font-size:1.02rem;line-height:2.1;
  position:relative;overflow:hidden}
.about-card b{color:var(--accent-2)}
.about-card::before{content:'';position:absolute;top:0;right:0;width:120px;height:120px;
  background:radial-gradient(circle,var(--accent-1),transparent 70%);opacity:.15;filter:blur(20px)}
.fun-fact-btn{margin-top:20px;padding:10px 20px;background:var(--bg-3);
  border:1px solid var(--border);border-radius:999px;color:var(--accent-2);
  font-family:inherit;font-size:13px;font-weight:600;cursor:pointer;
  transition:.3s var(--tr)}
.fun-fact-btn:hover{border-color:var(--accent-2);background:var(--card);transform:translateY(-2px)}
.stats-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.stat{background:var(--card);border:1px solid var(--border);border-radius:16px;
  padding:22px;text-align:center;transition:.4s var(--tr)}
.stat:hover{border-color:var(--border-h);transform:translateY(-4px);box-shadow:0 20px 40px var(--shadow)}
.stat-num{font-size:2rem;font-weight:800;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-4));
  -webkit-background-clip:text;background-clip:text;color:transparent;
  font-family:var(--font-mono);line-height:1.1;min-height:1.2em}
.stat-label{font-size:.85rem;color:var(--muted);margin-top:4px}

.odo-wrap{display:inline-block;height:1.05em;line-height:1;overflow:hidden;vertical-align:bottom}
.odo-inner{display:flex;flex-direction:column;transition:transform 1.4s cubic-bezier(.2,.8,.2,1)}
.odo-inner > span{height:1.05em;line-height:1;display:block}

.skills-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));
  gap:28px;justify-items:center}
.skill-ring{width:140px;height:140px;position:relative;cursor:pointer;transition:transform .4s var(--tr)}
.skill-ring:hover{transform:scale(1.08) rotate(3deg)}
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
  background:radial-gradient(400px circle at var(--mx,50%) var(--my,50%),rgba(168,85,247,.18),transparent 55%);
  opacity:0;transition:opacity .4s;pointer-events:none;border-radius:inherit;z-index:0}
.project-card:hover::after{opacity:1}
.project-card > *{position:relative;z-index:2}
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
.modal-links a:hover{transform:translateY(-2px)}

.cmd-palette{position:fixed;inset:0;background:rgba(0,0,0,.6);
  backdrop-filter:blur(6px);z-index:10001;display:none;
  align-items:flex-start;justify-content:center;padding-top:15vh}
.cmd-palette.open{display:flex}
.cmd-box{width:90vw;max-width:600px;background:var(--bg-2);
  border:1px solid var(--border);border-radius:16px;
  box-shadow:0 30px 60px rgba(0,0,0,.5);overflow:hidden;
  animation:cmdSlide .25s var(--tr)}
@keyframes cmdSlide{from{opacity:0;transform:translateY(-20px) scale(.95)}
  to{opacity:1;transform:translateY(0) scale(1)}}
.cmd-input{width:100%;padding:18px 20px;background:transparent;border:none;
  border-bottom:1px solid var(--border);color:var(--text);
  font-size:16px;font-family:inherit;outline:none}
.cmd-input::placeholder{color:var(--muted)}
.cmd-results{max-height:45vh;overflow-y:auto;padding:8px}
.cmd-item{padding:12px 16px;border-radius:10px;cursor:pointer;
  display:flex;align-items:center;gap:12px;color:var(--text);
  transition:background .15s,color .15s;font-size:14px}
.cmd-item:hover,.cmd-item.active{background:var(--card);color:var(--accent-2)}
.cmd-item .cmd-icon{font-size:18px;opacity:.85;width:22px;text-align:center}
.cmd-item .cmd-label{flex:1}
.cmd-empty{padding:24px;text-align:center;color:var(--muted);font-size:14px}
.cmd-footer{display:flex;gap:18px;padding:12px 20px;border-top:1px solid var(--border);
  font-size:11.5px;color:var(--muted);font-family:var(--font-mono);justify-content:center}
.cmd-footer kbd{display:inline-block;padding:1px 6px;background:var(--bg-3);
  border:1px solid var(--border);border-radius:4px;font-size:10.5px;
  margin:0 2px;color:var(--text)}

.terminal-overlay{position:fixed;inset:0;background:rgba(0,0,0,.9);
  z-index:10002;display:none;align-items:center;justify-content:center;padding:20px}
.terminal-overlay.open{display:flex}
.terminal-box{width:100%;max-width:820px;height:70vh;background:#0a0a0a;
  border:1px solid var(--accent-1);border-radius:10px;display:flex;
  flex-direction:column;overflow:hidden;
  box-shadow:0 0 40px rgba(0,255,65,.25);font-family:var(--font-mono);
  animation:cmdSlide .25s var(--tr)}
.terminal-header{padding:10px 16px;background:#1a1a1a;
  border-bottom:1px solid #333;display:flex;align-items:center;gap:10px}
.terminal-dots{display:flex;gap:6px}
.terminal-dots span{width:12px;height:12px;border-radius:50%}
.terminal-dots span:nth-child(1){background:#ff5f57}
.terminal-dots span:nth-child(2){background:#febc2e}
.terminal-dots span:nth-child(3){background:#28c840}
.terminal-title{flex:1;text-align:center;color:#888;font-size:12px}
.terminal-close{background:none;border:none;color:#888;cursor:pointer;font-size:16px}
.terminal-close:hover{color:#fff}
.terminal-body{flex:1;overflow-y:auto;padding:16px;color:#00ff41;
  font-size:13.5px;line-height:1.7}
.terminal-line{margin-bottom:2px;word-break:break-word}
.terminal-line .prompt{color:#00b4d8}
.terminal-input-wrap{display:flex;padding:12px 16px;border-top:1px solid #222;
  background:#0a0a0a;align-items:center}
.terminal-input-wrap .prompt{color:#00b4d8;margin-inline-end:8px;font-size:13.5px}
.terminal-input{flex:1;background:none;border:none;color:#00ff41;
  font-family:inherit;font-size:13.5px;outline:none}

.toast-container{position:fixed;bottom:24px;right:24px;z-index:10003;
  display:flex;flex-direction:column;gap:10px;pointer-events:none}
.toast{background:var(--bg-2);border:1px solid var(--border);
  border-radius:12px;padding:14px 20px;color:var(--text);font-size:14px;
  font-weight:500;box-shadow:0 12px 30px var(--shadow);pointer-events:auto;
  animation:toastIn .4s var(--tr);max-width:340px;
  display:flex;align-items:center;gap:10px;border-inline-start:3px solid var(--accent-2)}
@keyframes toastIn{from{opacity:0;transform:translateX(50px)}
  to{opacity:1;transform:translateX(0)}}
.toast.leaving{animation:toastOut .35s var(--tr) forwards}
@keyframes toastOut{to{opacity:0;transform:translateX(50px)}}
.toast.toast-success{border-inline-start-color:#10b981}
.toast.toast-error{border-inline-start-color:#ef4444}
.toast.toast-info{border-inline-start-color:var(--accent-4)}
@media (max-width:640px){.toast-container{bottom:16px;right:16px;left:16px}
  .toast{max-width:100%}}

#confettiCanvas{position:fixed;inset:0;z-index:10004;pointer-events:none}

.nf-body{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:40px 20px}
.nf-wrap{text-align:center;max-width:500px}
.nf-code{font-size:clamp(6rem,20vw,12rem);font-weight:900;line-height:1;
  background:linear-gradient(135deg,var(--accent-1),var(--accent-3));
  -webkit-background-clip:text;background-clip:text;color:transparent;margin-bottom:12px}
.nf-wrap h1{font-size:1.6rem;margin-bottom:12px}
.nf-wrap p{color:var(--muted);margin-bottom:32px}

/* ============================================================
  20 NEW VISUAL FEATURES
   ============================================================ */

/* #1 Glitch Text */
.hero h1.glitching {
  animation: glitchShift .4s steps(2);
  filter: drop-shadow(-3px 0 0 #ff006e) drop-shadow(3px 0 0 #00f5ff);
}
@keyframes glitchShift {
  0% { transform: translate(0) skewX(0); }
  20% { transform: translate(-4px, 1px) skewX(-2deg); }
  40% { transform: translate(4px, -1px) skewX(2deg); }
  60% { transform: translate(-2px, 2px) skewX(-1deg); }
  80% { transform: translate(2px, -2px) skewX(1deg); }
  100% { transform: translate(0) skewX(0); }
}

/* #2 Holographic Sheen */
.project-card > .holo-layer {
  position: absolute; inset: 0;
  border-radius: inherit;
  background: linear-gradient(115deg,
    transparent 25%,
    rgba(255, 0, 110, .35) 40%,
    rgba(255, 220, 0, .35) 50%,
    rgba(0, 245, 255, .35) 60%,
    rgba(168, 85, 247, .35) 75%,
    transparent 90%);
  background-size: 250% 250%;
  opacity: 0;
  transition: opacity .4s;
  pointer-events: none;
  z-index: 5;
  mix-blend-mode: overlay;
}
.project-card:hover > .holo-layer {
  opacity: 1;
  animation: holoSweep 2.5s linear infinite;
}
@keyframes holoSweep {
  0% { background-position: 0% 50%; }
  100% { background-position: 250% 50%; }
}

/* #3 Neon Pulse Buttons */
.btn-primary {
  animation: neonPulse 2.4s ease-in-out infinite;
}
@keyframes neonPulse {
  0%, 100% {
    box-shadow:
      0 10px 30px rgba(99, 102, 241, .4),
      0 0 0 0 rgba(168, 85, 247, .6),
      0 0 20px 2px rgba(168, 85, 247, .3);
  }
  50% {
    box-shadow:
      0 10px 30px rgba(99, 102, 241, .4),
      0 0 0 12px rgba(168, 85, 247, 0),
      0 0 30px 4px rgba(236, 72, 153, .5);
  }
}

/* #4 3D Tron Grid Floor */
.grid-floor {
  position: absolute; inset: 0;
  overflow: hidden;
  z-index: -1;
  perspective: 500px;
  pointer-events: none;
}
.grid-floor::before {
  content: '';
  position: absolute;
  left: -50%; right: -50%;
  bottom: -5%;
  height: 55%;
  background-image:
    linear-gradient(var(--accent-2) 1px, transparent 1px),
    linear-gradient(90deg, var(--accent-2) 1px, transparent 1px);
  background-size: 60px 60px;
  transform: rotateX(72deg);
  transform-origin: bottom center;
  opacity: 0.25;
  animation: gridMove 3s linear infinite;
  -webkit-mask-image: linear-gradient(to top, #000 30%, transparent 100%);
  mask-image: linear-gradient(to top, #000 30%, transparent 100%);
  filter: drop-shadow(0 0 4px var(--accent-2));
}
@keyframes gridMove {
  0% { background-position: 0 0; }
  100% { background-position: 0 60px; }
}

/* #5 Cursor Sparkle Trail */
.sparkle {
  position: fixed;
  width: 8px; height: 8px;
  border-radius: 50%;
  pointer-events: none;
  z-index: 9998;
  transform: translate(-50%, -50%) scale(1);
  opacity: 1;
  transition: opacity .8s, transform .8s;
}

/* #6 Aurora Borealis */
.aurora {
  position: absolute; inset: 0;
  z-index: -3;
  pointer-events: none;
  opacity: 0.55;
  filter: blur(60px);
  background:
    radial-gradient(ellipse 45% 60% at 20% 30%, var(--accent-4), transparent 55%),
    radial-gradient(ellipse 35% 50% at 80% 20%, var(--accent-2), transparent 55%),
    radial-gradient(ellipse 40% 45% at 50% 75%, var(--accent-3), transparent 55%);
  animation: auroraShift 15s ease-in-out infinite;
}
@keyframes auroraShift {
  0%, 100% { background-position: 0% 0%, 100% 0%, 50% 100%; }
  50% { background-position: 100% 25%, 0% 20%, 25% 55%; }
}

/* #7 Split Char Stagger */
.split-char {
  display: inline-block;
  opacity: 0;
  transform: translateY(24px) rotateX(-90deg);
  transition: opacity .55s var(--tr), transform .55s cubic-bezier(.34, 1.56, .64, 1);
  transition-delay: calc(var(--i, 0) * 0.035s);
}
.split-ready .split-char {
  opacity: 1;
  transform: translateY(0) rotateX(0);
}

/* #8 Gradient Border Beam */
.project-card::before {
  content: '';
  position: absolute;
  inset: -2px;
  border-radius: inherit;
  padding: 2px;
  background: conic-gradient(from var(--angle),
    transparent 0deg,
    var(--accent-1) 60deg,
    var(--accent-3) 120deg,
    var(--accent-4) 180deg,
    transparent 240deg);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  animation: beamRotate 4s linear infinite;
  pointer-events: none;
  opacity: 0;
  transition: opacity .4s;
  z-index: 4;
}
.project-card:hover::before { opacity: 1; }
@keyframes beamRotate { to { --angle: 360deg; } }

/* #9 3D Tilt Testimonials */
.testimonial {
  transition: transform .4s var(--tr), box-shadow .4s;
  transform-style: preserve-3d;
  will-change: transform;
}
.testimonial:hover {
  box-shadow: 0 20px 50px var(--shadow);
}

/* #10 Rainbow Typewriter */
.typing #typing {
  background: linear-gradient(90deg,
    var(--accent-1), var(--accent-4),
    var(--accent-3), var(--accent-2),
    var(--accent-1));
  background-size: 300% 100%;
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  animation: rainbowShift 3s linear infinite;
}
@keyframes rainbowShift {
  0% { background-position: 0% 50%; }
  100% { background-position: 300% 50%; }
}

/* #11 Neon Input Focus */
.contact-form input:focus,
.contact-form textarea:focus {
  border-color: var(--accent-2);
  animation: inputPulse 1.6s ease-in-out infinite;
}
@keyframes inputPulse {
  0%, 100% { box-shadow: 0 0 0 3px rgba(168,85,247,.18), 0 0 20px rgba(168,85,247,.45), inset 0 0 10px rgba(168,85,247,.08); }
  50% { box-shadow: 0 0 0 3px rgba(168,85,247,.28), 0 0 30px rgba(168,85,247,.65), inset 0 0 14px rgba(168,85,247,.12); }
}

/* #12 Magnetic Section Titles */
.section-title {
  transition: transform .3s var(--tr);
  will-change: transform;
  cursor: default;
}

/* #13 Avatar 3D Tilt */
.avatar {
  transition: transform .3s var(--tr);
  will-change: transform;
  transform-style: preserve-3d;
}

/* #14 Floating Glowing Orbs */
.orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(50px);
  pointer-events: none;
  z-index: -1;
  opacity: 0.45;
}
.orb-1 {
  width: 220px; height: 220px;
  background: var(--accent-2);
  top: 18%; left: 8%;
  animation: orbFloat1 10s ease-in-out infinite;
}
.orb-2 {
  width: 320px; height: 320px;
  background: var(--accent-3);
  top: 60%; right: 12%;
  animation: orbFloat2 13s ease-in-out infinite;
}
.orb-3 {
  width: 260px; height: 260px;
  background: var(--accent-4);
  top: 28%; right: 28%;
  animation: orbFloat3 11s ease-in-out infinite;
}
@keyframes orbFloat1 {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(40px, -60px) scale(1.2); }
}
@keyframes orbFloat2 {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(-50px, 40px) scale(0.85); }
}
@keyframes orbFloat3 {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(30px, 55px) scale(1.15); }
}

/* #15 Neon Section Tag Glow */
.section-tag {
  animation: tagGlow 2.2s ease-in-out infinite;
}
@keyframes tagGlow {
  0%, 100% {
    box-shadow: 0 0 8px rgba(34, 211, 238, .25);
    border-color: var(--border);
  }
  50% {
    box-shadow:
      0 0 16px rgba(34, 211, 238, .55),
      0 0 32px rgba(168, 85, 247, .35);
    border-color: var(--accent-4);
  }
}

/* #16 Spotlight Overlay */
.spotlight {
  position: fixed; inset: 0;
  pointer-events: none;
  z-index: 9996;
  background: radial-gradient(
    400px circle at var(--cx, 50%) var(--cy, 50%),
    rgba(168, 85, 247, .10),
    rgba(34, 211, 238, .06) 30%,
    transparent 60%);
  mix-blend-mode: screen;
  transition: opacity .3s;
}
@media (pointer: coarse) { .spotlight { display: none; } }

/* #17 Chromatic Hover */
.chromatic {
  transition: text-shadow .25s var(--tr);
}
.chromatic:hover {
  text-shadow:
    2px 0 0 rgba(255, 0, 110, .65),
    -2px 0 0 rgba(0, 245, 255, .65);
}

/* #18 Scroll Text Gradient Fill */
.section-sub .word.active {
  background: linear-gradient(135deg, var(--accent-2), var(--accent-4));
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-weight: 500;
}

/* #19 Liquid Blob Behind Hero */
.liquid-blob {
  position: absolute;
  top: 50%; left: 50%;
  width: 500px; height: 500px;
  transform: translate(-50%, -50%);
  z-index: -1;
  pointer-events: none;
  background: radial-gradient(circle, var(--accent-2) 0%, transparent 70%);
  filter: blur(45px);
  opacity: 0.32;
  animation: blobMorph 9s ease-in-out infinite;
}
@keyframes blobMorph {
  0%, 100% { border-radius: 50% 50% 50% 50% / 50% 50% 50% 50%; transform: translate(-50%, -50%) scale(1) rotate(0); }
  25% { border-radius: 60% 40% 70% 30% / 40% 60% 40% 60%; transform: translate(-50%, -50%) scale(1.1) rotate(20deg); }
  50% { border-radius: 30% 60% 40% 70% / 60% 30% 70% 40%; transform: translate(-50%, -50%) scale(0.95) rotate(-10deg); }
  75% { border-radius: 50% 30% 60% 40% / 40% 60% 30% 60%; transform: translate(-50%, -50%) scale(1.05) rotate(15deg); }
}

/* #20 Skill Ring Pulse Waves */
.skill-ring.pulsed::after {
  content: '';
  position: absolute;
  inset: -3px;
  border-radius: 50%;
  border: 2px solid var(--accent-2);
  animation: ringPulse 2.4s ease-out infinite;
  pointer-events: none;
}
.skill-ring.pulsed::before {
  content: '';
  position: absolute;
  inset: -3px;
  border-radius: 50%;
  border: 2px solid var(--accent-4);
  animation: ringPulse 2.4s ease-out infinite .6s;
  pointer-events: none;
}
@keyframes ringPulse {
  0% { transform: scale(1); opacity: 0.85; }
  100% { transform: scale(1.7); opacity: 0; }
}


/* Persian/Arabic-safe section heading entrance */
.section-title {
  opacity: 0;
  transform: translateY(14px);
  transition: opacity .65s var(--tr), transform .65s var(--tr);
  letter-spacing: 0;
  word-spacing: normal;
}
.section-title.title-ready {
  opacity: 1;
  transform: translateY(0);
}
@media (prefers-reduced-motion: reduce) {
  .section-title { opacity: 1; transform: none; }
}

/* ===== Responsive ===== */
@media (max-width:640px){
  nav{top:10px;padding:6px 6px 6px 10px}
  nav a.nav-link{font-size:11px;padding:6px 8px}
  .icon-btn{width:32px;height:32px;font-size:13px}
  section:not(.hero){padding:70px 16px}
  .about-card{padding:24px}
  .avatar{width:120px;height:120px;font-size:46px}
  .testimonials-slider{padding:32px 20px 70px}
  .quote-text{font-size:1rem}
  .project-modal .modal-content{padding:24px}
  .cmd-palette{padding-top:8vh}
  .terminal-box{height:80vh}
  .marquee-inner span{padding:0 20px;font-size:13px}
  .section-divider{padding:0 12px;margin:-20px 0}
}

/* ===== Reduced Motion ===== */
@media (prefers-reduced-motion: reduce){
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
  .hero-mesh, .hero-glow, .avatar-wrap, .avatar-wrap::before,
  .grid-floor::before, .aurora, .orb, .liquid-blob,
  .btn-primary, .section-tag {
    animation: none !important;
  }
  .split-char { opacity: 1 !important; transform: none !important; }
}

/* ===== Print ===== */
@media print{
  @page{margin:1.5cm}
  *{box-shadow:none!important;text-shadow:none!important;
    animation:none!important;transition:none!important}
  body{background:#fff!important;color:#111!important;font-size:11pt;line-height:1.6}
  .noise,.particles,.dot-grid,.scroll-progress,.cursor-dot,.cursor-ring,.preloader,
  nav,.section-dots,.back-to-top,.theme-toggle,.icon-btn,.hero-glow,.hero-btns,
  .filters,.contact-form,.section-tag,#downloadPdfBtn,.modal-close,
  .slider-dots,.project-card::after,.project-card::before,.timeline-item::before,
  .marquee,.cmd-palette,.terminal-overlay,.toast-container,#confettiCanvas,
  .fun-fact-btn,.hero-mesh,.section-divider,.ripple,
  .aurora,.grid-floor,.liquid-blob,.orb,.spotlight,.holo-layer,.sparkle,
  .split-char{display:none!important}
  .hero{min-height:auto!important;padding:0 0 20px!important;text-align:center}
  .avatar-wrap{animation:none!important;margin:0 auto 12px!important;width:90px;height:90px}
  .avatar{width:90px!important;height:90px!important;font-size:36px!important;background:#a855f7!important;-webkit-print-color-adjust:exact;print-color-adjust:exact}
  .avatar-wrap::before,.avatar-wrap::after{display:none!important}
  .hero h1{font-size:24pt!important;color:#111!important;background:none!important;-webkit-text-fill-color:#111!important;margin-bottom:6px!important}
  .typing{color:#666!important;font-size:12pt!important;min-height:auto!important}
  .typing #typing{-webkit-text-fill-color:#666!important;background:none!important;color:#666!important}
  .hero-desc{color:#444!important;font-size:10pt!important;margin:8px 0 12px!important}
  section:not(.hero){padding:14px 0!important;max-width:100%!important;page-break-inside:avoid;border-top:1px solid #ddd}
  .section-title{font-size:14pt!important;color:#111!important;margin-bottom:6px!important}
  .section-title .scramble{color:#a855f7!important}
  .section-sub{color:#666!important;margin-bottom:10px!important;font-size:9pt!important}
  .about-card{background:#f9f9f9!important;border:1px solid #ddd!important;color:#111!important;padding:12px!important;font-size:10pt!important}
  .about-card b{color:#7c3aed!important}
  .about-grid{display:block!important}
  .stats-grid{display:flex!important;gap:8px!important;margin-top:10px!important}
  .stat{flex:1!important;padding:8px!important;border:1px solid #ddd!important;background:#fafafa!important}
  .stat-num{font-size:14pt!important;color:#7c3aed!important;background:none!important;-webkit-text-fill-color:#7c3aed!important}
  .stat-label{font-size:8pt!important;color:#666!important}
  .skills-grid{display:flex!important;flex-wrap:wrap!important;gap:8px!important}
  .skill-ring{width:auto!important;height:auto!important;background:#f5f5f5!important;padding:4px 12px!important;border-radius:8px!important;border:1px solid #ddd}
  .skill-ring svg{display:none!important}
  .skill-label{position:static!important;display:block!important;text-align:start!important}
  .skill-name{font-size:9pt!important;color:#111!important}
  .skill-value{font-size:9pt!important;color:#7c3aed!important;display:inline!important;margin-inline-start:4px}
  .timeline{padding-inline-start:14px!important}
  .timeline::before{background:#a855f7!important;-webkit-print-color-adjust:exact}
  .timeline-item{background:#fafafa!important;border:1px solid #ddd!important;padding:10px 14px!important;margin-bottom:8px!important;color:#111!important;page-break-inside:avoid}
  .timeline-item h3{font-size:11pt!important;color:#111!important}
  .timeline-item .meta{color:#7c3aed!important;font-size:8.5pt!important;margin-bottom:4px!important}
  .timeline-item p{color:#444!important;font-size:9pt!important}
  .projects-grid{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px!important}
  .project-card{background:#fafafa!important;border:1px solid #ddd!important;padding:10px!important;page-break-inside:avoid;transform:none!important}
  .project-card h3{font-size:10pt!important;color:#111!important;margin-bottom:4px!important}
  .project-card p{font-size:8.5pt!important;color:#555!important;margin-bottom:6px!important}
  .proj-icon{width:28px!important;height:28px!important;font-size:16px!important;margin-bottom:6px!important}
  .tag{font-size:7pt!important;padding:2px 6px!important;background:#ede9fe!important;color:#6d28d9!important;border-color:#c4b5fd!important}
  .testimonials-slider{background:#fafafa!important;border:1px solid #ddd!important;padding:10px!important;min-height:auto!important}
  .testimonial{display:block!important;opacity:1!important;text-align:start!important;margin-bottom:10px!important;page-break-inside:avoid}
  .quote-mark{display:none!important}
  .quote-text{font-size:9pt!important;color:#333!important;margin:0 0 6px!important;text-align:start!important}
  .testimonial-author{justify-content:flex-start!important;gap:8px!important}
  .author-avatar{width:24px!important;height:24px!important;font-size:10pt!important;background:#a855f7!important;-webkit-print-color-adjust:exact}
  .author-name{font-size:9pt!important;color:#111!important}
  .author-role{font-size:8pt!important;color:#666!important}
  .contact-wrap{display:block!important}
  .contact-info{display:flex!important;flex-direction:row!important;flex-wrap:wrap!important;gap:8px!important}
  .contact-link{background:#fafafa!important;border:1px solid #ddd!important;color:#111!important;padding:6px 10px!important;font-size:9pt!important}
  .contact-link .icon{width:18px!important;height:18px!important;font-size:11px!important}
  .cl-label{font-size:7.5pt!important;color:#888!important}
  footer{color:#888!important;padding:10px!important;margin-top:10px!important;font-size:8pt!important}
  a{text-decoration:none!important;color:#7c3aed!important}
}

/* ===== NEXORA ULTRA PREMIUM: 20 visual upgrades ===== */
:root{--nx-glass:rgba(255,255,255,.055);--nx-line:rgba(255,255,255,.13)}
body{background-image:radial-gradient(ellipse at 12% 18%,rgba(124,58,237,.075),transparent 35%),radial-gradient(ellipse at 88% 52%,rgba(34,211,238,.055),transparent 32%)}
.hero{isolation:isolate;perspective:1200px}
.hero h1{letter-spacing:0;word-spacing:normal;text-wrap:balance}
.avatar-wrap{filter:drop-shadow(0 18px 40px rgba(124,58,237,.22))}
.avatar{box-shadow:0 0 0 1px var(--nx-line),0 20px 70px rgba(124,58,237,.25),inset 0 0 24px rgba(255,255,255,.12)}
.nx-showcase{max-width:1140px;margin:12px auto 42px;padding:0 24px;display:grid;grid-template-columns:1.2fr .8fr;gap:18px;align-items:stretch}
.nx-orbit-card,.nx-control-card{position:relative;overflow:hidden;border:1px solid var(--nx-line);border-radius:26px;background:linear-gradient(145deg,rgba(255,255,255,.075),rgba(255,255,255,.018));backdrop-filter:blur(18px);box-shadow:0 24px 70px rgba(0,0,0,.18)}
.nx-orbit-card{min-height:270px;display:grid;place-items:center;isolation:isolate}
.nx-orbit-card:before{content:'';position:absolute;width:300px;height:300px;border-radius:50%;background:radial-gradient(circle,rgba(168,85,247,.24),transparent 68%);filter:blur(8px);z-index:-1}
.nx-orbit-core{width:94px;height:94px;border-radius:28px;display:grid;place-items:center;font-size:34px;background:linear-gradient(145deg,var(--accent-1),var(--accent-3));box-shadow:0 0 55px rgba(168,85,247,.45);transform:rotate(-8deg);z-index:2}
.nx-orbit{position:absolute;width:220px;height:150px;border:1px solid rgba(168,85,247,.42);border-radius:50%;transform:rotate(-24deg);animation:nxOrbit 16s linear infinite}
.nx-orbit:nth-child(2){width:300px;height:190px;transform:rotate(35deg);border-color:rgba(34,211,238,.28);animation-duration:23s;animation-direction:reverse}
.nx-orbit:nth-child(3){width:360px;height:220px;transform:rotate(78deg);border-color:rgba(236,72,153,.2);animation-duration:30s}
@keyframes nxOrbit{to{rotate:360deg}}
.nx-tech{position:absolute;padding:8px 11px;border:1px solid var(--nx-line);border-radius:12px;background:rgba(12,12,24,.72);font:600 12px var(--font-mono);color:var(--text);box-shadow:0 8px 24px rgba(0,0,0,.2)}
.nx-tech.t1{top:22%;left:14%}.nx-tech.t2{right:13%;top:25%}.nx-tech.t3{bottom:18%;left:22%}.nx-tech.t4{bottom:16%;right:20%}
.nx-control-card{padding:24px;display:flex;flex-direction:column;justify-content:space-between;gap:18px}
.nx-eyebrow{font:700 11px var(--font-mono);letter-spacing:.12em;color:var(--accent-4)}
.nx-control-card h3{font-size:1.25rem;margin:8px 0}.nx-control-card p{color:var(--muted);font-size:.9rem;line-height:1.9}
.nx-theme-swatches{display:flex;gap:9px;flex-wrap:wrap}.nx-swatch{width:31px;height:31px;border-radius:50%;border:2px solid rgba(255,255,255,.28);cursor:pointer;transition:.25s}.nx-swatch:hover{transform:scale(1.16)}
.nx-dashboard{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:30px 0 0}
.nx-dash-item{padding:16px;border-radius:16px;background:var(--card);border:1px solid var(--border);text-align:center}.nx-dash-item strong{display:block;font:800 1.3rem var(--font-mono);color:var(--accent-4)}.nx-dash-item span{font-size:.78rem;color:var(--muted)}
.nx-skill-detail{position:fixed;inset:0;z-index:10020;display:none;place-items:center;padding:20px;background:rgba(3,3,10,.72);backdrop-filter:blur(12px)}.nx-skill-detail.open{display:grid}.nx-skill-detail-box{width:min(440px,100%);padding:28px;border:1px solid var(--nx-line);border-radius:24px;background:var(--bg-2);box-shadow:0 30px 100px rgba(0,0,0,.5);animation:nxPop .35s ease}.nx-skill-detail-box h3{font-size:1.4rem;margin-bottom:10px}.nx-skill-detail-box p{color:var(--muted);line-height:1.9}.nx-skill-close{float:inline-end;border:1px solid var(--border);background:var(--card);color:var(--text);border-radius:10px;padding:7px 11px;cursor:pointer}
@keyframes nxPop{from{opacity:0;transform:translateY(18px) scale(.97)}to{opacity:1;transform:none}}
.nx-dock{position:fixed;z-index:9000;left:18px;top:50%;bottom:auto;transform:translateY(-50%);display:flex;flex-direction:column;align-items:center;gap:9px;padding:10px;border:1px solid var(--nx-line);border-radius:20px;background:rgba(7,8,16,.88);backdrop-filter:blur(22px);-webkit-backdrop-filter:blur(22px);box-shadow:0 14px 45px rgba(0,0,0,.42)}
.nx-dock a,.nx-dock button{width:42px;height:42px;display:grid;place-items:center;border:1px solid rgba(255,255,255,.07);border-radius:13px;background:rgba(255,255,255,.035);color:var(--text);text-decoration:none;font-size:18px;cursor:pointer;transition:background .25s,border-color .25s,transform .25s,box-shadow .25s}
.nx-dock a:hover,.nx-dock button:hover{background:rgba(168,85,247,.22);border-color:rgba(168,85,247,.48);transform:translateX(3px);box-shadow:0 5px 18px rgba(168,85,247,.18)}
.nx-dock .dock-divider{width:24px;height:1px;background:var(--nx-line);margin:1px 0}
.nx-dock .back-to-top{position:static;inset:auto;width:42px;height:42px;opacity:1;visibility:visible;transform:none;z-index:auto;border-radius:13px;background:linear-gradient(135deg,var(--accent-1),var(--accent-3));box-shadow:0 7px 20px rgba(99,102,241,.28);color:#fff}
.nx-dock .back-to-top:hover{transform:translateX(3px);box-shadow:0 9px 24px rgba(168,85,247,.4)}
.nx-reading{position:fixed;top:3px;left:0;height:2px;width:0;z-index:9999;background:linear-gradient(90deg,var(--accent-1),var(--accent-4));box-shadow:0 0 12px var(--accent-2)}
.nx-transition{position:fixed;inset:0;z-index:10030;pointer-events:none;background:linear-gradient(135deg,var(--accent-1),var(--accent-3));transform:scaleY(0);transform-origin:bottom;opacity:.9}
.nx-transition.go{animation:nxWipe .55s ease forwards}@keyframes nxWipe{0%{transform:scaleY(0);transform-origin:bottom}45%{transform:scaleY(1);transform-origin:bottom}55%{transform:scaleY(1);transform-origin:top}100%{transform:scaleY(0);transform-origin:top}}
.project-card{background:linear-gradient(145deg,var(--card),rgba(168,85,247,.035));border-color:var(--nx-line)}
.project-card .proj-icon{box-shadow:0 10px 28px rgba(0,0,0,.18);transform:translateZ(22px)}
.timeline-item{backdrop-filter:blur(12px)}
.about-card{background:linear-gradient(145deg,var(--card),rgba(168,85,247,.035));box-shadow:0 20px 55px rgba(0,0,0,.1)}
footer{position:relative;overflow:hidden;border-top:1px solid var(--border);background:linear-gradient(180deg,transparent,rgba(168,85,247,.055))}
.nx-footer-mark{font:900 clamp(1.8rem,7vw,5rem) var(--font-mono);letter-spacing:-.08em;opacity:.12;line-height:1;margin-bottom:14px;direction:ltr}
.nx-footer-sign{display:inline-flex;align-items:center;gap:9px;padding:9px 14px;border:1px solid var(--border);border-radius:999px;color:var(--accent-4);font-size:.78rem;margin-top:14px}
.nx-project-caption{font-size:.75rem;color:var(--accent-4);font-family:var(--font-mono);margin-bottom:12px}
@media(max-width:760px){.nx-showcase{grid-template-columns:1fr;padding:0 16px}.nx-orbit-card{min-height:230px}.nx-dashboard{grid-template-columns:1fr 1fr}.nx-dock{left:8px;top:50%;gap:6px;padding:7px;border-radius:16px}.nx-dock a,.nx-dock button,.nx-dock .back-to-top{width:36px;height:36px;font-size:16px}.nx-tech{font-size:10px}.nx-orbit:nth-child(3){width:280px}}
@media(prefers-reduced-motion:reduce){.nx-orbit,.nx-transition{animation:none!important}.nx-dock a:hover,.nx-dock button:hover{transform:none}}


/* ===== NEXORA 30 EXTRA VISIBLE WORLDS — isolated, additive styles ===== */
.nx30-universe{position:relative;isolation:isolate;max-width:1160px;margin:48px auto 80px;padding:24px 22px 34px;overflow:hidden}
.nx30-universe:before{content:"";position:absolute;inset:0;z-index:-1;border-radius:34px;background:radial-gradient(ellipse at 15% 15%,rgba(124,58,237,.13),transparent 38%),radial-gradient(ellipse at 85% 75%,rgba(34,211,238,.09),transparent 42%);border:1px solid rgba(255,255,255,.07)}
.nx30-heading{text-align:center;margin:0 auto 34px;max-width:760px}.nx30-heading>span,.nx30-index{font:700 10px var(--font-mono);letter-spacing:.15em;color:var(--accent-4)}.nx30-heading h2{font-size:clamp(2rem,5vw,3.6rem);font-weight:900;margin:12px 0}.nx30-heading h2 em{font-style:normal;background:linear-gradient(90deg,#a78bfa,#22d3ee,#f0abfc);background-clip:text;-webkit-background-clip:text;color:transparent}.nx30-heading p{color:var(--muted);line-height:1.9}.nx30-count{display:inline-flex;align-items:center;gap:12px;margin-top:14px;padding:8px 14px;border:1px solid var(--nx-line);border-radius:999px;background:rgba(255,255,255,.035);font:10px var(--font-mono);color:var(--muted)}.nx30-count b{font-size:22px;color:var(--accent-4)}.nx30-count i{height:16px;width:1px;background:var(--nx-line)}
.nx30-filters{display:flex;justify-content:center;flex-wrap:wrap;gap:9px;margin:0 auto 12px}
.nx30-filters button{border:1px solid rgba(255,255,255,.12);border-radius:999px;padding:9px 14px;background:rgba(255,255,255,.035);color:var(--muted);font:600 12px inherit;cursor:pointer;transition:.25s}
.nx30-filters button b{margin-inline-start:5px;color:var(--accent-4);font-size:10px}
.nx30-filters button:hover,.nx30-filters button.active{background:linear-gradient(110deg,rgba(124,58,237,.28),rgba(34,211,238,.13));border-color:rgba(167,139,250,.55);color:var(--text);box-shadow:0 5px 22px rgba(124,58,237,.12)}
.nx30-results{text-align:center;color:var(--muted);font-size:11px;margin:0 0 20px}.nx30-results b{color:var(--accent-4);font-size:15px;margin:0 4px}
.nx30-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px;align-items:stretch}
.nx30-card[hidden]{display:none!important}
.nx30-card{animation:nx30CardIn .35s ease both}
@keyframes nx30CardIn{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
.nx30-card{min-width:0;overflow:hidden;border:1px solid rgba(255,255,255,.11);border-radius:22px;background:linear-gradient(145deg,rgba(255,255,255,.065),rgba(255,255,255,.018));box-shadow:0 16px 42px rgba(0,0,0,.22);transition:transform .35s,border-color .35s,box-shadow .35s;transform-style:preserve-3d}
.nx30-card:hover{transform:translateY(-7px) perspective(900px) rotateX(2deg);border-color:rgba(168,85,247,.48);box-shadow:0 24px 60px rgba(0,0,0,.34),0 0 28px rgba(124,58,237,.12)}
.nx30-stage{height:178px;position:relative;display:grid;place-items:center;overflow:hidden;background:radial-gradient(ellipse at 50% 50%,rgba(99,102,241,.12),transparent 65%),linear-gradient(135deg,rgba(4,7,18,.8),rgba(15,12,32,.55));border-bottom:1px solid rgba(255,255,255,.07);perspective:700px}
.nx30-stage:after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(115deg,transparent 30%,rgba(255,255,255,.045) 50%,transparent 70%);transform:translateX(-120%);animation:nx30Sheen 7s ease-in-out infinite}
@keyframes nx30Sheen{0%,65%{transform:translateX(-120%)}100%{transform:translateX(120%)}}
.nx30-copy{padding:12px 15px 15px}.nx30-copy h3{font-size:1rem;margin:7px 0 5px;font-weight:800}.nx30-copy p{font-size:.78rem;line-height:1.8;color:var(--muted);margin:0}
.nx30-portal .nx30-portal{width:145px;height:145px;position:relative;display:grid;place-items:center}.nx30-portal i{position:absolute;inset:8px;border:2px solid #a78bfa;border-radius:50%;box-shadow:0 0 20px #8b5cf6,inset 0 0 20px #8b5cf6;animation:nx30Spin 7s linear infinite}.nx30-portal i:nth-child(2){inset:20px;border-color:#22d3ee;transform:rotateX(65deg);animation-duration:5s}.nx30-portal i:nth-child(3){inset:0;border-color:#ec4899;transform:rotateY(65deg);animation-duration:9s}.nx30-portal b{font:900 25px var(--font-mono);color:white;text-shadow:0 0 18px #a78bfa}
.nx30-holo{font:900 clamp(30px,5vw,48px) var(--font-mono);letter-spacing:.08em;color:#d8b4fe;text-shadow:2px 0 #22d3ee,-2px 0 #ec4899,0 0 28px #a855f7;animation:nx30Holo 3s infinite alternate}@keyframes nx30Holo{to{transform:translateY(-8px) skewX(-4deg);filter:hue-rotate(40deg)}}
.nx30-metal{width:112px;height:112px;border-radius:50%;background:radial-gradient(circle at 32% 25%,#fff 0,#a1a1aa 8%,#27272a 22%,#e4e4e7 34%,#52525b 48%,#09090b 70%);box-shadow:inset -14px -18px 25px #000,0 0 40px #a78bfa66;animation:nx30Float 4s ease-in-out infinite}
.nx30-rings .nx30-rings{position:relative;width:150px;height:150px;display:grid;place-items:center}.nx30-rings i{position:absolute;width:140px;height:54px;border:2px solid #22d3ee;border-radius:50%;transform:rotate(25deg);box-shadow:0 0 15px #22d3ee;animation:nx30Spin 6s linear infinite}.nx30-rings i:nth-child(2){transform:rotate(85deg);border-color:#a78bfa;animation-direction:reverse}.nx30-rings i:nth-child(3){transform:rotate(145deg);border-color:#ec4899}.nx30-rings b{font-size:26px;color:white;text-shadow:0 0 20px #a855f7}
.nx30-liquid{width:160px;height:100px;border-radius:42% 58% 65% 35%/45% 35% 65% 55%;background:linear-gradient(135deg,#f4f4f5,#52525b 22%,#e4e4e7 38%,#18181b 55%,#a1a1aa 72%,#27272a);filter:drop-shadow(0 15px 20px #8b5cf655);animation:nx30Morph 7s ease-in-out infinite alternate}
.nx30-city{height:145px;width:90%;display:flex;align-items:end;justify-content:center;gap:5px;border-bottom:2px solid #22d3ee;perspective:400px}.nx30-city i{width:9%;height:var(--h);background:linear-gradient(180deg,#a78bfa,#312e81 70%,#09090b);border:1px solid #8b5cf6;box-shadow:0 0 13px #8b5cf677;position:relative;animation:nx30City 2.5s ease-in-out infinite alternate;animation-delay:var(--d)}.nx30-city i:after{content:"";position:absolute;inset:7px 3px;background:repeating-linear-gradient(0deg,#67e8f9 0 3px,transparent 3px 10px);opacity:.65}
.nx30-globe{width:130px;height:130px;border:1px solid #22d3ee;border-radius:50%;position:relative;display:grid;place-items:center;box-shadow:inset 0 0 25px #22d3ee55,0 0 25px #22d3ee44;background:repeating-linear-gradient(0deg,transparent 0 17px,#22d3ee66 18px 19px),repeating-linear-gradient(90deg,transparent 0 17px,#a78bfa66 18px 19px)}.nx30-globe:before{content:"";position:absolute;inset:0;border:2px solid #22d3ee;border-radius:50%;transform:scaleX(.42)}.nx30-globe i{position:absolute;inset:10px;border:1px solid #a78bfa;border-radius:50%;transform:rotate(55deg) scaleX(.45)}.nx30-globe i:nth-child(2){transform:rotate(-55deg) scaleX(.45)}.nx30-globe i:nth-child(3){inset:-9px;border-color:#ec4899}.nx30-globe b{color:white;text-shadow:0 0 12px #22d3ee}
.nx30-bigtype{font:900 54px/.78 var(--font-mono);letter-spacing:-.12em;color:transparent;-webkit-text-stroke:1px #c4b5fd;text-shadow:8px 8px 0 #7c3aed55,16px 16px 0 #22d3ee33;transform:skewY(-8deg)}
.nx30-prisms{display:flex;align-items:center;gap:8px}.nx30-prisms i{width:42px;height:105px;clip-path:polygon(50% 0,100% 25%,80% 100%,20% 100%,0 25%);background:linear-gradient(135deg,#fff8, #a78bfa99 35%,#22d3ee99 65%,#ec489988);border:1px solid #fff;filter:drop-shadow(0 0 12px #a78bfa);animation:nx30Float 3s ease-in-out infinite alternate}.nx30-prisms i:nth-child(2){height:135px;animation-delay:-1s}.nx30-prisms i:nth-child(3){animation-delay:-2s}
.nx30-layers{position:relative;width:180px;height:140px}.nx30-layers i{position:absolute;width:150px;padding:12px;background:#17172dcc;border:1px solid #a78bfa;border-radius:9px;color:#e9d5ff;font:10px var(--font-mono);box-shadow:0 8px 25px #0008;transform:rotate(-8deg)}.nx30-layers i:nth-child(2){top:35px;left:18px;transform:rotate(5deg);border-color:#22d3ee}.nx30-layers i:nth-child(3){top:70px;left:32px;transform:rotate(-3deg);border-color:#ec4899}
.nx30-magnet{display:flex;align-items:center;gap:20px;color:#c4b5fd;font:12px var(--font-mono)}.nx30-magnet b{font-size:34px;text-shadow:0 0 20px #a855f7;animation:nx30Float 2s ease-in-out infinite alternate}.nx30-magnet i{font-style:normal;border:1px solid #22d3ee;padding:10px 15px;border-radius:10px}
.nx30-cube-control{background:none;border:0;cursor:pointer;width:170px;height:160px;perspective:600px}.nx30-cube{position:relative;display:block;width:86px;height:86px;margin:auto;transform-style:preserve-3d;transform:rotateX(-25deg) rotateY(35deg);transition:transform .8s}.nx30-cube i{position:absolute;inset:0;display:grid;place-items:center;border:1px solid #c4b5fd;background:#7c3aed44;color:white;font:18px var(--font-mono);backface-visibility:visible}.nx30-cube i:nth-child(1){transform:translateZ(43px)}.nx30-cube i:nth-child(2){transform:rotateY(180deg) translateZ(43px)}.nx30-cube i:nth-child(3){transform:rotateY(90deg) translateZ(43px)}.nx30-cube i:nth-child(4){transform:rotateY(-90deg) translateZ(43px)}.nx30-cube i:nth-child(5){transform:rotateX(90deg) translateZ(43px)}.nx30-cube i:nth-child(6){transform:rotateX(-90deg) translateZ(43px)}
.nx30-laser{position:relative;width:85%;height:120px;border:1px solid #22d3ee44;border-radius:12px;display:grid;place-items:center;color:#a5f3fc;font:10px var(--font-mono);letter-spacing:.15em;background:repeating-linear-gradient(0deg,transparent 0 12px,#22d3ee0b 13px 14px)}.nx30-laser i{position:absolute;left:0;right:0;height:2px;background:#22d3ee;box-shadow:0 0 18px 5px #22d3ee;animation:nx30Scan 2.4s ease-in-out infinite alternate}
.nx30-particles{width:150px;height:100px;display:grid;place-items:center;background-image:radial-gradient(#a78bfa 1px,transparent 2px),radial-gradient(#22d3ee 1px,transparent 2px);background-size:17px 19px,23px 29px;animation:nx30Drift 5s linear infinite}.nx30-particles b{font:900 62px var(--font-mono);color:#fff;text-shadow:0 0 20px #a855f7,0 0 40px #22d3ee;animation:nx30Float 2s ease-in-out infinite alternate}.nx30-particles.burst{animation:nx30Burst .85s ease}.nx30-particles.burst b{animation:nx30BurstMark .85s ease}@keyframes nx30Burst{50%{filter:blur(3px);transform:scale(1.2);opacity:.35}}@keyframes nx30BurstMark{50%{letter-spacing:.5em;opacity:.1}}
.nx30-parallax{width:180px;height:135px;position:relative;transform-style:preserve-3d}.nx30-parallax i{position:absolute;inset:10px 25px;border:1px solid #a78bfa;border-radius:18px;background:linear-gradient(135deg,#7c3aed55,#22d3ee22);transform:translateZ(15px) rotate(-8deg)}.nx30-parallax i:nth-child(2){inset:25px 8px;transform:translateZ(40px) rotate(8deg);border-color:#22d3ee}.nx30-parallax b{position:absolute;inset:0;display:grid;place-items:center;color:white;font:12px var(--font-mono);text-shadow:0 0 15px #22d3ee}
.nx30-museum{display:flex;align-items:center;gap:10px}.nx30-museum i{width:52px;height:80px;display:grid;place-items:center;border:1px solid #a78bfa;border-radius:10px;background:linear-gradient(145deg,#a78bfa33,#22d3ee11);font-size:28px;color:#e9d5ff;box-shadow:0 0 22px #8b5cf644;animation:nx30Float 3s ease-in-out infinite alternate}.nx30-museum i:nth-child(2){height:105px;animation-delay:-1s}.nx30-museum i:nth-child(3){animation-delay:-2s}
.nx30-film{display:flex;gap:5px;padding:12px 7px;border-block:7px dashed #a78bfa88;background:#17172d;transform:rotate(-7deg);animation:nx30Film 8s linear infinite}.nx30-film i{width:35px;height:60px;display:grid;place-items:center;background:linear-gradient(145deg,#a78bfa,#0e7490);color:white;font-size:22px;border:1px solid #fff6}
.nx30-trophy{position:relative;width:150px;height:125px;display:flex;align-items:end;justify-content:center;gap:6px}.nx30-trophy>b{position:absolute;top:0;font-size:48px;color:#facc15;text-shadow:0 0 25px #f59e0b}.nx30-trophy i{width:35px;height:48px;background:linear-gradient(90deg,#854d0e,#fde68a,#a16207);border-radius:5px 5px 0 0;text-align:center;padding-top:10px;color:#211}.nx30-trophy i:nth-of-type(2){height:67px}.nx30-trophy i:nth-of-type(3){height:55px}
.nx30-dna{height:145px;width:180px;position:relative}.nx30-dna i{position:absolute;left:calc(50% - 4px);top:calc(var(--n,0)*1px);width:8px;height:8px;border-radius:50%;background:#22d3ee;box-shadow:0 0 12px #22d3ee;animation:nx30Dna 2.4s ease-in-out infinite;animation-delay:calc(var(--i,0)*-.2s)}.nx30-dna i:nth-child(odd){background:#c084fc;box-shadow:0 0 12px #a855f7}
.nx30-curtain-control{border:0;background:none;color:var(--text);cursor:pointer;font:inherit}.nx30-curtain{position:relative;display:grid;place-items:center;width:150px;height:100px;margin-top:10px;overflow:hidden;border:1px solid #a78bfa}.nx30-curtain i{position:absolute;top:0;bottom:0;width:51%;background:linear-gradient(90deg,#312e81,#7c3aed);transition:transform .8s}.nx30-curtain i:first-child{left:0}.nx30-curtain i:nth-child(2){right:0}.nx30-curtain b{font:11px var(--font-mono);color:white;z-index:1}.nx30-curtain-control.is-open .nx30-curtain i:first-child{transform:translateX(-100%)}.nx30-curtain-control.is-open .nx30-curtain i:nth-child(2){transform:translateX(100%)}
.nx30-id{width:185px;padding:13px;border:1px solid #a78bfa;border-radius:14px;background:linear-gradient(135deg,#312e81aa,#0e749088);box-shadow:0 12px 30px #0008;display:grid;gap:6px;transform:rotate(-5deg)}.nx30-id b{font:900 28px var(--font-mono);color:white}.nx30-id span,.nx30-id small{font:9px var(--font-mono);color:#a5f3fc}.nx30-id strong{font:11px var(--font-mono);color:white}
.nx30-core{width:125px;height:125px;border-radius:50%;display:grid;place-items:center;position:relative;background:radial-gradient(circle,#fff 0,#22d3ee 4%,#7c3aed 18%,#09090b 65%);box-shadow:0 0 45px #7c3aed88;animation:nx30Pulse 2s ease-in-out infinite}.nx30-core i{position:absolute;inset:-13px;border:1px solid #22d3ee;border-radius:50%;transform:rotateX(65deg)}.nx30-core i:nth-child(2){transform:rotateY(65deg);border-color:#ec4899}.nx30-core b{font:10px var(--font-mono);color:white}
.nx30-command{width:190px;display:grid;grid-template-columns:1fr 1fr;gap:7px}.nx30-command i,.nx30-command b{padding:10px 7px;border:1px solid #22d3ee66;border-radius:7px;background:#071a27;color:#a5f3fc;font:9px var(--font-mono)}.nx30-command b{grid-column:span 2;color:#86efac}
.nx30-infinity{font:900 130px/1 Arial;color:transparent;-webkit-text-stroke:3px #c4b5fd;text-shadow:0 0 25px #a855f7;animation:nx30Float 3s ease-in-out infinite alternate}
.nx30-tunnel{width:180px;height:150px;position:relative;display:grid;place-items:center;transform-style:preserve-3d}.nx30-tunnel i{position:absolute;border:2px solid #a78bfa;border-radius:50%;box-shadow:0 0 14px #8b5cf6;animation:nx30Tunnel 4s linear infinite}
.nx30-stars{position:relative;width:190px;height:145px}.nx30-stars button{position:absolute;border:0;background:none;color:#e9d5ff;font-size:18px;cursor:pointer;text-shadow:0 0 14px #a78bfa;animation:nx30Twinkle 1.8s ease-in-out infinite alternate}.nx30-stars button:nth-child(1){left:10%;top:15%}.nx30-stars button:nth-child(2){left:40%;top:5%}.nx30-stars button:nth-child(3){right:12%;top:22%}.nx30-stars button:nth-child(4){left:27%;top:55%}.nx30-stars button:nth-child(5){right:25%;bottom:8%}.nx30-stars button:nth-child(6){left:3%;bottom:15%}.nx30-stars button:nth-child(7){right:3%;bottom:35%}.nx30-stars b{position:absolute;bottom:0;left:50%;transform:translateX(-50%);font:8px var(--font-mono);color:#22d3ee;white-space:nowrap}
.nx30-vault-control{border:0;background:none;color:var(--muted);cursor:pointer;font:inherit}.nx30-vault{width:110px;height:110px;border:8px ridge #a1a1aa;border-radius:50%;display:grid;place-items:center;position:relative;background:radial-gradient(circle,#27272a,#09090b);box-shadow:0 0 28px #a78bfa55;transition:transform .9s}.nx30-vault i{position:absolute;width:62px;height:62px;border:5px solid #a1a1aa;border-radius:50%}.nx30-vault b{color:#e9d5ff;font:900 24px var(--font-mono)}.nx30-vault-control.is-open .nx30-vault{transform:rotate(125deg)}.nx30-vault-control small{display:block;margin-top:8px;font-size:10px}
.nx30-time{display:flex;gap:8px;align-items:center}.nx30-time i{width:38px;height:90px;border:1px solid #a78bfa;border-radius:8px;background:linear-gradient(#312e81,#09090b);display:grid;place-content:center;text-align:center;color:white;box-shadow:0 0 15px #7c3aed55}.nx30-time b{font:20px var(--font-mono)}.nx30-time small{font:8px var(--font-mono);color:#22d3ee}
.nx30-beams{width:90%;height:150px;display:flex;justify-content:space-around;align-items:start;perspective:300px}.nx30-beams i{height:130px;width:5px;background:linear-gradient(#22d3eeaa,transparent);filter:blur(2px);box-shadow:0 0 18px #22d3ee;transform:rotate(15deg);animation:nx30Beam 2s ease-in-out infinite alternate}.nx30-beams i:nth-child(2n){animation-delay:-1s;background:linear-gradient(#c084fcaa,transparent)}
.nx30-crystals{display:flex;align-items:center;gap:9px}.nx30-crystals button{width:27px;height:65px;border:0;background:transparent;cursor:pointer;transition:transform .3s}.nx30-crystals i{display:block;width:27px;height:58px;clip-path:polygon(50% 0,100% 28%,80% 100%,20% 100%,0 28%);background:linear-gradient(135deg,#fff,#a78bfa 35%,#22d3ee 70%,#312e81);filter:drop-shadow(0 0 9px #a78bfa)}.nx30-crystals button:nth-child(2n){transform:scaleY(1.3)}.nx30-crystals button.selected{transform:translateY(-13px) scale(1.2);filter:drop-shadow(0 0 14px #22d3ee)}
@keyframes nx30Spin{to{rotate:360deg}}@keyframes nx30Float{to{translate:0 -10px}}@keyframes nx30Morph{to{border-radius:65% 35% 30% 70%/35% 65% 35% 65%;transform:rotate(14deg) scale(1.08)}}@keyframes nx30City{to{filter:brightness(1.7);transform:translateY(-4px)}}@keyframes nx30Scan{to{top:95%}}@keyframes nx30Drift{to{background-position:100px 80px,-70px 60px}}@keyframes nx30Film{to{translate:-35px 0}}@keyframes nx30Dna{0%,100%{transform:translateX(-34px) scale(.7)}50%{transform:translateX(34px) scale(1.2)}}@keyframes nx30Pulse{50%{transform:scale(1.07);filter:hue-rotate(35deg)}}@keyframes nx30Tunnel{0%{transform:scale(.25) translateZ(-100px);opacity:0}50%{opacity:1}100%{transform:scale(1.3) translateZ(80px);opacity:0}}@keyframes nx30Twinkle{to{opacity:.35;transform:scale(.7)}}@keyframes nx30Beam{to{transform:rotate(-15deg) scaleY(.65);opacity:.5}}
.nx30-card button:focus-visible{outline:2px solid #22d3ee;outline-offset:4px}
@media(max-width:900px){.nx30-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.nx30-universe{padding-inline:18px}}
@media(max-width:560px){.nx30-grid{grid-template-columns:1fr}.nx30-stage{height:170px}.nx30-universe{margin:28px 8px 55px;padding:18px 11px 24px}.nx30-heading h2{font-size:2rem}.nx30-count{gap:7px;font-size:8px}.nx30-filters{gap:6px}.nx30-filters button{padding:8px 10px;font-size:11px}}
@media(prefers-reduced-motion:reduce){.nx30-universe *{animation:none!important;scroll-behavior:auto!important;transition:none!important}}

"""

# ============================================================
#  JS
# ============================================================
MAIN_JS = r"""
(function () {
  'use strict';
  const LANG = window.__LANG__ || 'fa';
  const T = window.__T__ || {};
  const PROJECTS = window.__PROJECTS__ || {};
  const R = window.__RESUME__ || {};
  const TYPING_ROLES = window.__TYPING_ROLES__ || [];
  const REDUCED = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const THEMES = ['dark','light','cyberpunk','matrix','sunset','ocean'];
  const THEME_ICONS = {dark:'🌙',light:'☀️',cyberpunk:'🌆',matrix:'💚',sunset:'🌅',ocean:'🌊'};

  // ===== Preloader =====
  (function(){
    const pre = document.querySelector('.preloader');
    if (!pre) return;
    const fill = pre.querySelector('.preloader-fill');
    const pct = pre.querySelector('.preloader-percent');
    let p = 0;
    const iv = setInterval(() => {
      p += Math.random() * 14;
      if (p >= 100) { p = 100; clearInterval(iv); setTimeout(() => pre.classList.add('done'), 350); }
      if (fill) fill.style.width = p + '%';
      if (pct) pct.textContent = Math.floor(p) + '%';
    }, 80);
  })();

  // ===== Cursor =====
  if (matchMedia('(pointer: fine)').matches && !REDUCED) {
    const dot = document.querySelector('.cursor-dot');
    const ring = document.querySelector('.cursor-ring');
    if (dot && ring) {
      let mx = innerWidth/2, my = innerHeight/2, rx = mx, ry = my;
      document.addEventListener('mousemove', e => {
        mx = e.clientX; my = e.clientY;
        dot.style.transform = `translate(${mx}px,${my}px) translate(-50%,-50%)`;
      });
      (function loop(){
        rx += (mx - rx) * 0.18; ry += (my - ry) * 0.18;
        ring.style.transform = `translate(${rx}px,${ry}px) translate(-50%,-50%)`;
        requestAnimationFrame(loop);
      })();
      document.querySelectorAll('a,button,.skill-ring,.project-card,.contact-link,input,textarea,.cmd-item')
        .forEach(el => {
          el.addEventListener('mouseenter', () => ring.classList.add('hover'));
          el.addEventListener('mouseleave', () => ring.classList.remove('hover'));
        });
    }
  }

  // ===== Dot Grid =====
  (function(){
    const canvas = document.querySelector('.dot-grid');
    if (!canvas || REDUCED) return;
    const ctx = canvas.getContext('2d');
    let mouseX = -9999, mouseY = -9999, dots = [];
    const SPACING = 36;
    function resize(){
      canvas.width = innerWidth; canvas.height = innerHeight;
      dots = [];
      for (let x = SPACING; x < canvas.width; x += SPACING)
        for (let y = SPACING; y < canvas.height; y += SPACING)
          dots.push({x, y, cx: x, cy: y, r: 1});
    }
    resize(); addEventListener('resize', resize);
    addEventListener('mousemove', e => { mouseX = e.clientX; mouseY = e.clientY; });
    function draw(){
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const accent = getComputedStyle(document.documentElement).getPropertyValue('--accent-2').trim() || '#a855f7';
      dots.forEach(d => {
        const dx = d.x - mouseX, dy = d.y - mouseY;
        const dist = Math.hypot(dx, dy);
        const maxDist = 140;
        let size = 1, opacity = 0.22, offset = 0;
        if (dist < maxDist) {
          const s = 1 - dist / maxDist;
          size = 1 + s * 2.4; opacity = 0.22 + s * 0.65; offset = s * 18;
        }
        const angle = Math.atan2(dy, dx);
        const tx = d.x - Math.cos(angle) * offset;
        const ty = d.y - Math.sin(angle) * offset;
        d.cx += (tx - d.cx) * 0.14; d.cy += (ty - d.cy) * 0.14;
        d.r += (size - d.r) * 0.15;
        ctx.beginPath(); ctx.arc(d.cx, d.cy, d.r, 0, Math.PI * 2);
        ctx.fillStyle = accent.startsWith('#')
          ? hexToRgba(accent, opacity) : `rgba(168,85,247,${opacity})`;
        ctx.fill();
      });
      requestAnimationFrame(draw);
    }
    function hexToRgba(hex, a){
      const h = hex.replace('#', '');
      const n = h.length === 3 ? h.split('').map(c => c + c).join('') : h;
      return `rgba(${parseInt(n.slice(0,2),16)},${parseInt(n.slice(2,4),16)},${parseInt(n.slice(4,6),16)},${a})`;
    }
    draw();
  })();

  // ===== Particles =====
  (function(){
    const canvas = document.querySelector('.particles');
    if (!canvas || REDUCED) return;
    const ctx = canvas.getContext('2d');
    const parts = [];
    function resize(){ canvas.width = innerWidth; canvas.height = innerHeight; }
    resize(); addEventListener('resize', resize);
    const N = innerWidth < 768 ? 40 : 70;
    for (let i = 0; i < N; i++) parts.push({
      x: Math.random() * canvas.width, y: Math.random() * canvas.height,
      vx: (Math.random() - 0.5) * 0.35, vy: (Math.random() - 0.5) * 0.35,
      r: Math.random() * 1.5 + 0.6
    });
    (function draw(){
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const isDark = ['light','sunset','ocean'].indexOf(document.documentElement.getAttribute('data-theme')) === -1;
      const color = isDark ? 'rgba(168,85,247,0.7)' : 'rgba(147,51,234,0.5)';
      for (const p of parts) {
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > canvas.width) p.vx *= -1;
        if (p.y < 0 || p.y > canvas.height) p.vy *= -1;
        ctx.fillStyle = color;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
      }
      for (let i = 0; i < parts.length; i++) {
        for (let j = i + 1; j < parts.length; j++) {
          const dx = parts[i].x - parts[j].x, dy = parts[i].y - parts[j].y;
          const d = Math.hypot(dx, dy);
          if (d < 130) {
            const a = 0.15 * (1 - d / 130);
            ctx.strokeStyle = isDark ? `rgba(99,102,241,${a})` : `rgba(79,70,229,${a})`;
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

  // ===== Toast =====
  function toast(msg, type = 'info', dur = 3000){
    let c = document.querySelector('.toast-container');
    if (!c) {
      c = document.createElement('div');
      c.className = 'toast-container';
      document.body.appendChild(c);
    }
    const el = document.createElement('div');
    el.className = `toast toast-${type}`;
    el.textContent = msg;
    c.appendChild(el);
    setTimeout(() => {
      el.classList.add('leaving');
      setTimeout(() => el.remove(), 400);
    }, dur);
  }
  window.toast = toast;

  // ===== Theme =====
  function updateMeshColors(){
    const cs = getComputedStyle(document.documentElement);
    const mesh = document.querySelector('.hero-mesh');
    if (!mesh) return;
    mesh.style.setProperty('--mesh-c1', cs.getPropertyValue('--accent-1').trim());
    mesh.style.setProperty('--mesh-c2', cs.getPropertyValue('--accent-3').trim());
    mesh.style.setProperty('--mesh-c3', cs.getPropertyValue('--accent-4').trim());
  }
  function setTheme(name){
    if (THEMES.indexOf(name) === -1) return;
    document.documentElement.setAttribute('data-theme', name);
    try { localStorage.setItem('theme', name); } catch(e) {}
    const btn = document.querySelector('.theme-toggle');
    if (btn) {
      btn.textContent = THEME_ICONS[name];
      btn.classList.add('cycling');
      setTimeout(() => btn.classList.remove('cycling'), 500);
    }
    updateMeshColors();
    toast(`${T.theme_prefix || 'Theme'}: ${name}`, 'info', 1400);
  }
  window.setTheme = setTheme;
  function cycleTheme(){
    const cur = document.documentElement.getAttribute('data-theme') || 'dark';
    const i = THEMES.indexOf(cur);
    setTheme(THEMES[(i + 1) % THEMES.length]);
  }
  (function initTheme(){
    let saved = 'dark';
    try { saved = localStorage.getItem('theme') || 'dark'; } catch(e) {}
    if (THEMES.indexOf(saved) === -1) saved = 'dark';
    document.documentElement.setAttribute('data-theme', saved);
    const btn = document.querySelector('.theme-toggle');
    if (btn) {
      btn.textContent = THEME_ICONS[saved];
      btn.addEventListener('click', cycleTheme);
    }
    setTimeout(updateMeshColors, 50);
  })();

  // ===== Scroll progress =====
  (function(){
    const bar = document.querySelector('.scroll-progress');
    if (!bar) return;
    addEventListener('scroll', () => {
      const h = document.documentElement.scrollHeight - innerHeight;
      const p = h > 0 ? scrollY / h : 0;
      bar.style.transform = `scaleX(${p})`;
    }, { passive: true });
  })();

  // ===== Typing =====
  (function(){
    const el = document.getElementById('typing');
    if (!el || !TYPING_ROLES.length) return;
    let ri = 0, ci = 0, del = false;
    (function run(){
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

  // ===== Live clock =====
  (function(){
    const el = document.getElementById('liveClock');
    if (!el) return;
    const locale = LANG === 'fa' ? 'fa-IR' : 'en-US';
    function tick(){
      const now = new Date();
      el.textContent = now.toLocaleTimeString(locale, {hour:'2-digit', minute:'2-digit', second:'2-digit'});
    }
    tick(); setInterval(tick, 1000);
  })();

  // ===== Greeting =====
  (function(){
    const el = document.getElementById('greeting');
    if (!el) return;
    const h = new Date().getHours();
    const g = h < 12 ? T.greeting_morning : h < 17 ? T.greeting_afternoon : h < 21 ? T.greeting_evening : T.greeting_night;
    el.textContent = g;
  })();

  // ===== Text Scramble =====
  class Scrambler {
    constructor(el){ this.el = el; this.original = el.textContent; this.chars = '!<>-_\\/[]{}=+*^?#'; }
    run(){
      const L = this.original.length;
      let f = 0; const total = 28;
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
    const obs = new IntersectionObserver(es => {
      if (es[0].isIntersecting) { new Scrambler(el).run(); obs.disconnect(); }
    }, { threshold: 0.5 });
    obs.observe(el);
  });

  // ===== Reveal =====
  const revealObs = new IntersectionObserver(es => {
    es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('show'); revealObs.unobserve(e.target); }
    });
  }, { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(el => revealObs.observe(el));

  // ===== Elastic Magnetic =====
  document.querySelectorAll('[data-magnetic]').forEach(el => {
    if (REDUCED) return;
    let targetX = 0, targetY = 0, curX = 0, curY = 0, raf = null, active = false;
    el.addEventListener('mousemove', e => {
      const r = el.getBoundingClientRect();
      targetX = (e.clientX - r.left - r.width / 2) * 0.4;
      targetY = (e.clientY - r.top - r.height / 2) * 0.4;
      active = true;
      if (!raf) loop();
    });
    el.addEventListener('mouseleave', () => {
      active = false; targetX = 0; targetY = 0;
      if (!raf) loop();
    });
    function loop(){
      curX += (targetX - curX) * 0.15;
      curY += (targetY - curY) * 0.15;
      el.style.transform = `translate(${curX}px, ${curY}px)`;
      if (Math.abs(targetX - curX) > 0.1 || Math.abs(targetY - curY) > 0.1 || active) {
        raf = requestAnimationFrame(loop);
      } else {
        el.style.transform = '';
        raf = null;
      }
    }
  });

  // ===== Ripple =====
  document.querySelectorAll('.btn, .icon-btn, .filters button, .contact-form button, .fun-fact-btn')
    .forEach(el => {
      el.addEventListener('click', e => {
        const rect = el.getBoundingClientRect();
        const ripple = document.createElement('span');
        ripple.className = 'ripple';
        const size = Math.max(rect.width, rect.height) * 1.5;
        ripple.style.width = ripple.style.height = size + 'px';
        ripple.style.left = (e.clientX - rect.left - size / 2) + 'px';
        ripple.style.top = (e.clientY - rect.top - size / 2) + 'px';
        el.appendChild(ripple);
        setTimeout(() => ripple.remove(), 650);
      });
    });

  // ===== Skill rings =====
  document.querySelectorAll('.skill-fg').forEach(c => {
    const percent = +c.dataset.percent;
    const C = 2 * Math.PI * 42;
    c.style.strokeDasharray = C;
    c.style.strokeDashoffset = C;
    const obs = new IntersectionObserver(es => {
      if (es[0].isIntersecting) {
        const start = performance.now();
        const target = C * (1 - percent / 100);
        const dur = 1600;
        (function anim(now){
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

  // ===== Odometer =====
  function buildOdometer(el, value){
    el.innerHTML = '';
    const digits = String(value).split('');
    const wrappers = digits.map((d, i) => {
      const wrap = document.createElement('span');
      wrap.className = 'odo-wrap';
      wrap.style.setProperty('--i', i);
      const inner = document.createElement('span');
      inner.className = 'odo-inner';
      for (let n = 0; n <= 9; n++) {
        const dg = document.createElement('span');
        dg.textContent = n;
        inner.appendChild(dg);
      }
      wrap.appendChild(inner);
      el.appendChild(wrap);
      return { inner, digit: +d };
    });
    return () => {
      if (REDUCED) { el.textContent = String(value); return; }
      wrappers.forEach((w, i) => {
        w.inner.style.transitionDelay = `${i * 0.12}s`;
        w.inner.style.transform = `translateY(-${w.digit}em)`;
      });
    };
  }
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = +el.dataset.count;
    const trigger = buildOdometer(el, target);
    const obs = new IntersectionObserver(es => {
      if (es[0].isIntersecting) { trigger(); obs.disconnect(); }
    }, { threshold: 0.5 });
    obs.observe(el);
  });

  // ===== 3D Tilt =====
  document.querySelectorAll('[data-tilt]').forEach(el => {
    if (REDUCED) return;
    el.addEventListener('mousemove', e => {
      const r = el.getBoundingClientRect();
      const x = e.clientX - r.left, y = e.clientY - r.top;
      el.style.setProperty('--mx', x + 'px');
      el.style.setProperty('--my', y + 'px');
      const cx = r.width / 2, cy = r.height / 2;
      const rx = ((y - cy) / cy) * -8;
      const ry = ((x - cx) / cx) * 8;
      el.style.transform = `perspective(1000px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-8px)`;
    });
    el.addEventListener('mouseleave', () => { el.style.transform = ''; });
  });

  // ===== Hero Parallax =====
  (function(){
    if (REDUCED) return;
    const hero = document.getElementById('hero');
    if (!hero) return;
    const layers = [
      { sel: '.hero-badge', depth: 0.02 },
      { sel: '.avatar-wrap', depth: 0.05 },
      { sel: 'h1', depth: 0.03 },
      { sel: '.typing', depth: 0.025 },
      { sel: '.hero-desc', depth: 0.015 },
      { sel: '.hero-btns', depth: 0.01 },
    ];
    const els = layers.map(l => ({ el: hero.querySelector(l.sel), depth: l.depth })).filter(l => l.el);
    let mx = 0, my = 0, cx = 0, cy = 0;
    document.addEventListener('mousemove', e => {
      const rect = hero.getBoundingClientRect();
      if (e.clientY > rect.bottom || e.clientY < rect.top) return;
      mx = (e.clientX - innerWidth / 2) / innerWidth;
      my = (e.clientY - innerHeight / 2) / innerHeight;
    }, { passive: true });
    function loop(){
      cx += (mx - cx) * 0.08;
      cy += (my - cy) * 0.08;
      els.forEach(({ el, depth }) => {
        el.style.setProperty('--px', (cx * depth * 1000).toFixed(2) + 'px');
        el.style.setProperty('--py', (cy * depth * 1000).toFixed(2) + 'px');
      });
      requestAnimationFrame(loop);
    }
    loop();
  })();

  // ===== Section Dividers =====
  document.querySelectorAll('.section-divider').forEach(div => {
    const obs = new IntersectionObserver(es => {
      if (es[0].isIntersecting) { div.classList.add('in-view'); obs.disconnect(); }
    }, { threshold: 0.3 });
    obs.observe(div);
  });

  // ===== Scroll Word Highlight =====
  document.querySelectorAll('.section-sub').forEach(el => {
    const words = el.textContent.split(/\s+/).filter(Boolean);
    el.textContent = '';
    words.forEach((w, i) => {
      const span = document.createElement('span');
      span.className = 'word';
      span.textContent = w;
      el.appendChild(span);
      if (i < words.length - 1) el.appendChild(document.createTextNode(' '));
    });
    const wordEls = [...el.querySelectorAll('.word')];
    function update(){
      const rect = el.getBoundingClientRect();
      const vh = innerHeight;
      const start = vh * 0.9;
      const end = vh * 0.35;
      const progress = 1 - Math.min(1, Math.max(0, (rect.top - end) / (start - end)));
      wordEls.forEach((w, i) => {
        const threshold = (i + 1) / (wordEls.length + 1);
        w.classList.toggle('active', progress > threshold);
      });
    }
    addEventListener('scroll', update, { passive: true });
    update();
  });

  // ===== Filters =====
  const filterBtns = document.querySelectorAll('.filters button');
  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const f = btn.dataset.filter;
      document.querySelectorAll('.project-card').forEach(card => {
        const tagList = (card.dataset.filterTags || '').toLowerCase().split(/\s+/).filter(Boolean);
        const match = f === 'all' || tagList.includes(f);
        if (match) {
          card.style.display = '';
          requestAnimationFrame(() => { card.style.opacity = '1'; });
        } else {
          card.style.opacity = '0';
          setTimeout(() => { card.style.display = 'none'; }, 250);
        }
      });
    });
  });

  // ===== Project modal =====
  const modal = document.getElementById('projectModal');
  const modalBody = document.getElementById('modalBody');
  const modalClose = modal && modal.querySelector('.modal-close');
  if (modal && modalBody) {
    document.querySelectorAll('.project-card[data-project-id]').forEach(card => {
      card.addEventListener('click', () => {
        const p = PROJECTS[card.dataset.projectId];
        if (!p) return;
        const tagsHtml = (p.tags || []).map(t => `<span class="tag">${t}</span>`).join('');
        const links = [];
        if (p.demo) links.push(`<a class="primary" href="${p.demo}" target="_blank" rel="noopener">${T.modal_visit || 'Visit'} ↗</a>`);
        modalBody.innerHTML = `
          <div class="modal-hero" style="background:linear-gradient(${p.color});">${p.icon || '📁'}</div>
          <h2 class="modal-title">${p.name}</h2>
          <div class="modal-tags">${tagsHtml}</div>
          <p class="modal-desc">${p.long || p.short}</p>
          <div class="modal-links">${links.join('')}</div>
        `;
        modal.showModal ? modal.showModal() : modal.setAttribute('open', '');
      });
    });
    if (modalClose) modalClose.addEventListener('click', () => modal.close ? modal.close() : modal.removeAttribute('open'));
    modal.addEventListener('click', e => {
      if (e.target === modal) modal.close ? modal.close() : modal.removeAttribute('open');
    });
  }

  // ===== Testimonials =====
  (function(){
    const slider = document.querySelector('.testimonials-slider');
    if (!slider) return;
    const slides = slider.querySelectorAll('.testimonial');
    const dots = slider.querySelectorAll('.slider-dots button');
    if (slides.length < 2) return;
    let idx = 0;
    function go(i){
      idx = i;
      slides.forEach((s, k) => s.classList.toggle('active', k === i));
      dots.forEach((d, k) => d.classList.toggle('active', k === i));
    }
    dots.forEach((d, i) => d.addEventListener('click', () => go(i)));
    setInterval(() => go((idx + 1) % slides.length), 6000);
  })();

  // ===== Nav highlight =====
  (function(){
    const sections = document.querySelectorAll('section[id]');
    const navLinks = document.querySelectorAll('.nav-link');
    const dots = document.querySelectorAll('.section-dots a');
    addEventListener('scroll', () => {
      let cur = '';
      sections.forEach(s => { if (scrollY >= s.offsetTop - 200) cur = s.id; });
      navLinks.forEach(a => a.classList.toggle('active', a.getAttribute('href') === '#' + cur));
      dots.forEach(d => d.classList.toggle('active', d.dataset.target === cur));
    }, { passive: true });
  })();

  // ===== Back to top =====
  (function(){
    const btn = document.getElementById('backToTop');
    if (!btn) return;
    addEventListener('scroll', () => { btn.classList.toggle('show', scrollY > 600); }, { passive: true });
    btn.addEventListener('click', () => scrollTo({ top: 0, behavior: 'smooth' }));
  })();

  // ===== Confetti =====
  function confetti(){
    let canvas = document.getElementById('confettiCanvas');
    if (!canvas) {
      canvas = document.createElement('canvas');
      canvas.id = 'confettiCanvas';
      document.body.appendChild(canvas);
    }
    canvas.width = innerWidth; canvas.height = innerHeight;
    const ctx = canvas.getContext('2d');
    const colors = ['#6366f1','#a855f7','#ec4899','#22d3ee','#10b981','#f59e0b'];
    const parts = [];
    for (let i = 0; i < 180; i++) parts.push({
      x: innerWidth / 2 + (Math.random() - 0.5) * 300,
      y: innerHeight * 0.4,
      vx: (Math.random() - 0.5) * 16, vy: -Math.random() * 16 - 4,
      g: 0.45 + Math.random() * 0.35, size: 4 + Math.random() * 7,
      color: colors[Math.floor(Math.random() * colors.length)],
      rot: Math.random() * Math.PI * 2, vr: (Math.random() - 0.5) * 0.35, life: 1
    });
    (function anim(){
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      let alive = false;
      parts.forEach(p => {
        if (p.life <= 0) return;
        alive = true;
        p.x += p.vx; p.y += p.vy; p.vy += p.g;
        p.rot += p.vr; p.life -= 0.008;
        ctx.save();
        ctx.translate(p.x, p.y); ctx.rotate(p.rot);
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.fillStyle = p.color;
        ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 1.5);
        ctx.restore();
      });
      if (alive) requestAnimationFrame(anim);
      else ctx.clearRect(0, 0, canvas.width, canvas.height);
    })();
  }
  window.confetti = confetti;

  // ===== Contact form =====
  const form = document.getElementById('contactForm');
  if (form) {
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const msg = document.getElementById('formMsg');
      const data = Object.fromEntries(new FormData(form));
      data.lang = form.dataset.lang || LANG;
      const sendLabel = btn.dataset.sendLabel || btn.textContent;
      btn.disabled = true;
      btn.textContent = btn.dataset.sendingLabel || '...';
      msg.className = 'form-msg'; msg.textContent = '';
      try {
        const res = await fetch('/api/contact', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(data)
        });
        const j = await res.json();
        if (j.ok) {
          msg.classList.add('success');
          msg.textContent = '✅ ' + j.message;
          form.reset();
          confetti();
          toast('🎉 ' + j.message, 'success', 4000);
        } else {
          msg.classList.add('error');
          msg.textContent = '❌ ' + (j.error || T.form_error || 'Error');
          toast((j.error || T.form_error || 'Error'), 'error', 3000);
        }
      } catch (err) {
        msg.classList.add('error');
        msg.textContent = '❌ ' + (T.form_network_error || 'Network error');
        toast((T.form_network_error || 'Network error'), 'error', 3000);
      } finally {
        btn.disabled = false;
        btn.textContent = sendLabel;
      }
    });
  }

  // ===== PDF =====
  const pdfBtn = document.getElementById('downloadPdfBtn');
  if (pdfBtn) pdfBtn.addEventListener('click', () => {
    document.querySelectorAll('.reveal').forEach(el => el.classList.add('show'));
    setTimeout(() => window.print(), 100);
  });

  // ===== Fun fact =====
  function showRandomFact(){
    const facts = (R.fun_facts || []);
    if (!facts.length) return;
    const f = facts[Math.floor(Math.random() * facts.length)];
    toast('🎲 ' + f, 'info', 4500);
  }
  const factBtn = document.getElementById('funFactBtn');
  if (factBtn) factBtn.addEventListener('click', showRandomFact);
  window.showRandomFact = showRandomFact;

  // ===== Share =====
  async function sharePage(){
    const data = { title: document.title, text: (R.hero_desc || '').slice(0,100), url: location.href };
    if (navigator.share) {
      try { await navigator.share(data); return; }
      catch(e) { if (e.name === 'AbortError') return; }
    }
    try {
      await navigator.clipboard.writeText(location.href);
      toast('🔗 ' + (T.toast_shared || 'Copied!'), 'success');
    } catch(e) {
      toast('🔗 ' + location.href, 'info', 4000);
    }
  }
  const shareBtn = document.getElementById('shareBtn');
  if (shareBtn) shareBtn.addEventListener('click', sharePage);
  window.sharePage = sharePage;

  // ===== Terminal =====
  let openTerminal = () => {};
  (function(){
    const overlay = document.querySelector('.terminal-overlay');
    const input = document.querySelector('.terminal-input');
    const body = document.querySelector('.terminal-body');
    const closeBtn = document.querySelector('.terminal-close');
    if (!overlay || !input || !body) return;

    const PROMPT = 'visitor@mas:~$';
    let initialized = false;

    function appendLine(html){
      const line = document.createElement('div');
      line.className = 'terminal-line';
      line.innerHTML = html;
      body.appendChild(line);
      body.scrollTop = body.scrollHeight;
    }
    function appendLines(arr){ if (arr && arr.length) arr.forEach(l => appendLine(l)); }

    const commands = {
      help: () => [
        '<span style="color:#00b4d8">Available commands:</span>',
        '  <span style="color:#fff">help</span>              Show this',
        '  <span style="color:#fff">whoami</span>            About me',
        '  <span style="color:#fff">skills</span>            My skills',
        '  <span style="color:#fff">experience</span>        Work experience',
        '  <span style="color:#fff">projects</span>          My projects',
        '  <span style="color:#fff">contact</span>           Contact info',
        '  <span style="color:#fff">theme [name]</span>      Change theme',
        '  <span style="color:#fff">clear</span>             Clear screen',
        '  <span style="color:#fff">exit</span>              Close',
      ],
      whoami: () => [
        `<span style="color:#00ff41">${R.name || 'User'}</span>`,
        (R.bio || '').replace(/<[^>]+>/g, ''),
      ],
      skills: () => [
        '<span style="color:#00b4d8">Skills:</span>',
        ...(R.skills || []).map(s => `  • ${s.name}: ${s.percent}%`),
      ],
      experience: () => [
        '<span style="color:#00b4d8">Experience:</span>',
        ...(R.experience || []).map(e => `  • ${e.role} @ ${e.company} (${e.date})`),
      ],
      projects: () => [
        '<span style="color:#00b4d8">Projects:</span>',
        ...(R.projects || []).map(p => `  • ${p.name}`),
      ],
      contact: () => {
        const c = R.contact || {};
        return [
          '<span style="color:#00b4d8">Contact:</span>',
          `  ✉️  ${c.email || '-'}`,
          `  ✈️  ${c.telegram_label || '-'}`,
        ];
      },
      theme: args => {
        const n = (args[0] || '').toLowerCase();
        if (THEMES.indexOf(n) === -1) return [`Usage: theme [${THEMES.join('|')}]`];
        setTheme(n);
        return [`Theme → ${n}`];
      },
      clear: () => { body.innerHTML = ''; return []; },
      exit: () => { overlay.classList.remove('open'); return []; },
    };

    input.addEventListener('keydown', e => {
      if (e.key === 'Enter') {
        const cmd = input.value.trim();
        input.value = '';
        if (!cmd) return;
        appendLine(`<span class="prompt">${PROMPT}</span> ${cmd}`);
        const parts = cmd.split(/\s+/);
        const name = parts[0].toLowerCase();
        const args = parts.slice(1);
        if (commands[name]) appendLines(commands[name](args));
        else appendLine(`<span style="color:#ff5f57">${T.term_cmd_not_found || 'Command not found'}: ${name}</span>`);
        appendLine('');
      }
    });

    if (closeBtn) closeBtn.addEventListener('click', () => overlay.classList.remove('open'));
    overlay.addEventListener('click', e => { if (e.target === overlay) overlay.classList.remove('open'); });

    openTerminal = function(){
      overlay.classList.add('open');
      if (!initialized) {
        initialized = true;
        appendLine(`<span style="color:#00b4d8">${T.term_welcome_1 || ''}</span>`);
        appendLine(`<span style="color:#888">${T.term_welcome_2 || ''}</span>`);
        appendLine('');
      }
      setTimeout(() => input.focus(), 100);
    };
    window.openTerminal = openTerminal;
  })();

  const termBtn = document.getElementById('terminalBtn');
  if (termBtn) termBtn.addEventListener('click', () => openTerminal());

  // ===== Command Palette =====
  (function(){
    const palette = document.querySelector('.cmd-palette');
    const input = document.querySelector('.cmd-input');
    const results = document.querySelector('.cmd-results');
    if (!palette || !input || !results) return;

    const commands = [
      { icon:'🏠', label: T.nav_home || 'Home', action: () => document.getElementById('hero').scrollIntoView({behavior:'smooth'}) },
      { icon:'👤', label: T.nav_about || 'About', action: () => document.getElementById('about').scrollIntoView({behavior:'smooth'}) },
      { icon:'⚡', label: T.nav_skills || 'Skills', action: () => document.getElementById('skills').scrollIntoView({behavior:'smooth'}) },
      { icon:'💼', label: T.nav_experience || 'Experience', action: () => document.getElementById('experience').scrollIntoView({behavior:'smooth'}) },
      { icon:'🚀', label: T.nav_projects || 'Projects', action: () => document.getElementById('projects').scrollIntoView({behavior:'smooth'}) },
      { icon:'💬', label: T.nav_testimonials || 'Testimonials', action: () => document.getElementById('testimonials').scrollIntoView({behavior:'smooth'}) },
      { icon:'✉️', label: T.nav_contact || 'Contact', action: () => document.getElementById('contact').scrollIntoView({behavior:'smooth'}) },
      { icon:'🌙', label:'Theme: Dark', action: () => setTheme('dark') },
      { icon:'☀️', label:'Theme: Light', action: () => setTheme('light') },
      { icon:'🌆', label:'Theme: Cyberpunk', action: () => setTheme('cyberpunk') },
      { icon:'💚', label:'Theme: Matrix', action: () => setTheme('matrix') },
      { icon:'🌅', label:'Theme: Sunset', action: () => setTheme('sunset') },
      { icon:'🌊', label:'Theme: Ocean', action: () => setTheme('ocean') },
      { icon:'⌨️', label: T.cmd_terminal || 'Open terminal', action: () => openTerminal() },
      { icon:'📄', label: T.btn_download_pdf || 'Download PDF', action: () => { const b = document.getElementById('downloadPdfBtn'); if (b) b.click(); } },
      { icon:'🎲', label: T.cmd_fact || 'Random fact', action: () => showRandomFact() },
      { icon:'📧', label: T.cmd_copy_email || 'Copy email', action: () => {
        const email = (R.contact && R.contact.email) || '';
        if (navigator.clipboard) navigator.clipboard.writeText(email).then(() => toast('📧 ' + email, 'success'));
      }},
      { icon:'🔗', label: T.btn_share || 'Share', action: () => sharePage() },
      { icon:'🌐', label: T.lang_switch || 'Switch language', action: () => {
        location.href = '/' + (LANG === 'fa' ? 'en' : 'fa');
      }},
    ];

    let filtered = commands.slice();
    let activeIdx = 0;

    function render(){
      results.innerHTML = '';
      if (!filtered.length) {
        results.innerHTML = `<div class="cmd-empty">${T.cmd_empty || 'No results'}</div>`;
        return;
      }
      filtered.forEach((cmd, i) => {
        const el = document.createElement('div');
        el.className = 'cmd-item' + (i === activeIdx ? ' active' : '');
        el.innerHTML = `<span class="cmd-icon">${cmd.icon}</span><span class="cmd-label">${cmd.label}</span>`;
        el.addEventListener('click', () => exec(cmd));
        el.addEventListener('mouseenter', () => { activeIdx = i; render(); });
        results.appendChild(el);
      });
    }
    function exec(cmd){ closePalette(); setTimeout(cmd.action, 100); }
    function filter(q){
      const s = q.toLowerCase().trim();
      filtered = s ? commands.filter(c => c.label.toLowerCase().indexOf(s) !== -1) : commands.slice();
      activeIdx = 0; render();
    }
    function openPalette(){
      palette.classList.add('open');
      input.value = ''; filter('');
      setTimeout(() => input.focus(), 60);
    }
    function closePalette(){ palette.classList.remove('open'); }
    window.openCommandPalette = openPalette;

    input.addEventListener('input', () => filter(input.value));
    input.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); activeIdx = Math.min(activeIdx + 1, filtered.length - 1); render(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); activeIdx = Math.max(activeIdx - 1, 0); render(); }
      else if (e.key === 'Enter') { e.preventDefault(); if (filtered[activeIdx]) exec(filtered[activeIdx]); }
      else if (e.key === 'Escape') closePalette();
    });
    palette.addEventListener('click', e => { if (e.target === palette) closePalette(); });
    document.addEventListener('keydown', e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openPalette(); }
      if (e.key === 'Escape') closePalette();
    });
  })();

  // ===== Konami Code =====
  (function(){
    const CODE = ['ArrowUp','ArrowUp','ArrowDown','ArrowDown','ArrowLeft','ArrowRight','ArrowLeft','ArrowRight','b','a'];
    let idx = 0;
    document.addEventListener('keydown', e => {
      if (e.key === CODE[idx] || e.key.toLowerCase() === CODE[idx]) {
        idx++;
        if (idx === CODE.length) { idx = 0; activateSecret(); }
      } else { idx = 0; }
    });
    function activateSecret(){
      confetti();
      toast(T.toast_secret || '🎮 Secret!', 'success', 5000);
      matrixRain();
    }
    function matrixRain(){
      const canvas = document.createElement('canvas');
      canvas.style.cssText = 'position:fixed;inset:0;z-index:9999;pointer-events:none;opacity:0.95';
      document.body.appendChild(canvas);
      canvas.width = innerWidth; canvas.height = innerHeight;
      const ctx = canvas.getContext('2d');
      const chars = 'アイウエオカキクケコ0123456789ABCDEFGHIJKLMNOP';
      const fs = 16;
      const cols = Math.floor(canvas.width / fs);
      const drops = Array(cols).fill(1);
      let frames = 0;
      (function draw(){
        ctx.fillStyle = 'rgba(0,0,0,0.05)';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = '#00ff41';
        ctx.font = fs + 'px monospace';
        for (let i = 0; i < drops.length; i++) {
          const text = chars[Math.floor(Math.random() * chars.length)];
          ctx.fillText(text, i * fs, drops[i] * fs);
          if (drops[i] * fs > canvas.height && Math.random() > 0.975) drops[i] = 0;
          drops[i]++;
        }
        frames++;
        if (frames < 300) requestAnimationFrame(draw);
        else {
          canvas.style.transition = 'opacity 1s';
          canvas.style.opacity = '0';
          setTimeout(() => canvas.remove(), 1100);
        }
      })();
    }
  })();

  // ============================================================
  //  20 NEW VISUAL FEATURES
  // ============================================================

  // #1 Glitch Text
  (function(){
    if (REDUCED) return;
    const h1 = document.querySelector('.hero h1');
    if (!h1) return;
    setInterval(() => {
      h1.classList.add('glitching');
      setTimeout(() => h1.classList.remove('glitching'), 420);
    }, 6000);
  })();

  // #5 Cursor Sparkle Trail
  (function(){
    if (REDUCED || matchMedia('(pointer: coarse)').matches) return;
    let last = 0;
    const colors = ['#a855f7', '#22d3ee', '#ec4899', '#6366f1'];
    document.addEventListener('mousemove', e => {
      const now = performance.now();
      if (now - last < 45) return;
      last = now;
      const s = document.createElement('div');
      s.className = 'sparkle';
      const color = colors[Math.floor(Math.random() * colors.length)];
      s.style.left = e.clientX + 'px';
      s.style.top = e.clientY + 'px';
      s.style.background = color;
      s.style.boxShadow = `0 0 12px ${color}, 0 0 4px ${color}`;
      const size = 4 + Math.random() * 6;
      s.style.width = s.style.height = size + 'px';
      document.body.appendChild(s);
      requestAnimationFrame(() => {
        s.style.opacity = '0';
        s.style.transform = `translate(-50%, -50%) scale(0) translateY(-20px)`;
      });
      setTimeout(() => s.remove(), 850);
    }, { passive: true });
  })();

  // #7 Persian-safe Section Title Reveal
  // Never wrap individual Persian letters in spans: Arabic-script shaping
  // requires adjacent characters to remain in the same text run.
  (function(){
    const titles = document.querySelectorAll('.section-title');
    if (!('IntersectionObserver' in window)) {
      titles.forEach(title => title.classList.add('title-ready'));
      return;
    }
    const obs = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('title-ready');
          obs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.25 });
    titles.forEach(title => obs.observe(title));
  })();

  // #9 3D Tilt Testimonials
  (function(){
    if (REDUCED) return;
    document.querySelectorAll('.testimonial').forEach(t => {
      t.addEventListener('mousemove', e => {
        const r = t.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        t.style.transform = `perspective(900px) rotateY(${x * 10}deg) rotateX(${-y * 10}deg)`;
      });
      t.addEventListener('mouseleave', () => { t.style.transform = ''; });
    });
  })();

  // #12 Magnetic Section Titles
  (function(){
    if (REDUCED) return;
    document.querySelectorAll('.section-title').forEach(title => {
      title.addEventListener('mousemove', e => {
        const r = title.getBoundingClientRect();
        const x = (e.clientX - r.left - r.width / 2) * 0.08;
        const y = (e.clientY - r.top - r.height / 2) * 0.08;
        title.style.transform = `translate(${x}px, ${y}px)`;
      });
      title.addEventListener('mouseleave', () => { title.style.transform = ''; });
    });
  })();

  // #13 Avatar 3D Tilt
  (function(){
    if (REDUCED) return;
    const avatar = document.querySelector('.avatar');
    if (!avatar) return;
    avatar.addEventListener('mousemove', e => {
      const r = avatar.getBoundingClientRect();
      const x = (e.clientX - r.left - r.width / 2) / r.width;
      const y = (e.clientY - r.top - r.height / 2) / r.height;
      avatar.style.transform = `perspective(700px) rotateY(${x * 25}deg) rotateX(${-y * 25}deg) scale(1.05)`;
    });
    avatar.addEventListener('mouseleave', () => { avatar.style.transform = ''; });
  })();

  // #16 Spotlight Overlay
  (function(){
    const s = document.querySelector('.spotlight');
    if (!s || REDUCED || matchMedia('(pointer: coarse)').matches) return;
    document.addEventListener('mousemove', e => {
      s.style.setProperty('--cx', e.clientX + 'px');
      s.style.setProperty('--cy', e.clientY + 'px');
    }, { passive: true });
  })();

  // #17 Chromatic Hover
  (function(){
    document.querySelectorAll('.contact-link, .author-name, .timeline-item h3, .project-card h3')
      .forEach(el => el.classList.add('chromatic'));
  })();

  // #20 Skill Ring Pulse Waves
  (function(){
    document.querySelectorAll('.skill-ring').forEach(ring => {
      const obs = new IntersectionObserver(es => {
        if (es[0].isIntersecting) {
          setTimeout(() => ring.classList.add('pulsed'), 1700);
          obs.disconnect();
        }
      }, { threshold: 0.5 });
      obs.observe(ring);
    });
  })();


  // ===== ULTRA PREMIUM INTERACTIONS (20-feature suite) =====
  // 1-3: cinematic depth, glass profile and animated technology orbit are styled in CSS.
  // 4 + 18: project cards open the existing case-study modal; add a polished transition.
  // 5-10: existing spotlight, 3D tilt, stats, timeline and scroll reveals are enhanced here.
  (function(){
    const progress=document.querySelector('.nx-reading');
    const update=()=>{if(!progress)return;const max=document.documentElement.scrollHeight-innerHeight;progress.style.width=(max>0?scrollY/max*100:0)+'%'};
    addEventListener('scroll',update,{passive:true});update();
  })();
  // 11: animated image/profile frame treatment, using the actual profile avatar (no fabricated photo).
  (function(){const a=document.querySelector('.avatar-wrap');if(a)a.classList.add('nx-image-frame');})();
  // 12: active section map/navigation dots.
  (function(){
    const sections=[...document.querySelectorAll('section[id]')];
    if(!('IntersectionObserver' in window))return;
    const io=new IntersectionObserver(entries=>entries.forEach(e=>{
      if(e.isIntersecting){document.querySelectorAll('.section-dots a').forEach(a=>a.classList.toggle('active',a.dataset.target===e.target.id));}
    }),{rootMargin:'-35% 0px -55% 0px'});sections.forEach(s=>io.observe(s));
  })();
  // 13: glass modal skill details, populated from the existing skill data.
  (function(){
    const modal=document.getElementById('nxSkillDetail'),title=document.getElementById('nxSkillTitle'),body=document.getElementById('nxSkillText');
    if(!modal)return;
    document.querySelectorAll('.skill-ring').forEach((ring,i)=>{
      ring.setAttribute('tabindex','0');ring.setAttribute('role','button');
      const skill=(R.skills||[])[i]||{};
      const open=()=>{title.textContent=skill.name||'Skill';body.textContent=(skill.percent??'—')+'% — '+(LANG==='fa'?'سطح ثبت‌شده این مهارت در پروفایل':'Recorded proficiency in this profile');modal.classList.add('open')};
      ring.addEventListener('click',open);ring.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open()}});
    });
    const close=()=>modal.classList.remove('open');modal.querySelector('.nx-skill-close').addEventListener('click',close);modal.addEventListener('click',e=>{if(e.target===modal)close()});addEventListener('keydown',e=>{if(e.key==='Escape')close()});
  })();
  // 14: theme palette is wired to the site's existing theme engine and remembered locally.
  (function(){
    document.querySelectorAll('[data-nx-theme]').forEach(btn=>btn.addEventListener('click',()=>{
      const theme=btn.dataset.nxTheme;
      if(typeof window.setTheme==='function') window.setTheme(theme);
      else document.documentElement.dataset.theme=theme;
    }));
  })();
  // 15: skill rings get a detail panel; 16: smooth page transition for internal anchors.
  (function(){
    const layer=document.querySelector('.nx-transition');if(!layer||REDUCED)return;
    document.querySelectorAll('a[href^="#"]').forEach(a=>a.addEventListener('click',e=>{
      const target=document.querySelector(a.getAttribute('href'));if(!target)return;
      if(a.closest('.nx-dock'))return;
      layer.classList.remove('go');void layer.offsetWidth;layer.classList.add('go');
    }));
  })();
  // 17: constellation layer reuses the existing particle canvas; add subtle glow to key surfaces.
  document.querySelectorAll('.nx-orbit-card,.nx-control-card,.nx-dash-item').forEach(el=>el.classList.add('chromatic'));
  // 19: vertical left quick dock; back-to-top is handled by the shared button logic above.
  // 20: cinematic footer signature and refined end-of-page reveal.
  (function(){const f=document.querySelector('footer');if(f&&'IntersectionObserver'in window){const o=new IntersectionObserver(es=>{if(es[0].isIntersecting){f.classList.add('show');o.disconnect()}},{threshold:.2});o.observe(f)}})();


  // ===== NEXORA 30 WORLD INTERACTIONS (isolated from existing modules) =====
  (function(){
    const root=document.querySelector('.nx30-universe'); if(!root) return;
    const reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    // Category filters keep all 30 experiences available without crowding the page.
    const filterButtons=[...root.querySelectorAll('.nx30-filters [data-filter]')];
    const cards=[...root.querySelectorAll('.nx30-card[data-group]')];
    const resultCount=root.querySelector('.nx30-results b');
    cards.forEach(card=>{card.hidden=card.dataset.group!=='cinema';});
    if(resultCount)resultCount.textContent='۶';
    filterButtons.forEach(button=>button.addEventListener('click',()=>{
      const filter=button.dataset.filter;
      filterButtons.forEach(item=>{const active=item===button;item.classList.toggle('active',active);item.setAttribute('aria-pressed',String(active));});
      let visible=0;
      cards.forEach(card=>{const show=filter==='all'||card.dataset.group===filter;card.hidden=!show;if(show)visible++;});
      if(resultCount)resultCount.textContent=String(visible);
    }));
    // DNA strand positions are deterministic and responsive.
    root.querySelectorAll('.nx30-dna i').forEach((el,i)=>{el.style.top=(i*10)+'px';el.style.animationDelay=(-i*.2)+'s'});
    root.querySelectorAll('.nx30-tunnel i').forEach((el,i)=>{const size=35+i*17;el.style.width=size+'px';el.style.height=size+'px';el.style.animationDelay=(-i*.5)+'s'});
    // The cube rotates in controlled 90-degree increments.
    const cube=root.querySelector('.nx30-cube-control');
    if(cube){let turn=0;cube.addEventListener('click',()=>{turn++;cube.querySelector('.nx30-cube').style.transform=`rotateX(${-25+turn*90}deg) rotateY(${35+turn*90}deg)`;});}
    // The curtain and vault are actual user-triggered reveals.
    root.querySelectorAll('.nx30-curtain-control,.nx30-vault-control').forEach(btn=>btn.addEventListener('click',()=>btn.classList.toggle('is-open')));
    // Star map highlights the selected constellation node.
    root.querySelectorAll('.nx30-stars button').forEach(btn=>btn.addEventListener('click',()=>{root.querySelectorAll('.nx30-stars button').forEach(x=>x.style.color='');btn.style.color='#22d3ee';btn.style.transform='scale(1.55)';setTimeout(()=>btn.style.transform='',350)}));
    // Crystal selection changes the active specimen.
    root.querySelectorAll('.nx30-crystals button').forEach(btn=>btn.addEventListener('click',()=>{root.querySelectorAll('.nx30-crystals button').forEach(x=>x.classList.remove('selected'));btn.classList.add('selected')}));
    // Pointer depth is limited to fine pointers and never intercepts navigation.
    if(!reduced && matchMedia('(pointer:fine)').matches){
      root.querySelectorAll('.nx30-magnet,.nx30-parallax,.nx30-id').forEach(el=>{
        el.addEventListener('pointermove',e=>{const r=el.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;el.style.transform=`perspective(700px) rotateX(${(-y*9).toFixed(2)}deg) rotateY(${(x*11).toFixed(2)}deg) translateZ(5px)`;});
        el.addEventListener('pointerleave',()=>{el.style.transform='';});
      });
    }
    // The particle mark has a visible dissolve/re-form cycle on activation.
    const particle=root.querySelector('.nx30-particles');
    if(particle){particle.tabIndex=0;particle.setAttribute('role','button');particle.setAttribute('aria-label','پراکنده و جمع شدن ذرات لوگو');const burst=()=>{particle.classList.remove('burst');void particle.offsetWidth;particle.classList.add('burst');};particle.addEventListener('click',burst);particle.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();burst();}});}
  })();

})();
"""

# ============================================================
#  قالب اصلی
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
<canvas class="dot-grid"></canvas>
<canvas class="particles"></canvas>
<div class="scroll-progress"></div>
<div class="cursor-dot"></div>
<div class="cursor-ring"></div>
<div class="spotlight"></div>

<div class="preloader">
  <div class="preloader-name">{{ r.name }}</div>
  <div class="preloader-bar"><div class="preloader-fill"></div></div>
  <div class="preloader-percent">0%</div>
</div>

<nav>
  <a href="/studio" class="nav-link studio-nav-link">{{ t.studio_link }}</a>
  <a href="#hero" class="nav-link">{{ t.nav_home }}</a>
  <a href="#about" class="nav-link">{{ t.nav_about }}</a>
  <a href="#skills" class="nav-link">{{ t.nav_skills }}</a>
  <a href="#experience" class="nav-link">{{ t.nav_experience }}</a>
  <a href="#projects" class="nav-link">{{ t.nav_projects }}</a>
  <a href="#testimonials" class="nav-link">{{ t.nav_testimonials }}</a>
  <a href="#contact" class="nav-link">{{ t.nav_contact }}</a>
  <a href="/{{ other_lang }}" class="nav-link" title="Switch language">{{ other_lang_label }}</a>
  <button class="icon-btn" id="terminalBtn" title="{{ t.btn_terminal }}" aria-label="{{ t.btn_terminal }}">⌨️</button>
  <button class="icon-btn theme-toggle" title="Theme" aria-label="Theme">🌙</button>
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
  <div class="aurora"></div>
  <div class="grid-floor"></div>
  <div class="liquid-blob"></div>
  <div class="orb orb-1"></div>
  <div class="orb orb-2"></div>
  <div class="orb orb-3"></div>
  <div class="hero-mesh"></div>
  <div class="hero-glow"></div>
  <div class="hero-badge">
    <span id="greeting">🌙</span>
    <span class="hero-badge-sep">•</span>
    <span id="liveClock" class="live-clock">00:00:00</span>
  </div>
  <div class="avatar-wrap"><div class="avatar">{{ r.initial }}</div></div>
  <h1 data-text="{{ r.name }}">{{ r.name }}</h1>
  <div class="typing"><span id="typing"></span><span class="cursor-blink"></span></div>
  <p class="hero-desc">{{ r.hero_desc }}</p>
  <div class="hero-btns">
    <a href="#contact" class="btn btn-primary" data-magnetic>{{ t.btn_contact }} ↗</a>
    <a href="#projects" class="btn btn-ghost" data-magnetic>{{ t.btn_projects }}</a>
    <button id="downloadPdfBtn" class="btn btn-ghost" data-magnetic>📄 {{ t.btn_download_pdf }}</button>
    <button id="shareBtn" class="btn btn-ghost" data-magnetic>🔗 {{ t.btn_share }}</button>
  </div>
</section>

<!-- NEXORA ULTRA PREMIUM: cinematic orbit, theme controls and visual dashboard -->
<div class="nx-showcase" aria-label="نمایش فناوری و کنترل ظاهر سایت">
  <div class="nx-orbit-card" data-tilt>
    <div class="nx-orbit"></div><div class="nx-orbit"></div><div class="nx-orbit"></div>
    <div class="nx-orbit-core">✦</div>
    <span class="nx-tech t1">PYTHON</span><span class="nx-tech t2">FLASK</span>
    <span class="nx-tech t3">DESIGN</span><span class="nx-tech t4">CREATIVE</span>
  </div>
  <div class="nx-control-card">
    <div><div class="nx-eyebrow">NEXORA / PERSONAL INTERFACE</div><h3>یک تجربه، چندین حال‌وهوا</h3>
    <p>رنگ و فضای بصری سایت را با یک لمس تغییر بده. طراحی مینیمال می‌ماند و فقط حال‌وهوای آن عوض می‌شود.</p></div>
    <div><div class="nx-eyebrow" style="margin-bottom:10px">COLOR ATMOSPHERE</div>
      <div class="nx-theme-swatches" aria-label="انتخاب تم">
        <button class="nx-swatch" data-nx-theme="dark" style="background:linear-gradient(135deg,#171727,#a855f7)" aria-label="تم تیره"></button>
        <button class="nx-swatch" data-nx-theme="ocean" style="background:linear-gradient(135deg,#062b3d,#22d3ee)" aria-label="تم اقیانوسی"></button>
        <button class="nx-swatch" data-nx-theme="sunset" style="background:linear-gradient(135deg,#431b37,#fb7185)" aria-label="تم غروب"></button>
        <button class="nx-swatch" data-nx-theme="cyberpunk" style="background:linear-gradient(135deg,#21113d,#f0abfc)" aria-label="تم سایبرپانک"></button>
        <button class="nx-swatch" data-nx-theme="matrix" style="background:linear-gradient(135deg,#062313,#4ade80)" aria-label="تم ماتریکس"></button>
        <button class="nx-swatch" data-nx-theme="light" style="background:linear-gradient(135deg,#fff,#a5b4fc)" aria-label="تم روشن"></button>
      </div></div>
  </div>
</div>


<section id="nx-universe" class="nx30-universe" aria-labelledby="nx30-title">
  <div class="nx30-heading"><span>THE NEXORA DIMENSION / 30 VISUAL EXPERIENCES</span>
    <h2 id="nx30-title">جهان <em>فراتر از طراحی</em></h2>
    <p>۳۰ تجربه بصری زنده؛ هرکدام با جلوه و رفتار اختصاصی، در کنار امکانات اصلی سایت.</p>
    <div class="nx30-count"><b>30</b><span>VISUAL WORLDS</span><i></i><span>INTERACTIVE / IMMERSIVE</span></div>
  </div>

  <nav class="nx30-filters" aria-label="دسته‌بندی تجربه‌های بصری">
    <button type="button" class="active" data-filter="all" aria-pressed="true">همه <b>۳۰</b></button>
    <button type="button" data-filter="cinema" aria-pressed="false">سینمایی <b>۶</b></button>
    <button type="button" data-filter="design" aria-pressed="false">طراحی و نور <b>۶</b></button>
    <button type="button" data-filter="interaction" aria-pressed="false">تعامل هوشمند <b>۶</b></button>
    <button type="button" data-filter="experience" aria-pressed="false">تجربه‌های ویژه <b>۶</b></button>
    <button type="button" data-filter="universe" aria-pressed="false">جهان‌های دیجیتال <b>۶</b></button>
  </nav>
  <div class="nx30-results" aria-live="polite"><span>در حال نمایش</span> <b>۳۰</b> <span>تجربه</span></div>
  <div class="nx30-grid">
    <article class="nx30-card nx30-portal" data-nx30="portal" data-group="cinema"><div class="nx30-stage"><div class="nx30-portal"><i></i><i></i><i></i><b>NX</b></div></div><div class="nx30-copy"><span class="nx30-index">01 / 30</span><h3>درگاه سه‌بعدی</h3><p>درگاه نورانی با حلقه‌های متحرک و عمق فضایی</p></div></article>
    <article class="nx30-card nx30-holo" data-nx30="holo" data-group="cinema"><div class="nx30-stage"><div class="nx30-holo" data-label="NEXORA">NEXORA</div></div><div class="nx30-copy"><span class="nx30-index">02 / 30</span><h3>نوشته هولوگرافیک</h3><p>عنوان هولوگرافیک با درخشش و لایه‌های رنگی</p></div></article>
    <article class="nx30-card nx30-metal" data-nx30="metal" data-group="cinema"><div class="nx30-stage"><div class="nx30-metal"></div></div><div class="nx30-copy"><span class="nx30-index">03 / 30</span><h3>مجسمه فلزی</h3><p>گوی فلزی سه‌بعدی با انعکاس متحرک</p></div></article>
    <article class="nx30-card nx30-rings" data-nx30="rings" data-group="cinema"><div class="nx30-stage"><div class="nx30-rings"><i></i><i></i><i></i><b>✦</b></div></div><div class="nx30-copy"><span class="nx30-index">04 / 30</span><h3>حلقه‌های انرژی</h3><p>حلقه‌های انرژی چرخان در اطراف هسته</p></div></article>
    <article class="nx30-card nx30-liquid" data-nx30="liquid" data-group="cinema"><div class="nx30-stage"><div class="nx30-liquid"></div></div><div class="nx30-copy"><span class="nx30-index">05 / 30</span><h3>اقیانوس کروم</h3><p>سطح کروم مایع با موج‌های زنده</p></div></article>
    <article class="nx30-card nx30-city" data-nx30="city" data-group="cinema"><div class="nx30-stage"><div class="nx30-city"><i style="--h:48px;--d:-0.0s"></i><i style="--h:72px;--d:-0.4s"></i><i style="--h:58px;--d:-0.8s"></i><i style="--h:92px;--d:-1.2000000000000002s"></i><i style="--h:64px;--d:-1.6s"></i><i style="--h:80px;--d:-2.0s"></i><i style="--h:52px;--d:-2.4000000000000004s"></i><i style="--h:70px;--d:-2.8000000000000003s"></i></div></div><div class="nx30-copy"><span class="nx30-index">06 / 30</span><h3>شهر دیجیتالی</h3><p>خط افق شهر دیجیتال با ساختمان‌های نورانی</p></div></article>
    <article class="nx30-card nx30-globe" data-nx30="globe" data-group="design"><div class="nx30-stage"><div class="nx30-globe"><i></i><i></i><i></i><b>✧</b></div></div><div class="nx30-copy"><span class="nx30-index">07 / 30</span><h3>کره هولوگرافیک</h3><p>کره دیجیتالی با مدارها و خطوط طول و عرض</p></div></article>
    <article class="nx30-card nx30-type" data-nx30="type" data-group="design"><div class="nx30-stage"><div class="nx30-bigtype">NEX<br>ORA</div></div><div class="nx30-copy"><span class="nx30-index">08 / 30</span><h3>تایپوگرافی غول‌آسا</h3><p>حروف عظیم لایه‌دار در عمق</p></div></article>
    <article class="nx30-card nx30-prism" data-nx30="prism" data-group="design"><div class="nx30-stage"><div class="nx30-prisms"><i></i><i></i><i></i></div></div><div class="nx30-copy"><span class="nx30-index">09 / 30</span><h3>منشورهای نوری</h3><p>منشورهای رنگی با شکست نور</p></div></article>
    <article class="nx30-card nx30-layers" data-nx30="layers" data-group="design"><div class="nx30-stage"><div class="nx30-layers"><i>01 / VISION</i><i>02 / DESIGN</i><i>03 / FUTURE</i></div></div><div class="nx30-copy"><span class="nx30-index">10 / 30</span><h3>پنل‌های چندلایه</h3><p>پنل‌های شیشه‌ای شناور و عمق‌دار</p></div></article>
    <article class="nx30-card nx30-magnet" data-nx30="magnet" data-group="design"><div class="nx30-stage"><div class="nx30-magnet"><b>✦</b><i>MOVE</i><b>✧</b></div></div><div class="nx30-copy"><span class="nx30-index">11 / 30</span><h3>جذب مغناطیسی</h3><p>عناصر واکنش‌گرا به حرکت اشاره‌گر</p></div></article>
    <article class="nx30-card nx30-cube" data-nx30="cube" data-group="design"><div class="nx30-stage"><button type="button" class="nx30-cube-control" aria-label="چرخاندن مکعب"><span class="nx30-cube"><i>NX</i><i>01</i><i>✦</i><i>02</i><i>GO</i><i>∞</i></span></button></div><div class="nx30-copy"><span class="nx30-index">12 / 30</span><h3>مکعب بازشونده</h3><p>مکعب سه‌بعدی قابل چرخش با کلیک</p></div></article>
    <article class="nx30-card nx30-laser" data-nx30="laser" data-group="interaction"><div class="nx30-stage"><div class="nx30-laser"><i></i><b>SCANNING SURFACE</b></div></div><div class="nx30-copy"><span class="nx30-index">13 / 30</span><h3>اسکنر لیزری</h3><p>پرتو اسکن متحرک روی سطح</p></div></article>
    <article class="nx30-card nx30-particles" data-nx30="particles" data-group="interaction"><div class="nx30-stage"><div class="nx30-particles"><b>N</b></div></div><div class="nx30-copy"><span class="nx30-index">14 / 30</span><h3>ساخت لوگو با ذرات</h3><p>ذرات نورانی که جمع و پراکنده می‌شوند</p></div></article>
    <article class="nx30-card nx30-parallax" data-nx30="parallax" data-group="interaction"><div class="nx30-stage"><div class="nx30-parallax"><i></i><i></i><b>DEPTH</b></div></div><div class="nx30-copy"><span class="nx30-index">15 / 30</span><h3>پارالاکس چندلایه</h3><p>لایه‌های عمقی با حرکت ماوس</p></div></article>
    <article class="nx30-card nx30-museum" data-nx30="museum" data-group="interaction"><div class="nx30-stage"><div class="nx30-museum"><i>✦</i><i>◈</i><i>✧</i></div></div><div class="nx30-copy"><span class="nx30-index">16 / 30</span><h3>موزه دیجیتالی</h3><p>ویترین‌های نمایشگاهی با قاب‌های نورانی</p></div></article>
    <article class="nx30-card nx30-film" data-nx30="film" data-group="interaction"><div class="nx30-stage"><div class="nx30-film"><i>✦</i><i>✦</i><i>✦</i><i>✦</i><i>✦</i></div></div><div class="nx30-copy"><span class="nx30-index">17 / 30</span><h3>گالری فیلم‌گونه</h3><p>نوار فیلم متحرک با فریم‌های متوالی</p></div></article>
    <article class="nx30-card nx30-trophy" data-nx30="trophy" data-group="interaction"><div class="nx30-stage"><div class="nx30-trophy"><b>♛</b><i>01</i><i>02</i><i>03</i></div></div><div class="nx30-copy"><span class="nx30-index">18 / 30</span><h3>تالار افتخارات</h3><p>جام‌ها و مدال‌های سه‌بعدی</p></div></article>
    <article class="nx30-card nx30-dna" data-nx30="dna" data-group="experience"><div class="nx30-stage"><div class="nx30-dna"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div><div class="nx30-copy"><span class="nx30-index">19 / 30</span><h3>مارپیچ DNA</h3><p>دو رشته مارپیچ نورانی</p></div></article>
    <article class="nx30-card nx30-curtain" data-nx30="curtain" data-group="experience"><div class="nx30-stage"><button type="button" class="nx30-curtain-control">نمایش صحنه <span class="nx30-curtain"><i></i><i></i><b>REVEAL</b></span></button></div><div class="nx30-copy"><span class="nx30-index">20 / 30</span><h3>پرده سینمایی</h3><p>پرده‌های متحرک برای نمایش محتوای ویژه</p></div></article>
    <article class="nx30-card nx30-id" data-nx30="id" data-group="experience"><div class="nx30-stage"><div class="nx30-id"><b>NX</b><span>CREATIVE ID</span><strong>IDENTITY / 001</strong><small>ACCESS GRANTED</small></div></div><div class="nx30-copy"><span class="nx30-index">21 / 30</span><h3>کارت هویت زنده</h3><p>کارت هویت شیشه‌ای با جزئیات درخشان</p></div></article>
    <article class="nx30-card nx30-core" data-nx30="core" data-group="experience"><div class="nx30-stage"><div class="nx30-core"><i></i><i></i><b>CORE</b></div></div><div class="nx30-copy"><span class="nx30-index">22 / 30</span><h3>هسته انرژی</h3><p>هسته مرکزی ضربان‌دار با حلقه‌های نور</p></div></article>
    <article class="nx30-card nx30-command" data-nx30="command" data-group="experience"><div class="nx30-stage"><div class="nx30-command"><i>01 / SYSTEM</i><i>02 / VISUAL</i><i>03 / CONTROL</i><b>● ONLINE</b></div></div><div class="nx30-copy"><span class="nx30-index">23 / 30</span><h3>اتاق فرمان</h3><p>چیدمان پنل‌های کنترلی و نمایشگرهای زنده</p></div></article>
    <article class="nx30-card nx30-infinity" data-nx30="infinity" data-group="experience"><div class="nx30-stage"><div class="nx30-infinity">∞</div></div><div class="nx30-copy"><span class="nx30-index">24 / 30</span><h3>نماد بی‌نهایت</h3><p>نماد بی‌نهایت سه‌بعدی و نورانی</p></div></article>
    <article class="nx30-card nx30-tunnel" data-nx30="tunnel" data-group="universe"><div class="nx30-stage"><div class="nx30-tunnel"><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div><div class="nx30-copy"><span class="nx30-index">25 / 30</span><h3>تونل بی‌نهایت</h3><p>تونل عمقی با حلقه‌های تو در تو</p></div></article>
    <article class="nx30-card nx30-stars" data-nx30="stars" data-group="universe"><div class="nx30-stage"><div class="nx30-stars"><button type="button" aria-label="ستاره 1">✦</button><button type="button" aria-label="ستاره 2">✦</button><button type="button" aria-label="ستاره 3">✦</button><button type="button" aria-label="ستاره 4">✦</button><button type="button" aria-label="ستاره 5">✦</button><button type="button" aria-label="ستاره 6">✦</button><button type="button" aria-label="ستاره 7">✦</button><b>CONSTELLATION</b></div></div><div class="nx30-copy"><span class="nx30-index">26 / 30</span><h3>نقشه ستاره‌ای</h3><p>صورت فلکی تعاملی با نقاط قابل انتخاب</p></div></article>
    <article class="nx30-card nx30-vault" data-nx30="vault" data-group="universe"><div class="nx30-stage"><button type="button" class="nx30-vault-control"><span class="nx30-vault"><i></i><b>NX</b></span><small>برای باز کردن کلیک کن</small></button></div><div class="nx30-copy"><span class="nx30-index">27 / 30</span><h3>گاوصندوق دیجیتالی</h3><p>درِ گاوصندوق چرخان و قابل بازشدن</p></div></article>
    <article class="nx30-card nx30-time" data-nx30="time" data-group="universe"><div class="nx30-stage"><div class="nx30-time"><i><b>01</b><small>ERA</small></i><i><b>02</b><small>ERA</small></i><i><b>03</b><small>ERA</small></i><i><b>04</b><small>ERA</small></i></div></div><div class="nx30-copy"><span class="nx30-index">28 / 30</span><h3>تونل سفر زمان</h3><p>ایستگاه‌های زمانی در مسیر سه‌بعدی</p></div></article>
    <article class="nx30-card nx30-beams" data-nx30="beams" data-group="universe"><div class="nx30-stage"><div class="nx30-beams"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div></div><div class="nx30-copy"><span class="nx30-index">29 / 30</span><h3>نور حجمی</h3><p>پرتوهای حجمی از بالای صحنه</p></div></article>
    <article class="nx30-card nx30-crystals" data-nx30="crystals" data-group="universe"><div class="nx30-stage"><div class="nx30-crystals"><button type="button"><i></i></button><button type="button"><i></i></button><button type="button"><i></i></button><button type="button"><i></i></button><button type="button"><i></i></button></div></div><div class="nx30-copy"><span class="nx30-index">30 / 30</span><h3>کریستال‌های دیجیتال</h3><p>کریستال‌های چندوجهی شناور و قابل انتخاب</p></div></article>
  </div>
</section>

<section id="about">
  <div class="section-tag">{{ t.tag_about }}</div>
  <h2 class="section-title">{{ t.title_about }} <span class="scramble">{{ t.title_about_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_about }}</p>
  <div class="about-grid">
    <div>
      <div class="about-card reveal">{{ r.bio|safe }}</div>
      <button class="fun-fact-btn" id="funFactBtn">{{ t.btn_fun_fact }}</button>
    </div>
    <div class="stats-grid">
      {% for s in r.stats %}
      <div class="stat reveal d{{ loop.index0 % 3 + 1 }}">
        <div class="stat-num"><span data-count="{{ s.value }}">0</span>{{ s.suffix }}</div>
        <div class="stat-label">{{ t[s.label_key] }}</div>
      </div>
      {% endfor %}
    </div>
  </div>
  <div class="nx-dashboard reveal" aria-label="نمای کلی رزومه">
    <div class="nx-dash-item"><strong>{{ r.projects|length }}</strong><span>پروژه ثبت‌شده</span></div>
    <div class="nx-dash-item"><strong>{{ r.skills|length }}</strong><span>مهارت تخصصی</span></div>
    <div class="nx-dash-item"><strong>{{ r.experience|length }}</strong><span>مرحله تجربه</span></div>
  </div>
</section>

<div class="section-divider">
  <svg viewBox="0 0 1200 24" preserveAspectRatio="none">
    <defs>
      <linearGradient id="divGrad" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="transparent"/>
        <stop offset="50%" stop-color="var(--accent-2)"/>
        <stop offset="100%" stop-color="transparent"/>
      </linearGradient>
    </defs>
    <path d="M0,12 C200,2 400,22 600,12 S1000,2 1200,12"/>
  </svg>
</div>

<div class="marquee">
  <div class="marquee-inner">
    {% for s in r.skills %}<span>{{ s.name }} <b>{{ s.percent }}%</b></span>{% endfor %}
    {% for s in r.skills %}<span>{{ s.name }} <b>{{ s.percent }}%</b></span>{% endfor %}
  </div>
</div>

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

<div class="section-divider">
  <svg viewBox="0 0 1200 24" preserveAspectRatio="none">
    <defs>
      <linearGradient id="divGrad2" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="transparent"/>
        <stop offset="50%" stop-color="var(--accent-4)"/>
        <stop offset="100%" stop-color="transparent"/>
      </linearGradient>
    </defs>
    <path d="M0,12 Q300,0 600,12 T1200,12" stroke="url(#divGrad2)"/>
  </svg>
</div>

<section id="experience">
  <div class="section-tag">{{ t.tag_experience }}</div>
  <h2 class="section-title">{{ t.title_experience }} <span class="scramble">{{ t.title_experience_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_experience }}</p>
  <div class="timeline">
    {% for e in r.experience %}
    <div class="timeline-item reveal">
      <h3>{{ e.role }}</h3>
      <div class="meta">{{ e.company }} • {{ e.date }}</div>
      <p>{{ e.desc }}</p>
    </div>
    {% endfor %}
  </div>
</section>

<div class="section-divider">
  <svg viewBox="0 0 1200 24" preserveAspectRatio="none">
    <defs>
      <linearGradient id="divGrad3" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="transparent"/>
        <stop offset="50%" stop-color="var(--accent-3)"/>
        <stop offset="100%" stop-color="transparent"/>
      </linearGradient>
    </defs>
    <path d="M0,12 C300,24 500,-8 800,12 S1100,24 1200,12" stroke="url(#divGrad3)"/>
  </svg>
</div>

<section id="projects">
  <div class="section-tag">{{ t.tag_projects }}</div>
  <h2 class="section-title">{{ t.title_projects }} <span class="scramble">{{ t.title_projects_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_projects }}</p>
  {% set all_tags = [] %}
  {% for p in r.projects %}{% for tag in p.tags %}{% if tag not in all_tags %}{% set _ = all_tags.append(tag) %}{% endif %}{% endfor %}{% endfor %}
  <div class="filters">
    <button class="active" data-filter="all">{{ t.filter_all }}</button>
    {% for tag in all_tags %}
    <button data-filter="{{ tag|lower }}">{{ tag }}</button>
    {% endfor %}
  </div>
  <div class="projects-grid">
    {% for p in r.projects %}
    <article class="project-card reveal" data-project-id="{{ p.id }}" data-tilt
             data-filter-tags="{{ p.tags|join(' ')|lower }}">
      <div class="holo-layer"></div>
      <div class="proj-icon" style="background:linear-gradient({{ p.color }});">{{ p.icon }}</div>
      <div class="nx-project-caption">CASE STUDY / {{ "%02d"|format(loop.index) }}</div>
      <h3>{{ p.name }}</h3>
      <p>{{ p.short }}</p>
      <div class="tags">
        {% for tag in p.tags %}<span class="tag">{{ tag }}</span>{% endfor %}
      </div>
    </article>
    {% endfor %}
  </div>
</section>

<div class="section-divider">
  <svg viewBox="0 0 1200 24" preserveAspectRatio="none">
    <defs>
      <linearGradient id="divGrad4" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="transparent"/>
        <stop offset="50%" stop-color="var(--accent-1)"/>
        <stop offset="100%" stop-color="transparent"/>
      </linearGradient>
    </defs>
    <path d="M0,12 Q400,24 800,12 T1200,12" stroke="url(#divGrad4)"/>
  </svg>
</div>

<section id="testimonials">
  <div class="section-tag">{{ t.tag_testimonials }}</div>
  <h2 class="section-title">{{ t.title_testimonials }} <span class="scramble">{{ t.title_testimonials_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_testimonials }}</p>
  <div class="testimonials-slider reveal">
    {% for tm in r.testimonials %}
    <div class="testimonial {% if loop.first %}active{% endif %}">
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
      <button class="{% if loop.first %}active{% endif %}" data-slide="{{ loop.index0 }}" aria-label="Slide {{ loop.index }}"></button>
      {% endfor %}
    </div>
  </div>
</section>

<div class="section-divider">
  <svg viewBox="0 0 1200 24" preserveAspectRatio="none">
    <defs>
      <linearGradient id="divGrad5" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="transparent"/>
        <stop offset="50%" stop-color="var(--accent-2)"/>
        <stop offset="100%" stop-color="transparent"/>
      </linearGradient>
    </defs>
    <path d="M0,12 C200,0 400,24 600,12 S1000,0 1200,12" stroke="url(#divGrad5)"/>
  </svg>
</div>

<section id="contact">
  <div class="section-tag">{{ t.tag_contact }}</div>
  <h2 class="section-title">{{ t.title_contact }} <span class="scramble">{{ t.title_contact_accent }}</span></h2>
  <p class="section-sub">{{ t.sub_contact }}</p>
  <div class="contact-wrap">
    <div class="contact-info">
      <a class="contact-link" href="mailto:{{ r.contact.email }}">
        <span class="icon">✉️</span>
        <div>
          <div class="cl-label">{{ t.contact_email_label }}</div>
          <div>{{ r.contact.email }}</div>
        </div>
      </a>
      <a class="contact-link" href="{{ r.contact.telegram }}" target="_blank" rel="noopener">
        <span class="icon">✈️</span>
        <div>
          <div class="cl-label">{{ t.contact_telegram_label }}</div>
          <div>{{ r.contact.telegram_label }}</div>
        </div>
      </a>
    </div>
    <form class="contact-form reveal" id="contactForm" data-lang="{{ lang }}">
      <input type="text" name="name" placeholder="{{ t.form_name }}" required maxlength="100">
      <input type="email" name="email" placeholder="{{ t.form_email }}" required maxlength="200">
      <textarea name="message" placeholder="{{ t.form_message }}" required maxlength="5000"></textarea>
      <button type="submit" data-send-label="{{ t.btn_send }}" data-sending-label="{{ t.btn_sending }}">{{ t.btn_send }}</button>
      <div class="form-msg" id="formMsg"></div>
    </form>
  </div>
</section>

<footer>
  <div class="nx-footer-mark">NEXORA</div>
  <div>{{ t.footer_made }} <span class="heart">♥</span> {{ t.footer_by }} {{ r.name }}</div>
  <div class="nx-footer-sign">✦ Crafted with intention · {{ r.name }}</div>
</footer>

<dialog class="project-modal" id="projectModal">
  <div class="modal-content">
    <button class="modal-close" aria-label="{{ t.modal_close }}">✕</button>
    <div id="modalBody"></div>
  </div>
</dialog>

<div class="cmd-palette">
  <div class="cmd-box">
    <input class="cmd-input" type="text" placeholder="{{ t.cmd_placeholder }}">
    <div class="cmd-results"></div>
    <div class="cmd-footer">
      <span><kbd>↑</kbd><kbd>↓</kbd> {{ t.cmd_navigate }}</span>
      <span><kbd>↵</kbd> {{ t.cmd_select }}</span>
      <span><kbd>Esc</kbd> {{ t.cmd_close }}</span>
    </div>
  </div>
</div>

<div class="terminal-overlay">
  <div class="terminal-box">
    <div class="terminal-header">
      <div class="terminal-dots"><span></span><span></span><span></span></div>
      <div class="terminal-title">{{ t.term_title }}</div>
      <button class="terminal-close">✕</button>
    </div>
    <div class="terminal-body"></div>
    <div class="terminal-input-wrap">
      <span class="prompt">visitor@mas:~$</span>
      <input class="terminal-input" type="text" autocomplete="off">
    </div>
  </div>
</div>

<div class="toast-container"></div>
<canvas id="confettiCanvas"></canvas>
<div class="nx-reading" aria-hidden="true"></div><div class="nx-transition" aria-hidden="true"></div>
<nav class="nx-dock" aria-label="دسترسی سریع">
  <a href="#hero" title="خانه" aria-label="خانه">⌂</a>
  <a href="#about" title="درباره" aria-label="درباره">◎</a>
  <a href="#skills" title="مهارت‌ها" aria-label="مهارت‌ها">✧</a>
  <a href="#projects" title="پروژه‌ها" aria-label="پروژه‌ها">▦</a>
  <a href="#contact" title="تماس" aria-label="تماس">↗</a>
  <span class="dock-divider" aria-hidden="true"></span>
  <button type="button" class="back-to-top" id="backToTop" title="رفتن به بالا" aria-label="{{ t.btn_back_top }}">↑</button>
</nav>
<div class="nx-skill-detail" id="nxSkillDetail" role="dialog" aria-modal="true" aria-labelledby="nxSkillTitle">
  <div class="nx-skill-detail-box"><button class="nx-skill-close" type="button" aria-label="بستن">✕</button><div class="nx-eyebrow">SKILL PROFILE</div><h3 id="nxSkillTitle">مهارت</h3><p id="nxSkillText">درصد مهارت</p></div>
</div>

<script>
window.__LANG__ = {{ lang|tojson }};
window.__T__ = {{ t|tojson }};
window.__PROJECTS__ = {{ projects_by_id|tojson }};
window.__RESUME__ = {{ r|tojson }};
window.__TYPING_ROLES__ = {{ r.title_typing|tojson }};
</script>
<script src="/static/main.js"></script>
</body>
</html>
"""

NOTFOUND_TEMPLATE = """<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ t.dir }}" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>404 — {{ t.notfound_title }}</title>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/static/style.css">
</head>
<body>
<div class="nf-body">
  <div class="nf-wrap">
    <div class="nf-code">404</div>
    <h1>{{ t.notfound_title }}</h1>
    <p>{{ t.notfound_desc }}</p>
    <a href="/{{ lang }}" class="btn btn-primary">{{ t.notfound_back }}</a>
  </div>
</div>
</body>
</html>"""

STUDIO_TEMPLATE = """<!DOCTYPE html>
<html lang="{{ lang }}" dir="{{ t.dir }}" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NEXORA Studio</title>
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/static/style.css">
</head>
<body>
<div class="nf-body">
  <div class="nf-wrap">
    <div style="font-size:3rem;margin-bottom:16px">✨</div>
    <h1>NEXORA Studio</h1>
    <p style="color:var(--muted);margin:12px 0 32px">سایت‌ساز حرفه‌ای به‌زودی در دسترس خواهد بود.</p>
    <a href="/{{ lang }}" class="btn btn-primary">{{ t.notfound_back }}</a>
  </div>
</div>
</body>
</html>"""

# ============================================================
#  Routes
# ============================================================
@app.route("/")
def root():
    return redirect("/fa")

@app.route("/<lang>")
def index_lang(lang):
    if lang not in ALLOWED_LANGS:
        return render_404(lang), 404
    t = TRANSLATIONS[lang]
    r = RESUME[lang]
    other_lang = "en" if lang == "fa" else "fa"
    projects_by_id = {p["id"]: p for p in r["projects"]}
    meta = {
        "title": t["meta_title"],
        "description": t["meta_desc"],
        "keywords": t["meta_keywords"],
        "canonical": f"{BASE_URL}/{lang}",
        "og_image": f"{BASE_URL}/favicon.svg",
        "og_locale": t["og_locale"],
        "og_locale_alt": t["og_locale_alt"],
    }
    schema = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": r["name"],
        "url": f"{BASE_URL}/{lang}",
        "jobTitle": r["title_typing"][0] if r["title_typing"] else "",
        "email": r["contact"]["email"],
        "sameAs": [r["contact"]["telegram"]],
    }
    return render_template_string(
        INDEX_TEMPLATE, lang=lang, t=t, r=r, meta=meta, schema=schema,
        other_lang=other_lang, other_lang_label=t["lang_switch"],
        base_url=BASE_URL, projects_by_id=projects_by_id,
    )

def render_404(lang="fa"):
    t = TRANSLATIONS.get(lang, TRANSLATIONS["fa"])
    return render_template_string(NOTFOUND_TEMPLATE, lang=lang, t=t)

@app.route("/studio")
def studio():
    t = TRANSLATIONS["fa"]
    return render_template_string(STUDIO_TEMPLATE, lang="fa", t=t)

@app.route("/favicon.svg")
def favicon():
    return Response(FAVICON_SVG, mimetype="image/svg+xml")

@app.route("/manifest.json")
def manifest():
    return jsonify({
        "name": "NEXORA Studio Nexus Pro",
        "short_name": "NEXORA",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#07070d",
        "theme_color": "#a855f7",
        "icons": [{"src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any maskable"}],
    })

@app.route("/static/style.css")
def style_css():
    return Response(MAIN_CSS, mimetype="text/css")

@app.route("/static/main.js")
def main_js():
    return Response(MAIN_JS, mimetype="application/javascript")

@app.route("/api/contact", methods=["POST"])
def api_contact():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(ok=False, error="داده نامعتبر"), 400
    name = str(data.get("name") or "").strip()[:100]
    email = str(data.get("email") or "").strip()[:200]
    message = str(data.get("message") or "").strip()[:5000]
    lang = data.get("lang", "fa")
    if lang not in ALLOWED_LANGS:
        lang = "fa"
    if not name or not email or not message:
        return jsonify(ok=False, error="همه فیلدها الزامی هستند"), 400
    if not EMAIL_RE.match(email):
        return jsonify(ok=False, error="ایمیل نامعتبر است"), 400
    try:
        exists = MESSAGES_FILE.exists()
        with MESSAGES_FILE.open("a", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            if not exists:
                writer.writerow(["timestamp", "name", "email", "message", "lang"])
            writer.writerow([datetime.now().isoformat(), name, email, message, lang])
    except OSError:
        return jsonify(ok=False, error="خطا در ذخیره پیام"), 500
    return jsonify(ok=True, message=TRANSLATIONS[lang]["form_success"])

if __name__ == "__main__":
    host = os.environ.get("NEXORA_HOST", "127.0.0.1")
    port = int(os.environ.get("NEXORA_PORT", "5000"))
    debug = os.environ.get("NEXORA_DEBUG", "0") == "1"
    print(f"\n  NEXORA Studio Nexus Pro")
    print(f"  → http://{host}:{port}/fa")
    print(f"  → http://{host}:{port}/en\n")
    app.run(host=host, port=port, debug=debug)
