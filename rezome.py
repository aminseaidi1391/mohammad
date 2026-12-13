from flask import Flask
import os

app = Flask(__name__)

HTML = r"""
<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>محمد امین سعیدی | رزومه</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@300;400;500;700;900&display=swap" rel="stylesheet">
<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body {
    font-family: 'Vazirmatn', sans-serif;
    background: #07070d;
    color: #e5e7eb;
    overflow-x: hidden;
    line-height: 1.9;
  }

  /* پس‌زمینه متحرک */
  .bg-blobs { position: fixed; inset: 0; z-index: -1; overflow: hidden; }
  .blob { position: absolute; border-radius: 50%; filter: blur(90px); opacity: .45; }
  .blob1 { width: 500px; height: 500px; background: #6366f1; top: -120px; right: -120px; animation: float1 18s ease-in-out infinite; }
  .blob2 { width: 450px; height: 450px; background: #ec4899; bottom: -100px; left: -100px; animation: float2 22s ease-in-out infinite; }
  .blob3 { width: 400px; height: 400px; background: #22d3ee; top: 40%; left: 30%; animation: float3 20s ease-in-out infinite; }

  @keyframes float1 { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(-60px,80px) scale(1.15)} }
  @keyframes float2 { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(80px,-60px) scale(1.1)} }
  @keyframes float3 { 0%,100%{transform:translate(0,0) scale(1)} 50%{transform:translate(-40px,-50px) scale(1.2)} }

  /* ناوبری */
  nav {
    position: fixed; top: 18px; left: 50%; transform: translateX(-50%);
    background: rgba(15,15,25,.65);
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 999px; padding: 10px 22px; z-index: 100;
    display: flex; gap: 22px; white-space: nowrap;
  }
  nav a { color: #94a3b8; text-decoration: none; font-size: 14px; font-weight: 500; transition: .3s; }
  nav a:hover, nav a.active { color: #fff; text-shadow: 0 0 12px rgba(168,85,247,.8); }

  /* بخش قهرمان */
  .hero {
    min-height: 100vh;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    text-align: center; padding: 130px 20px 60px;
  }
  .avatar {
    width: 140px; height: 140px; border-radius: 50%;
    background: linear-gradient(135deg, #6366f1, #ec4899);
    display: flex; align-items: center; justify-content: center;
    font-size: 52px; font-weight: 900; color: #fff;
    margin-bottom: 28px;
    box-shadow: 0 0 60px rgba(99,102,241,.55);
    animation: pulse 3.5s ease-in-out infinite;
  }
  @keyframes pulse {
    0%,100% { box-shadow: 0 0 60px rgba(99,102,241,.55); }
    50%     { box-shadow: 0 0 110px rgba(236,72,153,.7); }
  }
  .hero h1 {
    font-size: clamp(2.4rem, 6vw, 4.5rem);
    font-weight: 900; line-height: 1.2;
    background: linear-gradient(135deg, #fff 0%, #a855f7 50%, #22d3ee 100%);
    -webkit-background-clip: text; background-clip: text;
    color: transparent; margin-bottom: 16px;
  }
  .typing {
    font-size: clamp(1.05rem, 2.5vw, 1.55rem);
    color: #22d3ee; min-height: 2em; font-weight: 500;
  }
  .cursor {
    display: inline-block; width: 2px; height: 1.1em;
    background: #22d3ee; margin-right: 4px; vertical-align: middle;
    animation: blink 1s infinite;
  }
  @keyframes blink { 0%,50%{opacity:1} 51%,100%{opacity:0} }

  .hero-desc { color: #94a3b8; max-width: 640px; margin: 20px auto 36px; }
  .hero-btns { display: flex; gap: 14px; flex-wrap: wrap; justify-content: center; }

  .btn {
    display: inline-block; padding: 14px 32px; border-radius: 12px;
    text-decoration: none; font-weight: 600; font-size: 15px;
    transition: .3s; border: none; cursor: pointer;
  }
  .btn-primary {
    background: linear-gradient(135deg, #6366f1, #ec4899); color: #fff;
    box-shadow: 0 10px 30px rgba(99,102,241,.4);
  }
  .btn-primary:hover { transform: translateY(-3px); box-shadow: 0 16px 42px rgba(236,72,153,.55); }
  .btn-ghost { border: 1px solid rgba(255,255,255,.2); color: #e5e7eb; }
  .btn-ghost:hover { background: rgba(255,255,255,.06); transform: translateY(-3px); }

  .scroll-hint {
    position: absolute; bottom: 30px; left: 50%; transform: translateX(-50%);
    color: #64748b; font-size: 22px;
    animation: bounce 2s infinite;
  }
  @keyframes bounce { 0%,100%{transform:translate(-50%,0)} 50%{transform:translate(-50%,10px)} }

  /* بخش‌ها */
  section { max-width: 1100px; margin: 0 auto; padding: 100px 20px; }
  .section-title {
    font-size: clamp(1.7rem, 4vw, 2.3rem);
    font-weight: 800; margin-bottom: 8px;
  }
  .section-title span {
    background: linear-gradient(135deg, #a855f7, #22d3ee);
    -webkit-background-clip: text; background-clip: text; color: transparent;
  }
  .section-sub { color: #94a3b8; margin-bottom: 48px; }

  /* انیمیشن ظاهر شدن */
  .reveal { opacity: 0; transform: translateY(40px); transition: opacity .8s ease, transform .8s ease; }
  .reveal.show { opacity: 1; transform: translateY(0); }

  /* درباره من */
  .about-card {
    background: rgba(255,255,255,.03);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 20px; padding: 36px; font-size: 1.05rem;
    color: #cbd5e1; line-height: 2.1;
  }
  .about-card b { color: #a855f7; }

  /* مهارت‌ها */
  .skills {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
    gap: 20px;
  }
  .skill-card {
    background: rgba(255,255,255,.03);
    border: 1px solid rgba(255,255,255,.07);
    border-radius: 16px; padding: 22px 24px;
    transition: .35s;
  }
  .skill-card:hover {
    border-color: rgba(168,85,247,.55);
    transform: translateY(-5px);
    box-shadow: 0 20px 40px rgba(99,102,241,.15);
  }
  .skill-header { display: flex; justify-content: space-between; margin-bottom: 14px; font-weight: 600; }
  .skill-header small { color: #94a3b8; font-weight: 500; }
  .bar { height: 8px; background: rgba(255,255,255,.08); border-radius: 999px; overflow: hidden; }
  .bar-fill {
    height: 100%; width: 0;
    background: linear-gradient(90deg, #6366f1, #a855f7, #ec4899);
    border-radius: 999px;
    transition: width 1.5s cubic-bezier(.4,0,.2,1);
  }

  /* تایم‌لاین تجربه */
  .timeline { position: relative; padding-right: 34px; }
  .timeline::before {
    content: ''; position: absolute; right: 8px; top: 0; bottom: 0; width: 2px;
    background: linear-gradient(180deg, #6366f1, #ec4899);
  }
  .timeline-item {
    position: relative; margin-bottom: 26px;
    background: rgba(255,255,255,.03);
    border: 1px solid rgba(255,255,255,.07);
    padding: 24px; border-radius: 16px;
    transition: .35s;
  }
  .timeline-item:hover { border-color: rgba(168,85,247,.5); transform: translateX(-5px); }
  .timeline-item::before {
    content: ''; position: absolute; right: -34px; top: 28px;
    width: 16px; height: 16px; border-radius: 50%;
    background: #a855f7; box-shadow: 0 0 20px #a855f7;
  }
  .timeline-item h3 { font-size: 1.1rem; margin-bottom: 4px; }
  .timeline-item .meta { color: #22d3ee; font-size: .9rem; margin-bottom: 10px; }
  .timeline-item p { color: #94a3b8; font-size: .95rem; }

  /* پروژه‌ها */
  .projects {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 24px;
  }
  .project-card {
    background: rgba(255,255,255,.03);
    border: 1px solid rgba(255,255,255,.07);
    border-radius: 20px; padding: 28px;
    position: relative; overflow: hidden;
    transition: .4s; text-decoration: none; color: inherit;
    display: block;
  }
  .project-card::before {
    content: ''; position: absolute; inset: 0;
    background: linear-gradient(135deg, rgba(99,102,241,.18), rgba(236,72,153,.18));
    opacity: 0; transition: .4s; pointer-events: none;
  }
  .project-card:hover { transform: translateY(-8px); border-color: rgba(168,85,247,.5); }
  .project-card:hover::before { opacity: 1; }
  .project-card h3 { font-size: 1.15rem; margin-bottom: 10px; position: relative; }
  .project-card p { color: #94a3b8; font-size: .95rem; margin-bottom: 16px; position: relative; }
  .tags { display: flex; gap: 8px; flex-wrap: wrap; position: relative; }
  .tag {
    font-size: .75rem; padding: 4px 12px;
    background: rgba(168,85,247,.15);
    border: 1px solid rgba(168,85,247,.35);
    border-radius: 999px; color: #d8b4fe;
  }

  /* تماس */
  #contact .contact-wrap { text-align: center; }
  .contact-links { display: flex; gap: 16px; justify-content: center; flex-wrap: wrap; margin-top: 8px; }
  .contact-link {
    display: flex; align-items: center; gap: 10px;
    padding: 15px 28px;
    background: rgba(255,255,255,.03);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 14px; color: #e5e7eb; text-decoration: none;
    font-weight: 500; transition: .3s;
  }
  .contact-link:hover {
    border-color: #a855f7; background: rgba(168,85,247,.12);
    transform: translateY(-4px); box-shadow: 0 12px 30px rgba(168,85,247,.2);
  }

  footer {
    text-align: center; padding: 40px 20px;
    color: #64748b; font-size: .9rem;
    border-top: 1px solid rgba(255,255,255,.05);
  }

  @media (max-width: 640px) {
    nav { gap: 10px; padding: 8px 14px; top: 10px; }
    nav a { font-size: 11.5px; }
    section { padding: 70px 16px; }
    .about-card { padding: 24px; }
  }
</style>
</head>
<body>

<div class="bg-blobs">
  <div class="blob blob1"></div>
  <div class="blob blob2"></div>
  <div class="blob blob3"></div>
</div>

<nav>
  <a href="#hero">خانه</a>
  <a href="#about">درباره من</a>
  <a href="#skills">مهارت‌ها</a>
  <a href="#experience">تجربه</a>
  <a href="#projects">پروژه‌ها</a>
  <a href="#contact">تماس</a>
</nav>

<!-- قهرمان -->
<section id="hero" class="hero" style="position:relative; padding:130px 20px 60px;">
  <div class="avatar">م</div>
  <h1>محمد امین سعیدی</h1>
  <div class="typing"><span id="typing"></span><span class="cursor"></span></div>
  <p class="hero-desc">
    توسعه‌دهنده وب و علاقه‌مند به ساخت تجربه‌های دیجیتال مدرن. عاشق پایتون، فلاسک و طراحی رابط‌های کاربری زیبا.
  </p>
  <div class="hero-btns">
    <a href="#contact" class="btn btn-primary">تماس با من</a>
    <a href="#projects" class="btn btn-ghost">مشاهده پروژه‌ها</a>
  </div>
  <div class="scroll-hint">⌄</div>
</section>

<!-- درباره من -->
<section id="about">
  <h2 class="section-title reveal">درباره <span>من</span></h2>
  <p class="section-sub reveal">یک نگاه کوتاه به مسیر و علایقم</p>
  <div class="about-card reveal">
    سلام! من <b>محمد امین سعیدی</b> هستم، یک توسعه‌دهنده وب که عاشق حل مسئله با کد است. تجربه کار با
    <b>Python</b>، <b>Flask</b>، <b>HTML/CSS/JS</b> و پایگاه‌داده‌ها رو دارم و همیشه در حال یادگیری
    تکنولوژی‌های جدیده‌ام. هدفم ساخت محصولاتیه که هم سریع باشن و هم تجربه‌ی کاربری لذت‌بخشی داشته باشن.
  </div>
</section>

<!-- مهارت‌ها -->
<section id="skills">
  <h2 class="section-title reveal">مهارت <span>ها</span></h2>
  <p class="section-sub reveal">ابزارها و تکنولوژی‌هایی که با آن‌ها کار می‌کنم</p>
  <div class="skills">
    <div class="skill-card reveal">
      <div class="skill-header"><span>Python</span><small>90%</small></div>
      <div class="bar"><div class="bar-fill" data-width="90%"></div></div>
    </div>
    <div class="skill-card reveal">
      <div class="skill-header"><span>Flask</span><small>88%</small></div>
      <div class="bar"><div class="bar-fill" data-width="88%"></div></div>
    </div>
    <div class="skill-card reveal">
      <div class="skill-header"><span>HTML / CSS</span><small>92%</small></div>
      <div class="bar"><div class="bar-fill" data-width="92%"></div></div>
    </div>
    <div class="skill-card reveal">
      <div class="skill-header"><span>JavaScript</span><small>82%</small></div>
      <div class="bar"><div class="bar-fill" data-width="82%"></div></div>
    </div>
    <div class="skill-card reveal">
      <div class="skill-header"><span>SQL / پایگاه‌داده</span><small>78%</small></div>
      <div class="bar"><div class="bar-fill" data-width="78%"></div></div>
    </div>
    <div class="skill-card reveal">
      <div class="skill-header"><span>Git / Docker</span><small>75%</small></div>
      <div class="bar"><div class="bar-fill" data-width="75%"></div></div>
    </div>
  </div>
</section>

<!-- تجربه -->
<section id="experience">
  <h2 class="section-title reveal">تجربه <span>کاری</span></h2>
  <p class="section-sub reveal">مسیری که تا اینجا طی کردم</p>
  <div class="timeline">
    <div class="timeline-item reveal">
      <h3>توسعه‌دهنده بک‌اند</h3>
      <div class="meta">شرکت الف — ۱۴۰۲ تا امروز</div>
      <p>توسعه API با Flask، طراحی پایگاه‌داده و بهینه‌سازی عملکرد سرویس‌ها.</p>
    </div>
    <div class="timeline-item reveal">
      <h3>توسعه‌دهنده وب فول‌استک</h3>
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

<!-- پروژه‌ها -->
<section id="projects">
  <h2 class="section-title reveal">پروژه <span>ها</span></h2>
  <p class="section-sub reveal">چند نمونه از کارهای من</p>
  <div class="projects">
    <a href="#" class="project-card reveal">
      <h3>🌐 وب‌سایت فروشگاهی</h3>
      <p>فروشگاه آنلاین با Flask و درگاه پرداخت، شامل پنل مدیریت و سیستم سبد خرید.</p>
      <div class="tags"><span class="tag">Flask</span><span class="tag">SQLite</span><span class="tag">Bootstrap</span></div>
    </a>
    <a href="#" class="project-card reveal">
      <h3>📊 داشبورد تحلیلی</h3>
      <p>داشبورد تعاملی برای نمایش داده‌ها با نمودارهای زنده و فیلترهای پویا.</p>
      <div class="tags"><span class="tag">JavaScript</span><span class="tag">Chart.js</span><span class="tag">REST API</span></div>
    </a>
    <a href="#" class="project-card reveal">
      <h3>🤖 ربات تلگرام</h3>
      <p>ربات هوشمند با پایتون برای پاسخ‌دهی خودکار و اتصال به سرویس‌های خارجی.</p>
      <div class="tags"><span class="tag">Python</span><span class="tag">Telegram API</span></div>
    </a>
    <a href="#" class="project-card reveal">
      <h3>✍️ وبلاگ شخصی</h3>
      <p>سیستم مدیریت محتوای سبک با Flask و Markdown برای نوشتن و انتشار مقالات.</p>
      <div class="tags"><span class="tag">Flask</span><span class="tag">Markdown</span><span class="tag">CSS</span></div>
    </a>
  </div>
</section>

<!-- تماس -->
<section id="contact">
  <div class="contact-wrap">
    <h2 class="section-title reveal">با من در <span>تماس</span> باش</h2>
    <p class="section-sub reveal">خوشحال می‌شم با هم همکاری کنیم</p>
    <div class="contact-links">
      <a href="mailto:you@example.com" class="contact-link reveal">✉️ ایمیل</a>
      <a href="https://github.com/" target="_blank" class="contact-link reveal">🐙 گیت‌هاب</a>
      <a href="https://linkedin.com/" target="_blank" class="contact-link reveal">💼 لینکدین</a>
      <a href="https://t.me/" target="_blank" class="contact-link reveal">✈️ تلگرام</a>
    </div>
  </div>
</section>

<footer>
  ساخته‌شده با ❤️ و Flask — محمد امین سعیدی © ۱۴۰۴
</footer>

<script>
  // افکت تایپ
  const roles = [
    "توسعه‌دهنده بک‌اند 🐍",
    "متخصص Flask 🌶️",
    "عاشق طراحی وب 🎨",
    "حل‌کننده مسئله 🧩"
  ];
  let roleIndex = 0, charIndex = 0, deleting = false;
  const typingEl = document.getElementById('typing');

  function type() {
    const current = roles[roleIndex];
    if (!deleting) {
      typingEl.textContent = current.slice(0, ++charIndex);
      if (charIndex === current.length) {
        deleting = true;
        setTimeout(type, 1800);
        return;
      }
    } else {
      typingEl.textContent = current.slice(0, --charIndex);
      if (charIndex === 0) {
        deleting = false;
        roleIndex = (roleIndex + 1) % roles.length;
      }
    }
    setTimeout(type, deleting ? 45 : 95);
  }
  type();

  // انیمیشن ظاهر شدن + پرکردن نوار مهارت
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('show');
        const fill = e.target.querySelector?.('.bar-fill');
        if (fill) fill.style.width = fill.dataset.width;
      }
    });
  }, { threshold: 0.15 });
  document.querySelectorAll('.reveal').forEach(el => observer.observe(el));

  // هایلایت لینک فعال ناوبری
  const sections = document.querySelectorAll('section[id]');
  const navLinks = document.querySelectorAll('nav a');
  window.addEventListener('scroll', () => {
    let current = '';
    sections.forEach(s => {
      if (window.scrollY >= s.offsetTop - 200) current = s.id;
    });
    navLinks.forEach(a => {
      a.classList.toggle('active', a.getAttribute('href') === '#' + current);
    });
  });
</script>
</body>
</html>
"""

@app.route('/')
def home():
    return HTML

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
