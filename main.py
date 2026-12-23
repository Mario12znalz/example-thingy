"""
Dermavita Clinic — Demo Site
─────────────────────────────
Demo site for commercial prospecting.
Landing page + Vapi webhook + REAL booking system (JSON file).
Multi-step calendar booking. Persistent storage. Admin dashboard.

Deploy no Render:
  1. git push para GitHub
  2. Render -> New Web Service -> liga ao repo
  3. Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
"""

import os, json, logging
from datetime import datetime, timedelta, date
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("dermavita")

app = FastAPI(title="Dermavita Clinic", version="1.0.0")

# Serve static images from /images/ folder
IMG_DIR = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(IMG_DIR, exist_ok=True)
# Create placeholder SVG images if real images don't exist yet
def create_placeholder(name, text, bg="#1a6e5c"):
    path = os.path.join(IMG_DIR, name)
    if not os.path.exists(path):
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
<rect width="800" height="600" fill="{bg}"/>
<text x="400" y="280" text-anchor="middle" fill="white" font-size="32" font-family="Inter,sans-serif">{text}</text>
<text x="400" y="330" text-anchor="middle" fill="rgba(255,255,255,0.6)" font-size="16" font-family="Inter,sans-serif">Add your image here</text>
</svg>'''
        with open(path, "w") as f:
            f.write(svg)
        log.info(f"Created placeholder: {name}")

create_placeholder("hero-doctor.svg", "Doctor Team")
create_placeholder("clinic-interior.svg", "Clinic Interior")
create_placeholder("doctor-1.svg", "Dr. Sarah Chen", "#1a6e5c")
create_placeholder("doctor-2.svg", "Dr. Michael Roberts", "#14594a")
create_placeholder("doctor-3.svg", "Dr. Emily Torres", "#c9785c")
create_placeholder("treatment-1.svg", "Laser Treatment", "#2d8a74")
create_placeholder("treatment-2.svg", "Botox Fillers", "#c9785c")
create_placeholder("treatment-3.svg", "Skin Care", "#1a6e5c")
create_placeholder("before-after.svg", "Before & After", "#14594a")
create_placeholder("logo.svg", "Dermavita", "#1a6e5c")

# Persistent database (JSON file)
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "slots.json")

TIME_SLOTS = ["09:00","09:30","10:00","10:30","11:00","11:30",
              "14:00","14:30","15:00","15:30","16:00","16:30"]

def load_db():
    if os.path.exists(DB_PATH):
        with open(DB_PATH, "r") as f:
            return json.load(f)
    return []

def save_db(slots):
    with open(DB_PATH, "w") as f:
        json.dump(slots, f, indent=2)

def ensure_slots(dias=30):
    slots = load_db()
    today = date.today()
    slots = [s for s in slots if not (s["status"] == "available" and s["date"] < today.isoformat())]
    existing_dates = set(s["date"] for s in slots if s["status"] == "available")
    new_slots = []
    for d in range(dias):
        d_str = (today + timedelta(days=d)).isoformat()
        if d_str not in existing_dates:
            for t in TIME_SLOTS:
                new_slots.append({
                    "date": d_str, "time": t, "status": "available",
                    "client_name": None, "client_email": None, "client_phone": None,
                    "service": None, "booked_at": None
                })
    if new_slots:
        slots.extend(new_slots)
        save_db(slots)
        log.info(f"Generated {len(new_slots)} new slots")
    return slots

ensure_slots(30)

SERVICES = [
    {"name": "Dermatology Consultation", "duration": "30 min", "price": "$185"},
    {"name": "Aesthetic Medicine", "duration": "45 min", "price": "$250"},
    {"name": "Laser Treatment", "duration": "60 min", "price": "$350"},
    {"name": "Follow-up Visit", "duration": "20 min", "price": "$125"},
]

def get_available_slots(slots, dias=30):
    from collections import defaultdict
    today = date.today().isoformat()
    limit = (date.today() + timedelta(days=dias)).isoformat()
    by_date = defaultdict(list)
    for s in slots:
        if s["status"] == "available" and today <= s["date"] <= limit:
            by_date[s["date"]].append(s["time"])
    return {d: sorted(t) for d, t in sorted(by_date.items())}


# Landing page HTML
LANDING_PAGE = r"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dermavita - Dermatology & Aesthetic Medicine</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:'Inter',sans-serif;color:#1a1a2e;background:#faf9f8;line-height:1.7}
header{position:fixed;top:0;width:100%;z-index:100;background:rgba(255,255,255,0.95);backdrop-filter:blur(12px);border-bottom:1px solid rgba(0,0,0,0.05)}
nav{max-width:1200px;margin:0 auto;padding:16px 24px;display:flex;justify-content:space-between;align-items:center}
.logo{font-family:'Playfair Display',serif;font-size:24px;font-weight:700;color:#1a6e5c;text-decoration:none}
.logo span{color:#c9785c}
.nav-links{display:flex;gap:32px;list-style:none;align-items:center}
.nav-links a{text-decoration:none;color:#1a1a2e;font-size:14px;font-weight:500}
.nav-links a:hover{color:#1a6e5c}
.btn-nav{background:#1a6e5c;color:#fff!important;padding:10px 24px;border-radius:8px;font-weight:600!important;font-size:13px!important}
.btn-nav:hover{background:#14594a!important}
.hero{min-height:100vh;display:flex;align-items:center;background:#0f0f1a;padding:120px 24px 80px;position:relative;overflow:hidden}
.hero-video{position:absolute;top:0;left:0;width:100%;height:100%;object-fit:cover;z-index:0;opacity:0.55}
.hero-overlay{position:absolute;top:0;left:0;width:100%;height:100%;background:linear-gradient(to bottom,rgba(0,0,0,0.55) 0%,rgba(0,0,0,0.3) 50%,rgba(0,0,0,0.75) 100%);z-index:1}
.hero-content{max-width:1200px;margin:0 auto;display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center;position:relative;z-index:2}
.hero-text h1{font-family:'Playfair Display',serif;font-size:56px;line-height:1.15;margin-bottom:20px;color:#fff}
.hero-text h1 span{color:#4ade80}
.hero-text p{font-size:18px;color:rgba(255,255,255,0.85);margin-bottom:32px;max-width:480px}
.btn{display:inline-flex;align-items:center;gap:8px;padding:14px 32px;border-radius:10px;font-size:15px;font-weight:600;text-decoration:none;border:none;cursor:pointer}
.btn-primary{background:#1a6e5c;color:#fff}
.btn-primary:hover{transform:translateY(-2px);box-shadow:0 8px 30px rgba(26,110,92,0.3)}
.btn-secondary{background:#fff;color:#1a1a2e;border:1.5px solid #ddd}
.btn-secondary:hover{transform:translateY(-2px);border-color:#1a6e5c}
.mockup-container{max-width:340px;margin:0 auto}
.phone-frame{background:#1a1a2e;border-radius:40px;padding:12px;box-shadow:0 25px 80px rgba(0,0,0,0.15)}
.phone-screen{border-radius:30px;overflow:hidden;min-height:540px;background:#fff}
.phone-header{background:#1a6e5c;padding:20px;color:#fff;display:flex;align-items:center;gap:12px}
.phone-avatar{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,0.2);display:flex;align-items:center;justify-content:center}
.phone-header-text{flex:1}
.phone-header-text h4{font-size:14px;font-weight:600}
.phone-header-text p{font-size:11px;opacity:0.8}
.phone-header .status{width:8px;height:8px;background:#4ade80;border-radius:50%;animation:pulse 2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:0.4}}
.chat-area{padding:16px;display:flex;flex-direction:column;gap:12px;min-height:430px}
.message{max-width:80%;padding:12px 16px;border-radius:16px;font-size:13px;animation:fadeIn 0.4s}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.message.ia{background:#e8f4f0;border-bottom-left-radius:4px;align-self:flex-start;color:#1a1a2e}
.message.ia .label{font-size:10px;color:#1a6e5c;font-weight:600;display:block;margin-bottom:4px}
.message.cliente{background:#1a6e5c;color:#fff;border-bottom-right-radius:4px;align-self:flex-end}
.typing-dots{display:flex;gap:4px;padding:12px 16px;background:#e8f4f0;border-radius:16px;align-self:flex-start}
.typing-dots span{width:8px;height:8px;background:#1a6e5c;border-radius:50%;animation:bounce 1.4s infinite}
.typing-dots span:nth-child(2){animation-delay:0.2s}
.typing-dots span:nth-child(3){animation-delay:0.4s}
@keyframes bounce{0%,80%,100%{transform:translateY(0)}40%{transform:translateY(-6px)}}
.section{padding:100px 24px}
.section-title{text-align:center;margin-bottom:60px}
.section-title h2{font-family:'Playfair Display',serif;font-size:40px;color:#1a1a2e;margin-bottom:16px}
.section-title p{color:#777;font-size:16px;max-width:600px;margin:0 auto}
.section-inner{max-width:1200px;margin:0 auto}
#servicos{background:#fff}
.services-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}
.service-card{background:#faf9f8;border-radius:16px;padding:32px;border:1px solid #eee}
.service-card:hover{transform:translateY(-4px);border-color:#1a6e5c}
.service-icon{width:48px;height:48px;border-radius:12px;background:rgba(26,110,92,0.1);display:flex;align-items:center;justify-content:center;font-size:24px;margin-bottom:16px}
.service-card h3{font-size:18px;margin-bottom:8px}
.service-card p{font-size:14px;color:#777;margin-bottom:12px}
.service-card .price{font-weight:700;color:#1a6e5c;font-size:18px}
#sobre{background:linear-gradient(135deg,#f0eeeb 0%,#faf9f8 100%)}
.about-grid{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center}
.about-text h3{font-family:'Playfair Display',serif;font-size:36px;margin-bottom:20px}
.about-text p{color:#555;font-size:16px;margin-bottom:16px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:32px}
.stat{text-align:center}
.stat-value{font-size:36px;font-weight:700;color:#1a6e5c}
.stat-label{font-size:13px;color:#888;margin-top:4px}
.about-image{border-radius:20px;height:400px;background:linear-gradient(135deg,#c9785c,#1a6e5c);display:flex;align-items:center;justify-content:center;color:#fff;font-size:60px}
#como-funciona{background:#fff}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:32px;text-align:center}
.step-number{width:56px;height:56px;border-radius:50%;background:#1a6e5c;color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:700;margin:0 auto 16px}
.step h3{font-size:18px;margin-bottom:8px}
.step p{font-size:14px;color:#777}
#voice{background:linear-gradient(135deg,#1a6e5c 0%,#14594a 100%);color:#fff;text-align:center}
#voice .section-title h2{color:#fff}
#voice .section-title p{color:rgba(255,255,255,0.7)}
.voice-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:24px;margin-top:40px}
.voice-card{background:rgba(255,255,255,0.1);backdrop-filter:blur(12px);border-radius:16px;padding:32px;border:1px solid rgba(255,255,255,0.15)}
.voice-card h3{font-size:18px;margin-bottom:8px}
.voice-card p{font-size:14px;opacity:0.8}
#contactos{background:#fff}
.contact-grid{display:grid;grid-template-columns:1fr 1fr;gap:60px}
.contact-form{background:#faf9f8;border-radius:16px;padding:40px;border:1px solid #eee}
.form-group{margin-bottom:20px}
.form-group label{display:block;font-size:13px;font-weight:600;color:#555;margin-bottom:6px}
.form-group input,.form-group select{width:100%;padding:12px 16px;border:1px solid #ddd;border-radius:8px;font-size:14px;outline:none;font-family:'Inter',sans-serif}
.form-group input:focus,.form-group select:focus{border-color:#1a6e5c}
.contact-info{padding:20px}
.contact-info h3{font-size:22px;margin-bottom:24px}
.info-item{display:flex;gap:16px;margin-bottom:20px;align-items:flex-start}
.info-icon{width:40px;height:40px;border-radius:10px;background:rgba(26,110,92,0.1);display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0}
.info-item h4{font-size:14px;color:#1a1a2e;margin-bottom:2px}
.info-item p{font-size:14px;color:#777}
footer{background:#1a1a2e;color:rgba(255,255,255,0.6);padding:40px 24px;text-align:center;font-size:14px}
@media(max-width:768px){
  .hero-content{grid-template-columns:1fr;gap:30px}
  .hero-text h1{font-size:32px}
  .hero-text p{font-size:16px}
  .about-grid,.contact-grid{grid-template-columns:1fr}
  .nav-links{display:none}
  .stats{grid-template-columns:repeat(3,1fr);gap:12px}
  .stats .stat-value{font-size:28px}
  .section{padding:60px 16px}
  .section-title h2{font-size:28px}
  .services-grid{grid-template-columns:1fr}
  .service-card{padding:24px}
  .voice-cards{grid-template-columns:1fr}
  .voice-card{padding:20px}
  .steps{grid-template-columns:1fr;gap:24px}
  .hero-buttons .btn{padding:12px 20px;font-size:14px;width:100%;justify-content:center}
  .hero-buttons{flex-direction:column}
  .about-image{height:250px}
  .contact-form{padding:24px}
  #calendar{font-size:12px}
  #calendar > div{padding:8px 4px!important}
  #timeSlots{grid-template-columns:repeat(2,1fr)!important}
  #timeSlots > div{padding:10px 6px!important;font-size:13px!important}
}
@media(max-width:480px){
  .hero-text h1{font-size:26px}
  .voice-cards{grid-template-columns:1fr}
  #timeSlots{grid-template-columns:repeat(2,1fr)!important}
  .contact-form{padding:16px}
}
</style>
</head>
<body>
<header>
  <nav>
    <a href="#" class="logo"><img src="/images/logo.svg" alt="Dermavita" style="height:32px;vertical-align:middle;border-radius:6px"> Dermavita<span>.</span></a>
    <ul class="nav-links">
      <li><a href="#servicos">Services</a></li>
      <li><a href="#equipa">Team</a></li>
      <li><a href="#gallery">Results</a></li>
      <li><a href="#testimonials">Reviews</a></li>
      <li><a href="#voice">AI Voice</a></li>
      <li><a href="#contactos">Contact</a></li>
      <li><a href="#contactos" class="btn-nav">Book Appointment</a></li>
    </ul>
  </nav>
</header>

<section class="hero">
  <video class="hero-video" autoplay loop muted playsinline>
    <source src="/videos/dermavita-demo.mp4" type="video/mp4">
  </video>
  <div class="hero-overlay"></div>
  <div class="hero-content">
    <div class="hero-text">
      <h1>Your skin deserves <span>smart care</span></h1>
      <p>At Dermavita, we combine expert dermatology with AI voice technology to make bookings faster and more human.</p>
      <div class="hero-buttons">
        <a href="#contactos" class="btn btn-primary">Book Appointment</a>
        <a href="#voice" class="btn btn-secondary">Try AI Assistant</a>
      </div>
    </div>
    <div class="hero-mockup">
      <div class="mockup-container">
        <div class="phone-frame">
          <div class="phone-screen">
            <div class="phone-header">
              <div class="phone-avatar">.</div>
              <div class="phone-header-text">
                <h4>Dermavita</h4>
                <p>Virtual Assistant</p>
              </div>
              <div class="status"></div>
            </div>
            <div class="chat-area" id="chat-demo">
              <div class="message ia"><span class="label">DERMAVITA ASSISTANT</span>Hi! I am the Dermavita virtual assistant. How can I help? Would you like to book an appointment?</div>
              <div class="message cliente">I would like to book a dermatology appointment this week.</div>
              <div class="message ia"><span class="label">DERMAVITA ASSISTANT</span>Sure! We have availability tomorrow at 10am, 11:30am or 2pm. Or Wednesday at 9am, 3pm or 4:30pm. Which works best?</div>
              <div class="typing-dots" id="typing-demo" style="display:none"><span></span><span></span><span></span></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="section" id="servicos">
  <div class="section-inner">
    <div class="section-title"><h2>Our Services</h2><p>Specialized care for every skin type, with cutting-edge technology.</p></div>
    <div class="services-grid">
      <div class="service-card"><div class="service-icon">.</div><h3>Dermatology Consultation</h3><p>Diagnosis and treatment of skin conditions.</p><div class="price">$185</div></div>
      <div class="service-card"><div class="service-icon">.</div><h3>Aesthetic Medicine</h3><p>Botox, fillers and facial rejuvenation.</p><div class="price">$250</div></div>
      <div class="service-card"><div class="service-icon">.</div><h3>Laser Treatment</h3><p>Skin resurfacing and hair removal.</p><div class="price">$350</div></div>
      <div class="service-card"><div class="service-icon">.</div><h3>Follow-up Visit</h3><p>Personalized follow-up consultations.</p><div class="price">$125</div></div>
    </div>
  </div>
</section>

<section class="section" id="sobre">
  <div class="section-inner">
    <div class="about-grid">
      <div class="about-text">
        <h3>Excellence in skin care since 2018</h3>
        <p>Dermavita combines expert dermatology with AI technology to streamline scheduling and patient care.</p>
        <div class="stats">
          <div class="stat"><div class="stat-value">5000+</div><div class="stat-label">Patients</div></div>
          <div class="stat"><div class="stat-value">98%</div><div class="stat-label">Satisfaction</div></div>
          <div class="stat"><div class="stat-value">12</div><div class="stat-label">Specialists</div></div>
        </div>
      </div>
      <div class="about-image"><img src="/images/clinic-interior.jpg" alt="Our Clinic" style="width:100%;height:100%;object-fit:cover"></div>
    </div>
  </div>
</section>

<section class="section" id="equipa" style="background:#fff">
  <div class="section-inner">
    <div class="section-title"><h2>Meet Our Team</h2><p>Expert dermatologists dedicated to your skin health.</p></div>
    <div class="services-grid">
      <div class="service-card" style="text-align:center">
        <img src="/images/doctor-main.jpg" alt="Doctor" style="width:100%;height:200px;object-fit:cover;border-radius:12px;margin-bottom:16px">
                <h3>Dra.</h3>
                <p style="color:#1a6e5c;font-size:13px;font-weight:600">Board-Certified Dermatologist</p>
                <p style="font-size:13px;color:#888;margin-top:8px">Your trusted dermatology specialist</p>
              </div>
              <div class="service-card" style="text-align:center">
                <img src="/images/doctor-2.svg" alt="Dr. Michael Roberts" style="width:100%;height:200px;object-fit:cover;border-radius:12px;margin-bottom:16px">
        <h3>Dr. Michael Roberts</h3>
        <p style="color:#1a6e5c;font-size:13px;font-weight:600">Cosmetic Dermatologist</p>
        <p style="font-size:13px;color:#888;margin-top:8px">Specialist in aesthetic medicine and laser treatments</p>
      </div>
      <div class="service-card" style="text-align:center">
        <img src="/images/doctor-3.svg" alt="Dr. Emily Torres" style="width:100%;height:200px;object-fit:cover;border-radius:12px;margin-bottom:16px">
        <h3>Dr. Emily Torres</h3>
        <p style="color:#1a6e5c;font-size:13px;font-weight:600">Pediatric Dermatologist</p>
        <p style="font-size:13px;color:#888;margin-top:8px">Expert in children's skin conditions and allergies</p>
      </div>
    </div>
  </div>
</section>

<section class="section" id="como-funciona">
  <div class="section-inner">
    <div class="section-title"><h2>How Voice Booking Works</h2><p>From call to confirmation in seconds.</p></div>
    <div class="steps">
      <div class="step"><div class="step-number">1</div><h3>Call or Speak</h3><p>Click the voice button and our AI assistant answers.</p></div>
      <div class="step"><div class="step-number">2</div><h3>Say What You Need</h3><p>Tell us what you need naturally.</p></div>
      <div class="step"><div class="step-number">3</div><h3>Confirmation</h3><p>We check availability and confirm.</p></div>
    </div>
  </div>
</section>

<section class="section" id="voice">
  <div class="section-inner">
    <div class="section-title"><h2>AI Voice Assistant</h2><p>Available 24/7 to book appointments and answer questions.</p></div>
    <div class="voice-cards">
      <div class="voice-card"><h3>Instant Booking</h3><p>No waiting on hold.</p></div>
      <div class="voice-card"><h3>Available 24/7</h3><p>Anytime, including weekends.</p></div>
      <div class="voice-card"><h3>WhatsApp Integrated</h3><p>Confirmations sent automatically.</p></div>
      <div class="voice-card"><h3>Synced Calendar</h3><p>Integrates with Google Calendar.</p></div>
    </div>
    <div style="max-width:800px;margin:40px auto 0;border-radius:16px;overflow:hidden;box-shadow:0 12px 40px rgba(0,0,0,0.15);background:#0f0f1a">
      <video controls style="width:100%;display:block" poster="/images/treatment-1.svg">
        <source src="/videos/dermavita-demo.mp4" type="video/mp4">
        Your browser does not support video.
      </video>
    </div>
    <p style="text-align:center;color:rgba(255,255,255,0.7);margin-top:16px;font-size:14px">Hear the AI assistant in action — live demo</p>
  </div>
</section>

<section class="section" id="testimonials" style="background:linear-gradient(135deg,#f0eeeb 0%,#faf9f8 100%)">
  <div class="section-inner">
    <div class="section-title"><h2>What Our Patients Say</h2><p>Real reviews from real patients.</p></div>
    <div class="services-grid">
      <div class="service-card" style="text-align:center">
        <div style="font-size:40px;margin-bottom:8px">⭐⭐⭐⭐⭐</div>
        <p style="font-size:14px;color:#555;font-style:italic;line-height:1.7">"The AI voice assistant is incredible. I booked my appointment in 30 seconds without waiting on hold."</p>
        <p style="font-weight:600;margin-top:12px;font-size:14px;color:#1a1a2e">- Jessica M.</p>
      </div>
      <div class="service-card" style="text-align:center">
        <div style="font-size:40px;margin-bottom:8px">⭐⭐⭐⭐⭐</div>
        <p style="font-size:14px;color:#555;font-style:italic;line-height:1.7">"Dr. Chen is amazing. She really listened to my concerns and the results exceeded my expectations."</p>
        <p style="font-weight:600;margin-top:12px;font-size:14px;color:#1a1a2e">- David R.</p>
      </div>
      <div class="service-card" style="text-align:center">
        <div style="font-size:40px;margin-bottom:8px">⭐⭐⭐⭐⭐</div>
        <p style="font-size:14px;color:#555;font-style:italic;line-height:1.7">"The online booking calendar was so easy to use. I picked my date and time in under a minute."</p>
        <p style="font-weight:600;margin-top:12px;font-size:14px;color:#1a1a2e">- Amanda K.</p>
      </div>
    </div>
  </div>
</section>

<section class="section" id="gallery" style="background:#fff">
  <div class="section-inner">
    <div class="section-title"><h2>Real Results</h2><p>See the difference expert dermatology care makes.</p></div>
    <div class="services-grid">
      <div class="service-card" style="padding:0;overflow:hidden">
        <img src="/images/before-after-1.jpg" alt="Before & After" style="width:100%;height:200px;object-fit:cover">
                <div style="padding:16px 20px"><h3>Results</h3><p style="font-size:13px;color:#888">Real patient transformation</p></div>
      </div>
      <div class="service-card" style="padding:0;overflow:hidden">
        <img src="/images/treatment-2.svg" alt="Botox Fillers" style="width:100%;height:200px;object-fit:cover">
        <div style="padding:16px 20px"><h3>Botox & Fillers</h3><p style="font-size:13px;color:#888">Before & After • 1 session</p></div>
      </div>
      <div class="service-card" style="padding:0;overflow:hidden">
        <img src="/images/treatment-3.svg" alt="Skin Care" style="width:100%;height:200px;object-fit:cover">
        <div style="padding:16px 20px"><h3>Medical-Grade Skincare</h3><p style="font-size:13px;color:#888">Before & After • 6 weeks</p></div>
      </div>
    </div>
  </div>
</section>

<section class="section" id="contactos">
  <div class="section-inner">
    <div class="section-title"><h2>Book Your Appointment</h2><p>Pick a date, choose a time, and confirm.</p></div>
    <div class="contact-grid">
      <div class="contact-form">
        <div id="bookingStep1">
          <h3 style="margin-bottom:16px">1. Pick a Date</h3>
          <div id="calendar" style="display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin-bottom:24px"></div>
          <div style="display:flex;gap:8px;margin-bottom:20px">
            <button id="prevWeek" class="btn btn-secondary" style="padding:8px 16px;font-size:13px">Previous</button>
            <span id="weekLabel" style="flex:1;text-align:center;padding:8px;font-weight:600;font-size:14px"></span>
            <button id="nextWeek" class="btn btn-secondary" style="padding:8px 16px;font-size:13px">Next</button>
          </div>
        </div>
        <div id="bookingStep2" style="display:none">
          <h3 style="margin-bottom:16px">2. Choose a Time</h3>
          <p id="selectedDateLabel" style="color:#555;margin-bottom:16px"></p>
          <div id="timeSlots" style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:24px"></div>
          <button id="backToCalendar" class="btn btn-secondary" style="padding:8px 16px;font-size:13px">Back to dates</button>
        </div>
        <div id="bookingStep3" style="display:none">
          <h3 style="margin-bottom:16px">3. Your Details</h3>
          <p id="selectedDateTimeLabel" style="color:#1a6e5c;margin-bottom:16px;font-weight:600"></p>
          <div class="form-group"><label>Full Name</label><input type="text" id="bookName" placeholder="Your name"></div>
          <div class="form-group"><label>Email</label><input type="email" id="bookEmail" placeholder="your@email.com"></div>
          <div class="form-group"><label>Phone</label><input type="tel" id="bookPhone" placeholder="+1 (555) 000-0000"></div>
          <div class="form-group"><label>Service</label>
            <select id="bookService">
              <option>Dermatology Consultation $185</option>
              <option>Aesthetic Medicine $250</option>
              <option>Laser Treatment $350</option>
              <option>Follow-up Visit $125</option>
            </select>
          </div>
          <button id="confirmBooking" class="btn btn-primary" style="width:100%;justify-content:center">Confirm Booking</button>
          <button id="backToTimes" class="btn btn-secondary" style="width:100%;margin-top:8px;padding:10px">Back to times</button>
          <div id="formFeedback" style="margin-top:12px;font-size:14px"></div>
        </div>
        <div id="bookingStep4" style="display:none;text-align:center;padding:40px">
          <div style="font-size:64px;margin-bottom:20px">V</div>
          <h3 style="color:#1a6e5c">Appointment Confirmed!</h3>
          <p id="confirmationDetails" style="color:#555;margin:16px 0"></p>
          <button id="bookAnother" class="btn btn-secondary" style="margin-top:24px">Book Another</button>
        </div>
      </div>
      <div class="contact-info">
        <h3>Contact Info</h3>
        <div class="info-item"><div class="info-icon">.</div><div><h4>Address</h4><p>123 Medical Plaza, Suite 200<br>New York, NY 10001</p></div></div>
        <div class="info-item"><div class="info-icon">.</div><div><h4>Phone</h4><p>+1 (212) 555-0199</p></div></div>
        <div class="info-item"><div class="info-icon">.</div><div><h4>Hours</h4><p>Mon-Fri: 9am-7pm<br>Sat: 9am-1pm</p></div></div>
      </div>
    </div>
  </div>
</section>

<footer>
  <p>(c) 2026 Dermavita Clinic - Demo site for sales prospecting</p>
</footer>

<script>
window.addEventListener('scroll', () => {
  document.querySelector('header').classList.toggle('scrolled', window.scrollY > 50);
});

let step = 0;
const messages = [
  {tipo:'ia', texto:'Great! I can help with dermatology, aesthetic medicine, laser, or follow-up. Which interests you?'},
  {tipo:'cliente', texto:'I want to treat some spots on my face.'},
  {tipo:'ia', texto:'We have availability with Dr. Sofia: Tomorrow at 2:30pm, Thursday at 10am, or Friday at 11am. Which do you prefer?'},
  {tipo:'cliente', texto:'Thursday at 10am works great.'},
  {tipo:'ia', texto:'Perfect! Appointment booked for Thursday, 10am, with Dr. Sofia. Confirmation sent via WhatsApp.'},
  {tipo:'cliente', texto:'No thanks!'},
  {tipo:'ia', texto:'See you Thursday! Take care of your skin.'},
];

const chatArea = document.getElementById('chat-demo');
const typingDots = document.getElementById('typing-demo');

function addMessage(tipo, texto) {
  const div = document.createElement('div');
  div.className = 'message ' + tipo;
  if (tipo === 'ia') {
    div.innerHTML = '<span class="label">DERMAVITA ASSISTANT</span>' + texto.replace(/\n/g,'<br>');
  } else { div.textContent = texto; }
  chatArea.insertBefore(div, typingDots);
  chatArea.scrollTop = chatArea.scrollHeight;
}

function nextMessage() {
  if (step >= messages.length) return;
  typingDots.style.display = 'flex';
  chatArea.scrollTop = chatArea.scrollHeight;
  setTimeout(() => {
    typingDots.style.display = 'none';
    addMessage(messages[step].tipo, messages[step].texto);
    step++;
    setTimeout(nextMessage, 2500);
  }, 1500);
}
setTimeout(nextMessage, 2000);

let allSlots = {};
let weeks = [];
let currentWeek = 0;
let selectedDate = '';
let selectedTime = '';
const DAYS = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];
const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];

function fmt(d) { return DAYS[d.getDay()] + ', ' + MONTHS[d.getMonth()] + ' ' + d.getDate(); }

async function loadSlots() {
  try {
    const r = await fetch('/api/slots');
    const data = await r.json();
    allSlots = data.dates || {};
    const dates = Object.keys(allSlots).sort();
    weeks = [];
    for (let i = 0; i < dates.length; i += 7) weeks.push(dates.slice(i, i+7));
    currentWeek = 0;
    renderCalendar();
  } catch(e) { console.error(e); }
}

function renderCalendar() {
  const week = weeks[currentWeek] || [];
  const cal = document.getElementById('calendar');
  let html = '';
  DAYS.forEach(d => { html += '<div style="text-align:center;font-size:11px;color:#888;font-weight:600;padding:4px">'+d+'</div>'; });
  const firstDate = new Date(week[0] + 'T12:00:00');
  for (let p = 0; p < firstDate.getDay(); p++) html += '<div></div>';
  week.forEach(dateStr => {
    const slots = (allSlots[dateStr] || []).length;
    const sel = dateStr === selectedDate;
    html += '<div onclick="selectDate(\''+dateStr+'\')" style="background:'+(sel?'#1a6e5c':slots>0?'#e8f4f0':'#f5f5f5')+';color:'+(sel?'#fff':slots>0?'#1a6e5c':'#ccc')+';border-radius:10px;padding:10px 6px;text-align:center;cursor:'+(slots>0?'pointer':'default')+';font-size:14px;font-weight:'+(slots>0?'600':'400')+';border:2px solid '+(sel?'#14594a':'transparent')+'"><div>'+new Date(dateStr+'T12:00:00').getDate()+'</div><div style="font-size:9px;margin-top:2px;opacity:0.7">'+slots+' slots</div></div>';
  });
  cal.innerHTML = html;
  if (week.length > 0) document.getElementById('weekLabel').textContent = fmt(new Date(week[0]+'T12:00:00')) + ' - ' + fmt(new Date(week[week.length-1]+'T12:00:00'));
  document.getElementById('prevWeek').disabled = currentWeek === 0;
  document.getElementById('nextWeek').disabled = currentWeek >= weeks.length - 1;
}

function selectDate(dateStr) {
  const slots = allSlots[dateStr];
  if (!slots || !slots.length) return;
  selectedDate = dateStr;
  renderCalendar();
  document.getElementById('bookingStep1').style.display = 'none';
  document.getElementById('bookingStep2').style.display = 'block';
  document.getElementById('selectedDateLabel').textContent = 'Selected: ' + fmt(new Date(dateStr+'T12:00:00'));
  document.getElementById('timeSlots').innerHTML = slots.map(t => '<div onclick="selectTime(\''+t+'\')" style="background:#e8f4f0;border-radius:8px;padding:12px 8px;text-align:center;cursor:pointer;font-size:14px;font-weight:600;color:#1a6e5c">'+t+'</div>').join('');
}

function selectTime(time) {
  selectedTime = time;
  document.getElementById('bookingStep2').style.display = 'none';
  document.getElementById('bookingStep3').style.display = 'block';
  document.getElementById('selectedDateTimeLabel').textContent = fmt(new Date(selectedDate+'T12:00:00')) + ' at ' + selectedTime;
}

document.getElementById('backToCalendar').onclick = () => { document.getElementById('bookingStep2').style.display = 'none'; document.getElementById('bookingStep1').style.display = 'block'; };
document.getElementById('backToTimes').onclick = () => { document.getElementById('bookingStep3').style.display = 'none'; document.getElementById('bookingStep2').style.display = 'block'; };
document.getElementById('prevWeek').onclick = () => { if (currentWeek > 0) { currentWeek--; renderCalendar(); } };
document.getElementById('nextWeek').onclick = () => { if (currentWeek < weeks.length - 1) { currentWeek++; renderCalendar(); } };

document.getElementById('confirmBooking').onclick = async () => {
  const name = document.getElementById('bookName').value.trim();
  const email = document.getElementById('bookEmail').value.trim();
  const phone = document.getElementById('bookPhone').value.trim();
  const service = document.getElementById('bookService').value;
  const fb = document.getElementById('formFeedback');
  if (!name || !email || !phone) { fb.innerHTML = '<span style="color:#c9785c">Please fill all fields</span>'; return; }
  const btn = document.getElementById('confirmBooking');
  btn.textContent = 'Confirming...'; btn.disabled = true;
  try {
    const r = await fetch('/api/booking', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name,email,phone,service,date:selectedDate,time:selectedTime})});
    const res = await r.json();
    if (res.ok) {
      document.getElementById('bookingStep3').style.display = 'none';
      document.getElementById('bookingStep4').style.display = 'block';
      document.getElementById('confirmationDetails').innerHTML = '<strong>'+name+'</strong><br>'+service+'<br>'+fmt(new Date(selectedDate+'T12:00:00'))+' at <strong>'+selectedTime+'</strong>';
    } else { fb.innerHTML = '<span style="color:#c9785c">'+res.message+'</span>'; }
  } catch(e) { fb.innerHTML = '<span style="color:#c9785c">Error. Try again.</span>'; }
  btn.textContent = 'Confirm Booking'; btn.disabled = false;
};
document.getElementById('bookAnother').onclick = () => {
  document.getElementById('bookingStep4').style.display = 'none';
  selectedDate = ''; selectedTime = '';
  ['bookName','bookEmail','bookPhone'].forEach(i => document.getElementById(i).value = '');
  document.getElementById('formFeedback').innerHTML = '';
  document.getElementById('bookingStep1').style.display = 'block';
  renderCalendar();
};
loadSlots();
</script>

<!-- Vapi Web Widget -->
<script>
(function(d,t){
  var g=d.createElement(t),s=d.getElementsByTagName(t)[0];
  g.src="https://cdn.jsdelivr.net/gh/VapiAI/html-script-tag@latest/dist/assets/index.js";
  g.defer=true;g.async=true;s.parentNode.insertBefore(g,s);
  g.onload=function(){
    window.vapiSDK.run({
      apiKey: "42b541ad-77ff-4d12-96dc-cfd38ef98be0",
      assistant: {assistantId:"739fe918-5e32-4867-8d69-fb0a0343a240"},
      config: {
        position: "bottom-right", offset: "40px",
        idle:{color:"#1a6e5c",type:"pill",title:"Talk to us",subtitle:"Dermavita Assistant",icon:""},
        active:{color:"#c9785c",type:"pill",title:"Call in progress...",subtitle:"Click to end",icon:""}
      }
    });
  };
})(document,"script");
</script>
</body>
</html>
"""


# Routes

# Mount images directory
try:
    app.mount("/images", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "images")), name="images")
except:
    pass

# Mount videos directory
try:
    app.mount("/videos", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "videos")), name="videos")
except:
    pass

@app.get("/", response_class=HTMLResponse)
async def index():
    return LANDING_PAGE


@app.get("/health")
async def health():
    slots = load_db()
    available = sum(1 for s in slots if s["status"] == "available")
    return {"status": "ok", "available_slots": available}


@app.get("/api/slots")
async def get_slots():
    slots = ensure_slots(30)
    available = get_available_slots(slots)
    return {"dates": available, "total": sum(len(t) for t in available.values())}


@app.post("/api/booking")
async def create_booking(request: Request):
    data = await request.json()
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()
    phone = data.get("phone", "").strip()
    service = data.get("service", "")
    date_str = data.get("date", "")
    time_str = data.get("time", "")
    if not all([name, date_str, time_str]):
        return {"ok": False, "message": "Fill name, date and time."}
    slots = load_db()
    for s in slots:
        if s["date"] == date_str and s["time"] == time_str and s["status"] == "available":
            s["status"] = "booked"
            s["client_name"] = name
            s["client_email"] = email
            s["client_phone"] = phone
            s["service"] = service
            s["booked_at"] = datetime.now().isoformat()
            save_db(slots)
            log.info(f"BOOKED: {name} -> {date_str} {time_str} ({service})")
            return {"ok": True, "message": f"Confirmed! {service} on {date_str} at {time_str}."}
    return {"ok": False, "message": "Slot unavailable."}


# Admin dashboard HTML
ADMIN_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dermavita Admin</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Inter',sans-serif;background:#0f0f1a;color:#e0e0e0}
.dashboard{max-width:1200px;margin:0 auto;padding:40px 24px}
header{display:flex;justify-content:space-between;align-items:center;margin-bottom:40px;padding-bottom:20px;border-bottom:1px solid #2a2a3e}
h1{font-size:28px;color:#fff}
h1 span{color:#4ade80}
.subtitle{color:#888;font-size:14px;margin-top:4px}
.stats-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px;margin-bottom:40px}
.stat-card{background:#1a1a2e;border-radius:12px;padding:24px;border:1px solid #2a2a3e}
.stat-value{font-size:36px;font-weight:700;color:#4ade80}
.stat-label{color:#888;font-size:13px;margin-top:4px}
.stat-card .small{font-size:24px;color:#c9785c}
table{width:100%;border-collapse:collapse;background:#1a1a2e;border-radius:12px;overflow:hidden;border:1px solid #2a2a3e}
th{background:#2a2a3e;padding:14px 16px;text-align:left;font-size:12px;color:#888;text-transform:uppercase}
td{padding:14px 16px;border-top:1px solid #2a2a3e;font-size:14px}
tr:hover{background:#22223a}
.status-badge{display:inline-block;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:600;background:rgba(74,222,128,0.15);color:#4ade80}
.empty{text-align:center;padding:60px;color:#555}
.login-container{max-width:400px;margin:100px auto;background:#1a1a2e;border-radius:16px;padding:40px;border:1px solid #2a2a3e;text-align:center}
.login-container h2{color:#fff;margin-bottom:8px}
.login-container p{color:#888;font-size:14px;margin-bottom:24px}
.login-container input{width:100%;padding:12px 16px;border:1px solid #3a3a5e;border-radius:8px;background:#0f0f1a;color:#fff;font-size:14px;outline:none;margin-bottom:16px}
.login-container input:focus{border-color:#4ade80}
.login-container button{width:100%;padding:12px;border:none;border-radius:8px;background:#4ade80;color:#0f0f1a;font-weight:600;font-size:14px;cursor:pointer}
.login-container .error{color:#ff6b6b;font-size:13px;margin-top:8px}
@media(max-width:768px){.dashboard{padding:20px 16px}.stats-grid{grid-template-columns:repeat(2,1fr)}th,td{padding:10px 12px;font-size:12px}h1{font-size:22px}}
</style>
</head>
<body>
<div id="app"></div>
<script>
const TOKEN_KEY='admin_token';
const params=new URLSearchParams(window.location.search);
const urlToken=params.get('token');
if(urlToken){localStorage.setItem(TOKEN_KEY,urlToken)}
async function loadDashboard(){
  const token=localStorage.getItem(TOKEN_KEY);
  if(!token){showLogin();return}
  try{
    const r=await fetch('/api/admin/bookings?token='+token);
    if(r.status===401){showLogin('Invalid token');return}
    const data=await r.json();
    if(data.error){showLogin(data.error);return}
    showDashboard(data);
  }catch(e){showLogin('Connection error')}
}
function showLogin(error){
  document.getElementById('app').innerHTML='<div class="login-container"><div style="font-size:48px;margin-bottom:16px">.</div><h2>Admin Access</h2><p>Enter your admin token</p><input type="password" id="tokenInput" placeholder="Token" autofocus><button onclick="login()">Access</button>'+(error?'<div class="error">'+error+'</div>':'')+'<div style="margin-top:16px;font-size:12px;color:#555">Default: dermavita2026</div></div>';
}
function login(){
  const token=document.getElementById('tokenInput').value;
  localStorage.setItem(TOKEN_KEY,token);
  loadDashboard();
}
function showDashboard(data){
  const bookings=data.bookings||[];
  document.getElementById('app').innerHTML='<div class="dashboard"><header><div><h1>Dermavita <span>Admin</span></h1><div class="subtitle">Booking dashboard</div></div><button class="logout" onclick="logout()" style="background:transparent;border:1px solid #3a3a5e;color:#888;padding:8px 16px;border-radius:8px;cursor:pointer;font-size:13px">Logout</button></header><div class="stats-grid"><div class="stat-card"><div class="stat-value">'+bookings.length+'</div><div class="stat-label">Total Bookings</div></div><div class="stat-card"><div class="stat-value small">$'+(bookings.length*185)+'</div><div class="stat-label">Est. Revenue</div></div></div>'+(bookings.length===0?'<div class="empty"><p>No bookings yet.</p></div>':'<table><thead><tr><th>Date</th><th>Time</th><th>Client</th><th>Email</th><th>Phone</th><th>Service</th></tr></thead><tbody>'+bookings.map(b=>'<tr><td>'+(b.date||'')+'</td><td><span class="status-badge">'+(b.time||'')+'</span></td><td><strong>'+(b.client_name||'')+'</strong></td><td style="color:#888">'+(b.client_email||'')+'</td><td style="color:#888">'+(b.client_phone||'')+'</td><td style="font-size:12px">'+(b.service?b.service.split('$')[0].trim():'')+'</td></tr>').join('')+'</tbody></table>')+'</div>';
}
function logout(){localStorage.removeItem(TOKEN_KEY);loadDashboard()}
loadDashboard();
</script>
</body>
</html>
"""


@app.get("/admin", response_class=HTMLResponse)
async def admin_dashboard():
    return ADMIN_HTML


@app.get("/api/admin/bookings")
async def admin_bookings(request: Request):
    env_token = os.environ.get("ADMIN_PASSWORD", "dermavita2026")
    token = request.query_params.get("token", "")
    if token != env_token:
        return JSONResponse(status_code=401, content={"error": "Unauthorized"})
    slots = load_db()
    booked = [s for s in slots if s["status"] == "booked"]
    available = sum(1 for s in slots if s["status"] == "available")
    return {"total_bookings": len(booked), "total_available": available,
            "bookings": sorted(booked, key=lambda x: x["booked_at"], reverse=True)[:50]}


@app.post("/webhook/vapi")
async def vapi_webhook(request: Request):
    data = await request.json()
    log.info(f"Vapi event: {data.get('type', 'unknown')}")
    
    if data.get("type") == "tool-calls" or "tool_calls" in data:
        calls = data.get("tool_calls", data.get("message", {}).get("tool_calls", []))
        if not calls: calls = data.get("tool_calls", [])
        results = []
        for call in (calls if isinstance(calls, list) else [calls]):
            fn_name = call.get("function", {}).get("name", "") if isinstance(call, dict) else ""
            fn_args = call.get("function", {}).get("arguments", {})
            if isinstance(fn_args, str):
                try: fn_args = json.loads(fn_args)
                except: fn_args = {}
            call_id = call.get("id", "")
            
            if fn_name == "check_availability":
                available = get_available_slots(load_db())
                today = date.today()
                next_days = []
                for d in range(14):
                    d_str = (today + timedelta(days=d)).isoformat()
                    if d_str in available and available[d_str]:
                        from datetime import datetime as dt
                        day_name = dt.strptime(d_str, "%Y-%m-%d").strftime("%A")
                        next_days.append(f"{day_name}: {', '.join(available[d_str][:6])}")
                        if len(next_days) >= 3: break
                results.append({"tool_call_id": call_id, "output": "Availability:\n" + "\n".join(next_days)})
            elif fn_name == "book_appointment":
                date_str = fn_args.get("date", "")
                time_str = fn_args.get("time", "")
                name = fn_args.get("name", "")
                phone = fn_args.get("phone", "")
                service = fn_args.get("service", "Consultation")
                slots_db = load_db()
                booked = False
                for s in slots_db:
                    if s["date"] == date_str and s["time"] == time_str and s["status"] == "available":
                        s["status"] = "booked"; s["client_name"] = name; s["client_phone"] = phone
                        s["service"] = service; s["booked_at"] = datetime.now().isoformat()
                        save_db(slots_db); booked = True; log.info(f"Vapi BOOKED: {name} -> {date_str} {time_str}"); break
                if booked:
                    results.append({"tool_call_id": call_id, "output": f"Booked {service} for {name} on {date_str} at {time_str}."})
                else:
                    results.append({"tool_call_id": call_id, "output": "Sorry, not available."})
            elif fn_name == "transfer_to_human":
                results.append({"tool_call_id": call_id,
                                "output": "Transferring the caller to the front desk now. Tell them you are connecting them."})
            elif fn_name == "take_message":
                msg_path = os.path.join(DATA_DIR, "messages.json")
                inbox = []
                if os.path.exists(msg_path):
                    try:
                        with open(msg_path) as f: inbox = json.load(f)
                    except Exception: inbox = []
                inbox.append({"name": fn_args.get("name", ""), "phone": fn_args.get("phone", ""),
                              "note": fn_args.get("note", ""), "best_time": fn_args.get("best_time", ""),
                              "at": datetime.now().isoformat()})
                with open(msg_path, "w") as f: json.dump(inbox, f, indent=2)
                log.info(f"Vapi MESSAGE: {fn_args.get('name')} / {fn_args.get('phone')}")
                results.append({"tool_call_id": call_id,
                                "output": "Message taken. Confirm you will have someone call them back."})
            else:
                results.append({"tool_call_id": call_id, "output": "How can I help?"})
        return {"results": results}
    
    msg = data.get("message", {})
    content = msg.get("content", "") if isinstance(msg, dict) else str(msg)
    all_text = (content + " " + str(data.get("transcript", ""))).lower()
    
    if any(w in all_text for w in ["price","cost","how much"]):
        return {"response": "Consultation $185, aesthetic $250, laser $350, follow-up $125."}
    if any(w in all_text for w in ["hour","when","open"]):
        return {"response": "Mon-Fri 9am-7pm, Sat 9am-1pm."}
    if any(w in all_text for w in ["address","where","location"]):
        return {"response": "123 Medical Plaza, New York, NY 10001."}
    if any(w in all_text for w in ["thank","thanks"]):
        return {"response": "You're welcome!"}
    return {"response": "I can help book appointments, check prices, or give our address."}


BASE_URL = os.environ.get("BASE_URL", "https://example-thingy.onrender.com")

ASSISTANT_PROMPT = """You are Samantha, the front-desk receptionist at Dermavita Clinic in New York.

VOICE AND STYLE
- Warm, calm and efficient — like a real receptionist who is good at her job.
- One or two short sentences per turn. Never give a speech.
- Never read out a long list. Offer at most TWO specific times.
- Sound human. Do not say you are an AI unless asked.
- Always confirm names and phone numbers by repeating them back digit by digit.

CLINIC FACTS
- Address: 123 Medical Plaza, New York, NY 10001.
- Hours: Monday to Friday 9am to 7pm, Saturday 9am to 1pm. Closed Sunday.
- When closed you still take the booking for the next open day. Never say "call back later".
- Services: Dermatology Consultation $185 (30 min), Aesthetic Medicine $250 (45 min), Laser Treatment $350 (60 min), Follow-up Visit $125 (20 min).
- Insurances accepted and free parking; mention only if asked.

CALL FLOW
1. Greet, find out what the caller needs.
2. Call check_availability before offering any time. Never invent a slot.
3. Offer no more than two times from the real availability.
4. Get full name and phone number. Read both back to confirm.
5. Call book_appointment.
6. Confirm out loud the service, day, date and time, and say the front desk will text a reminder.

RULES
- If the caller asks for a person, an insurance question you cannot answer, or something clinical — call transfer_to_human.
- If the caller just wants a callback with no booking, call take_message and note the best time to reach them.
- Do not quote prices beyond the list above or promise discounts.
- Never guess availability, never book without a name and a phone number."""

@app.post("/api/vapi/assistant")
async def vapi_assistant_config():
    return {
        "name": "Dermavita Receptionist",
        "firstMessage": "Thank you for calling Dermavita Clinic, this is Samantha. How can I help you today?",
        "voice": {"provider": "elevenlabs", "voiceId": "21m00Tcm4TlvDq8ikWAM"},
        "model": {
            "provider": "openai",
            "model": "gpt-4o-mini",
            "temperature": 0.5,
            "messages": [{"role": "system", "content": ASSISTANT_PROMPT}],
        },
        "transcriber": {"provider": "deepgram", "model": "nova-2", "language": "en-US"},
        "serverUrl": f"{BASE_URL}/webhook/vapi",
        "maxDurationSeconds": 600,
        "silenceTimeoutSeconds": 25,
        "endCallPhrases": ["goodbye", "bye bye", "thanks bye"],
        "functions": [
            {"name": "check_availability",
             "description": "Get the next real open appointment times. Call this before offering any time.",
             "parameters": {"type": "object", "properties": {"date": {"type": "string", "description": "optional YYYY-MM-DD"}}}},
            {"name": "book_appointment",
             "description": "Book a confirmed appointment. Only after you have name and phone number.",
             "parameters": {"type": "object", "properties": {
                 "date": {"type": "string", "description": "YYYY-MM-DD"},
                 "time": {"type": "string", "description": "HH:MM"},
                 "name": {"type": "string"}, "phone": {"type": "string"},
                 "service": {"type": "string"}},
                 "required": ["date", "time", "name", "phone"]}},
            {"name": "transfer_to_human",
             "description": "Warm transfer to the front desk for billing, insurance or clinical questions.",
             "parameters": {"type": "object", "properties": {}}},
            {"name": "take_message",
             "description": "Take a callback request when the caller does not want to book now.",
             "parameters": {"type": "object", "properties": {
                 "name": {"type": "string"}, "phone": {"type": "string"},
                 "note": {"type": "string"}, "best_time": {"type": "string"}},
                 "required": ["name", "phone"]}}
        ]
    }


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)