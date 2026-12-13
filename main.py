"""
Dermavita Clinic — Demo Site
─────────────────────────────
Demo site for commercial prospecting.
Landing page + Vapi webhook + REAL booking system (JSON file).
Multi-step calendar booking. Persistent storage. Admin dashboard.

Deploy no Render:
  1. git push para GitHub
  2. Render → New Web Service → liga ao repo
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

# ── Persistent database (JSON file) ────────────────────────────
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
    """Generate slots if they don't exist for upcoming days."""
    slots = load_db()
    existing_dates = set(s["date"] for s in slots if s["status"] == "available")
    
    today = date.today()
    new_slots = []
    for d in range(dias):
        d_str = (today + timedelta(days=d)).isoformat()
        if d_str not in existing_dates:
            for t in TIME_SLOTS:
                new_slots.append({
                    "date": d_str,
                    "time": t,
                    "status": "available",
                    "client_name": None,
                    "client_email": None,
                    "client_phone": None,
                    "service": None,
                    "booked_at": None
                })
    
    if new_slots:
        slots.extend(new_slots)
        save_db(slots)
        log.info(f"📅 Generated {len(new_slots)} new slots")
    
    return slots

# Ensure slots exist on startup
ensure_slots(30)

SERVICES = [
    {"name": "Dermatology Consultation", "duration": "30 min", "price": "$185"},
    {"name": "Aesthetic Medicine", "duration": "45 min", "price": "$250"},
    {"name": "Laser Treatment", "duration": "60 min", "price": "$350"},
    {"name": "Follow-up Visit", "duration": "20 min", "price": "$125"},
]

# ── Helper: get slots grouped by date ──────────────────────────
def get_available_slots(slots):
    from collections import defaultdict
    by_date = defaultdict(list)
    for s in slots:
        if s["status"] == "available":
            by_date[s["date"]].append(s["time"])
    return {d: sorted(t) for d, t in sorted(by_date.items())}

# ── LANDING PAGE ───────────────────────────────────────────────────

LANDING_PAGE = r"""<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Dermavita — Dermatology & Aesthetic Medicine</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
/* ── RESET ── */
*,*::before,*::after{margin:0;padding:0;box-sizing:border-box}
html{scroll-behavior:smooth}
body{font-family:'Inter',sans-serif;color:#1a1a2e;background:#faf9f8;line-height:1.7}

/* ── HEADER ── */
header{position:fixed;top:0;width:100%;z-index:100;background:rgba(255,255,255,0.95);backdrop-filter:blur(12px);border-bottom:1px solid rgba(0,0,0,0.05);transition:all 0.3s}
header.scrolled{box-shadow:0 4px 30px rgba(0,0,0,0.08)}
nav{max-width:1200px;margin:0 auto;padding:16px 24px;display:flex;justify-content:space-between;align-items:center}
.logo{font-family:'Playfair Display',serif;font-size:24px;font-weight:700;color:#1a6e5c;text-decoration:none}
.logo span{color:#c9785c}
.nav-links{display:flex;gap:32px;list-style:none;align-items:center}
.nav-links a{text-decoration:none;color:#1a1a2e;font-size:14px;font-weight:500;transition:color 0.2s;letter-spacing:0.3px}
.nav-links a:hover{color:#1a6e5c}
.btn-nav{background:#1a6e5c;color:#fff!important;padding:10px 24px;border-radius:8px;font-weight:600!important;font-size:13px!important}
.btn-nav:hover{background:#14594a!important}

/* ── HERO ── */
.hero{min-height:100vh;display:flex;align-items:center;background:linear-gradient(135deg,#faf9f8 0%,#f0eeeb 100%);padding:120px 24px 80px;position:relative;overflow:hidden}
.hero::before{content:'';position:absolute;top:-50%;right:-20%;width:600px;height:600px;border-radius:50%;background:radial-gradient(circle,rgba(26,110,92,0.08) 0%,transparent 70%)}
.hero::after{content:'';position:absolute;bottom:-30%;left:-10%;width:400px;height:400px;border-radius:50%;background:radial-gradient(circle,rgba(201,120,92,0.06) 0%,transparent 70%)}
.hero-content{max-width:1200px;margin:0 auto;display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center;position:relative;z-index:1}
.hero-text h1{font-family:'Playfair Display',serif;font-size:56px;line-height:1.15;margin-bottom:20px;color:#1a1a2e}
.hero-text h1 span{color:#1a6e5c}
.hero-text p{font-size:18px;color:#555;margin-bottom:32px;max-width:480px;line-height:1.8}
.hero-buttons{display:flex;gap:16px;flex-wrap:wrap}
.btn{display:inline-flex;align-items:center;gap:8px;padding:14px 32px;border-radius:10px;font-size:15px;font-weight:600;text-decoration:none;transition:all 0.3s;cursor:pointer;border:none}
.btn-primary{background:#1a6e5c;color:#fff}
.btn-primary:hover{transform:translateY(-2px);box-shadow:0 8px 30px rgba(26,110,92,0.3)}
.btn-secondary{background:#fff;color:#1a1a2e;border:1.5px solid #ddd}
.btn-secondary:hover{transform:translateY(-2px);border-color:#1a6e5c}

/* ── PHONE MOCKUP ── */
.hero-mockup{position:relative}
.mockup-container{position:relative;max-width:340px;margin:0 auto}
.phone-frame{background:#1a1a2e;border-radius:40px;padding:12px;box-shadow:0 25px 80px rgba(0,0,0,0.15)}
.phone-screen{background:linear-gradient(180deg,#f8f6f4 0%,#fff 100%);border-radius:30px;overflow:hidden;min-height:540px}
.phone-header{background:#1a6e5c;padding:20px;color:#fff;display:flex;align-items:center;gap:12px}
.phone-avatar{width:36px;height:36px;border-radius:50%;background:rgba(255,255,255,0.2);display:flex;align-items:center;justify-content:center;font-size:16px}
.phone-avatar img{width:36px;height:36px;border-radius:50%;object-fit:cover}
.phone-header-text{flex:1}
.phone-header-text h4{font-size:14px;font-weight:600}
.phone-header-text p{font-size:11px;opacity:0.8}
.phone-header .status{width:8px;height:8px;background:#4ade80;border-radius:50%;animation:pulse 2s infinite}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:0.4}}

.chat-area{padding:16px;display:flex;flex-direction:column;gap:12px;min-height:430px}
.message{max-width:80%;padding:12px 16px;border-radius:16px;font-size:13px;line-height:1.6;animation:fadeIn 0.4s}
@keyframes fadeIn{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
.message.ia{background:#e8f4f0;border-bottom-left-radius:4px;align-self:flex-start;color:#1a1a2e}
.message.ia .label{font-size:10px;color:#1a6e5c;font-weight:600;margin-bottom:4px;display:block}
.message.cliente{background:#1a6e5c;color:#fff;border-bottom-right-radius:4px;align-self:flex-end}
.typing-dots{display:flex;gap:4px;padding:12px 16px;background:#e8f4f0;border-radius:16px;border-bottom-left-radius:4px;align-self:flex-start}
.typing-dots span{width:8px;height:8px;background:#1a6e5c;border-radius:50%;animation:bounce 1.4s infinite}
.typing-dots span:nth-child(2){animation-delay:0.2s}
.typing-dots span:nth-child(3){animation-delay:0.4s}
@keyframes bounce{0%,80%,100%{transform:translateY(0)}40%{transform:translateY(-6px)}}
.chat-input{display:flex;gap:8px;padding:12px 16px;border-top:1px solid #eee;background:#fff;border-radius:0 0 30px 30px}
.chat-input input{flex:1;border:1px solid #ddd;border-radius:20px;padding:8px 16px;font-size:13px;outline:none}
.chat-input input:focus{border-color:#1a6e5c}
.chat-input button{width:36px;height:36px;border-radius:50%;background:#1a6e5c;color:#fff;border:none;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:16px}

/* ── SECTIONS ── */
.section{padding:100px 24px}
.section-title{text-align:center;margin-bottom:60px}
.section-title h2{font-family:'Playfair Display',serif;font-size:40px;color:#1a1a2e;margin-bottom:16px}
.section-title p{color:#777;font-size:16px;max-width:600px;margin:0 auto}
.section-inner{max-width:1200px;margin:0 auto}

/* ── SERVICES ── */
#servicos{background:#fff}
.services-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:24px}
.service-card{background:#faf9f8;border-radius:16px;padding:32px;transition:all 0.3s;border:1px solid #eee}
.service-card:hover{transform:translateY(-4px);box-shadow:0 12px 40px rgba(0,0,0,0.06);border-color:#1a6e5c}
.service-icon{width:48px;height:48px;border-radius:12px;background:rgba(26,110,92,0.1);display:flex;align-items:center;justify-content:center;font-size:24px;margin-bottom:16px}
.service-card h3{font-size:18px;margin-bottom:8px;color:#1a1a2e}
.service-card p{font-size:14px;color:#777;margin-bottom:12px}
.service-card .price{font-weight:700;color:#1a6e5c;font-size:18px}

/* ── ABOUT ── */
#sobre{background:linear-gradient(135deg,#f0eeeb 0%,#faf9f8 100%)}
.about-grid{display:grid;grid-template-columns:1fr 1fr;gap:60px;align-items:center}
.about-text h3{font-family:'Playfair Display',serif;font-size:36px;margin-bottom:20px}
.about-text p{color:#555;font-size:16px;margin-bottom:16px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin-top:32px}
.stat{text-align:center}
.stat-value{font-size:36px;font-weight:700;color:#1a6e5c;font-family:'Playfair Display',serif}
.stat-label{font-size:13px;color:#888;margin-top:4px}
.about-image{background:#ddd;border-radius:20px;overflow:hidden;height:400px;background:linear-gradient(135deg,#c9785c,#1a6e5c);display:flex;align-items:center;justify-content:center;color:#fff;font-size:60px}

/* ── HOW IT WORKS ── */
#como-funciona{background:#fff}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:32px;text-align:center}
.step{position:relative}
.step-number{width:56px;height:56px;border-radius:50%;background:#1a6e5c;color:#fff;display:flex;align-items:center;justify-content:center;font-size:20px;font-weight:700;margin:0 auto 16px}
.step h3{font-size:18px;margin-bottom:8px}
.step p{font-size:14px;color:#777}

/* ── VOICE FEATURE ── */
#voice{background:linear-gradient(135deg,#1a6e5c 0%,#14594a 100%);color:#fff;text-align:center}
#voice .section-title h2{color:#fff}
#voice .section-title p{color:rgba(255,255,255,0.7)}
.voice-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:24px;margin-top:40px}
.voice-card{background:rgba(255,255,255,0.1);backdrop-filter:blur(12px);border-radius:16px;padding:32px;border:1px solid rgba(255,255,255,0.15)}
.voice-card h3{font-size:18px;margin-bottom:8px}
.voice-card p{font-size:14px;opacity:0.8}

/* ── CONTACT ── */
#contactos{background:#fff}
.contact-grid{display:grid;grid-template-columns:1fr 1fr;gap:60px}
.contact-form{background:#faf9f8;border-radius:16px;padding:40px;border:1px solid #eee}
.form-group{margin-bottom:20px}
.form-group label{display:block;font-size:13px;font-weight:600;color:#555;margin-bottom:6px}
.form-group input,.form-group select,.form-group textarea{width:100%;padding:12px 16px;border:1px solid #ddd;border-radius:8px;font-size:14px;outline:none;transition:border-color 0.2s;font-family:'Inter',sans-serif}
.form-group input:focus,.form-group select:focus,.form-group textarea:focus{border-color:#1a6e5c}
.form-group textarea{resize:vertical;min-height:100px}
.contact-info{padding:20px}
.contact-info h3{font-size:22px;margin-bottom:24px;font-family:'Playfair Display',serif}
.info-item{display:flex;gap:16px;margin-bottom:20px;align-items:flex-start}
.info-icon{width:40px;height:40px;border-radius:10px;background:rgba(26,110,92,0.1);display:flex;align-items:center;justify-content:center;font-size:18px;flex-shrink:0}
.info-item h4{font-size:14px;color:#1a1a2e;margin-bottom:2px}
.info-item p{font-size:14px;color:#777}

/* ── FOOTER ── */
footer{background:#1a1a2e;color:rgba(255,255,255,0.6);padding:40px 24px;text-align:center;font-size:14px}
footer a{color:rgba(255,255,255,0.8);text-decoration:none}
footer a:hover{color:#fff}

/* ── RESPONSIVE ── */
@media(max-width:768px){
  .hero-content{grid-template-columns:1fr;gap:30px}
  .hero-text h1{font-size:32px}
  .hero-text p{font-size:16px}
  .about-grid{grid-template-columns:1fr}
  .contact-grid{grid-template-columns:1fr}
  .nav-links{display:none}
  .stats{grid-template-columns:repeat(3,1fr);gap:12px}
  .stats .stat-value{font-size:28px}
  .section{padding:60px 16px}
  .section-title h2{font-size:28px}
  .section-title p{font-size:14px}
  .mockup-container{max-width:280px}
  .phone-screen{min-height:440px}
  .chat-area{min-height:350px;padding:12px}
  .message{font-size:12px;padding:10px 12px}
  .services-grid{grid-template-columns:1fr}
  .service-card{padding:24px}
  .voice-cards{grid-template-columns:1fr 1fr;gap:12px}
  .voice-card{padding:20px}
  .steps{grid-template-columns:1fr;gap:24px}
  .hero-buttons .btn{padding:12px 20px;font-size:14px;width:100%;justify-content:center}
  .hero-buttons{flex-direction:column}
  .about-image{height:250px}
  .contact-form{padding:24px}
  .contact-info{padding:10px}
  #calendar{font-size:12px}
  #calendar > div{padding:8px 4px!important}
  #timeSlots{grid-template-columns:repeat(2,1fr)!important}
  #timeSlots > div{padding:10px 6px!important;font-size:13px!important}
}

@media(max-width:480px){
  .hero-text h1{font-size:26px}
  .mockup-container{max-width:240px}
  .phone-screen{min-height:380px}
  .chat-area{min-height:300px}
  .voice-cards{grid-template-columns:1fr}
  #timeSlots{grid-template-columns:repeat(2,1fr)!important}
  header nav{padding:12px 16px}
  .logo{font-size:20px}
  .stat-value{font-size:24px!important}
  .contact-form{padding:16px}
}
</style>
</head>
<body>

<header id="header">
  <nav>
    <a href="#" class="logo">Dermavita<span>.</span></a>
    <ul class="nav-links">
      <li><a href="#servicos">Services</a></li>
      <li><a href="#sobre">About</a></li>
      <li><a href="#como-funciona">How It Works</a></li>
      <li><a href="#voice">AI Voice</a></li>
      <li><a href="#contactos">Contact</a></li>
      <li><a href="#contactos" class="btn-nav">Book Appointment</a></li>
    </ul>
  </nav>
</header>

<!-- ─── HERO ─── -->
<section class="hero">
  <div class="hero-content">
    <div class="hero-text">
      <h1>Your skin deserves <span>smart care</span></h1>
      <p>At Dermavita, we combine expert dermatology with AI voice technology to make bookings faster and more human.</p>
      <div class="hero-buttons">
        <a href="#contactos" class="btn btn-primary">📅 Book Appointment</a>
        <a href="#voice" class="btn btn-secondary">🎧 Try AI Assistant</a>
      </div>
    </div>
    <div class="hero-mockup">
      <div class="mockup-container">
        <div class="phone-frame">
          <div class="phone-screen">
            <div class="phone-header">
              <div class="phone-avatar">👩‍⚕️</div>
              <div class="phone-header-text">
                <h4>Dermavita</h4>
                <p>Virtual Assistant</p>
              </div>
              <div class="status"></div>
            </div>
            <div class="chat-area" id="chat-demo">
              <div class="message ia">
                <span class="label">DERMAVITA ASSISTANT</span>
                Hi! 🌿 I'm the Dermavita virtual assistant. How can I help? Would you like to book an appointment?
              </div>
              <div class="message cliente">
                I'd like to book a dermatology appointment this week.
              </div>
              <div class="message ia">
                <span class="label">DERMAVITA ASSISTANT</span>
                Sure! We have availability tomorrow at 10am, 11:30am and 2pm. Or Wednesday at 9am, 3pm and 4:30pm. Which works best?
              </div>
              <div class="typing-dots" id="typing-demo" style="display:none">
                <span></span><span></span><span></span>
              </div>
            </div>
            <div class="chat-input">
              <input type="text" placeholder="Type or speak..." disabled>
              <button>→</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- ─── SERVIÇOS ─── -->
<section class="section" id="servicos">
  <div class="section-inner">
    <div class="section-title">
      <h2>Our Services</h2>
      <p>Specialized care for every skin type, with cutting-edge technology and personalized attention.</p>
    </div>
    <div class="services-grid">
      <div class="service-card">
        <div class="service-icon">🔬</div>
        <h3>Dermatology Consultation</h3>
        <p>Diagnosis and treatment of skin, hair, and nail conditions with dedicated specialists.</p>
        <div class="price">$185</div>
      </div>
      <div class="service-card">
        <div class="service-icon">✨</div>
        <h3>Aesthetic Medicine</h3>
        <p>Minimally invasive procedures for personalized facial and body rejuvenation.</p>
        <div class="price">$250</div>
      </div>
      <div class="service-card">
        <div class="service-icon">💡</div>
        <h3>Laser Treatment</h3>
        <p>Lesion removal, skin revitalization, and laser hair removal with state-of-the-art equipment.</p>
        <div class="price">$350</div>
      </div>
      <div class="service-card">
        <div class="service-icon">📋</div>
        <h3>Follow-up Visit</h3>
        <p>Personalized follow-up consultations to ensure the best results from your treatment.</p>
        <div class="price">$125</div>
      </div>
    </div>
  </div>
</section>

<!-- ─── SOBRE ─── -->
<section class="section" id="sobre">
  <div class="section-inner">
    <div class="about-grid">
      <div class="about-text">
        <h3>Excellence in skin care since 2018</h3>
        <p>Dermavita was born from a passion for dermatology and a desire to offer more human, accessible, and efficient care.</p>
        <p>Our team consists of specialist doctors who combine clinical experience with the most advanced technologies — including AI to streamline scheduling and patient follow-up.</p>
        <div class="stats">
          <div class="stat">
            <div class="stat-value">5000+</div>
            <div class="stat-label">Patients</div>
          </div>
          <div class="stat">
            <div class="stat-value">98%</div>
            <div class="stat-label">Satisfaction</div>
          </div>
          <div class="stat">
            <div class="stat-value">12</div>
            <div class="stat-label">Specialists</div>
          </div>
        </div>
      </div>
      <div class="about-image">
        <div>🏥</div>
      </div>
    </div>
  </div>
</section>

<!-- ─── COMO FUNCIONA ─── -->
<section class="section" id="como-funciona">
  <div class="section-inner">
    <div class="section-title">
      <h2>How Voice Booking Works</h2>
      <p>From call to confirmation in seconds. No waiting, no forms.</p>
    </div>
    <div class="steps">
      <div class="step">
        <div class="step-number">1</div>
        <h3>📞 Call or Speak</h3>
        <p>Call the clinic or click the voice button on the site. Our AI assistant answers.</p>
      </div>
      <div class="step">
        <div class="step-number">2</div>
        <h3>🗣️ Say What You Need</h3>
        <p>"I want to book dermatology for Wednesday morning." Natural, like talking to a receptionist.</p>
      </div>
      <div class="step">
        <div class="step-number">3</div>
        <h3>✅ Confirmation</h3>
        <p>The assistant checks availability, books, and sends confirmation via SMS/WhatsApp.</p>
      </div>
    </div>
  </div>
</section>

<!-- ─── VOICE AI ─── -->
<section class="section" id="voice">
  <div class="section-inner">
    <div class="section-title">
      <h2>🎧 AI Voice Assistant</h2>
      <p>Our virtual receptionist is available 24/7 to book appointments, answer questions, and streamline your visit.</p>
    </div>
    <div class="voice-cards">
      <div class="voice-card">
        <h3>📱 Instant Booking</h3>
        <p>No waiting on hold. The assistant checks available slots and books instantly.</p>
      </div>
      <div class="voice-card">
        <h3>🌍 Available 24/7</h3>
        <p>Book appointments anytime, including weekends and holidays.</p>
      </div>
      <div class="voice-card">
        <h3>💬 WhatsApp Integrated</h3>
        <p>Receive confirmations, reminders, and follow-ups via WhatsApp automatically.</p>
      </div>
      <div class="voice-card">
        <h3>📊 Synced Calendar</h3>
        <p>Integrates with Google Calendar, Calendly or SimplyBook — no system change needed.</p>
      </div>
    </div>
  </div>
</section>

<!-- ─── CONTACTOS / BOOKING ─── -->
<section class="section" id="contactos">
  <div class="section-inner">
    <div class="section-title">
      <h2>Book Your Appointment</h2>
      <p>Fill out the form or call us. Or try our virtual assistant — the voice button is in the bottom right corner.</p>
    </div>
    <div class="contact-grid">
      <div class="contact-form">
              <!-- Step 1: Calendar Date Picker -->
              <div id="bookingStep1">
                <h3 style="margin-bottom:16px;font-family:'Playfair Display',serif;font-size:20px">1. Pick a Date 📅</h3>
                <div id="calendar" style="display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin-bottom:24px"></div>
                <div style="display:flex;gap:8px;margin-bottom:20px">
                  <button id="prevWeek" class="btn btn-secondary" style="padding:8px 16px;font-size:13px">← Previous</button>
                  <span id="weekLabel" style="flex:1;text-align:center;padding:8px;font-weight:600;font-size:14px"></span>
                  <button id="nextWeek" class="btn btn-secondary" style="padding:8px 16px;font-size:13px">Next →</button>
                </div>
              </div>

              <!-- Step 2: Time Slot Selection -->
              <div id="bookingStep2" style="display:none">
                <h3 style="margin-bottom:16px;font-family:'Playfair Display',serif;font-size:20px">2. Choose a Time ⏰</h3>
                <p id="selectedDateLabel" style="color:#555;margin-bottom:16px;font-size:14px"></p>
                <div id="timeSlots" style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:24px"></div>
                <button id="backToCalendar" class="btn btn-secondary" style="padding:8px 16px;font-size:13px">← Back to dates</button>
              </div>

              <!-- Step 3: Patient Info -->
              <div id="bookingStep3" style="display:none">
                <h3 style="margin-bottom:16px;font-family:'Playfair Display',serif;font-size:20px">3. Your Details ✍️</h3>
                <p id="selectedDateTimeLabel" style="color:#1a6e5c;margin-bottom:16px;font-size:14px;font-weight:600"></p>
                <div class="form-group">
                  <label>Full Name</label>
                  <input type="text" id="bookName" placeholder="Your name" required>
                </div>
                <div class="form-group">
                  <label>Email</label>
                  <input type="email" id="bookEmail" placeholder="your@email.com" required>
                </div>
                <div class="form-group">
                  <label>Phone</label>
                  <input type="tel" id="bookPhone" placeholder="+1 (555) 000-0000" required>
                </div>
                <div class="form-group">
                  <label>Service</label>
                  <select id="bookService">
                    <option>Dermatology Consultation — $185</option>
                    <option>Aesthetic Medicine — $250</option>
                    <option>Laser Treatment — $350</option>
                    <option>Follow-up Visit — $125</option>
                  </select>
                </div>
                <button type="button" id="confirmBooking" class="btn btn-primary" style="width:100%;justify-content:center">
                  ✅ Confirm Booking
                </button>
                <button id="backToTimes" class="btn btn-secondary" style="width:100%;justify-content:center;margin-top:8px;padding:10px">← Back to times</button>
                <div id="formFeedback" style="margin-top:12px;font-size:14px"></div>
              </div>

              <!-- Step 4: Confirmation -->
              <div id="bookingStep4" style="display:none;text-align:center;padding:40px 20px">
                <div style="font-size:64px;margin-bottom:20px">🎉</div>
                <h3 style="font-family:'Playfair Display',serif;font-size:24px;color:#1a6e5c">Appointment Confirmed!</h3>
                <p id="confirmationDetails" style="color:#555;margin:16px 0;font-size:16px;line-height:1.8"></p>
                <p style="color:#888;font-size:14px">A confirmation has been sent to your email and phone. See you soon! 🌿</p>
                <button id="bookAnother" class="btn btn-secondary" style="margin-top:24px;padding:10px 24px">📅 Book Another</button>
              </div>
            </div>
      <div class="contact-info">
        <h3>Contact Info</h3>
        <div class="info-item">
          <div class="info-icon">📍</div>
          <div>
            <h4>Address</h4>
            <p>123 Medical Plaza, Suite 200<br>New York, NY 10001</p>
          </div>
        </div>
        <div class="info-item">
          <div class="info-icon">📞</div>
          <div>
            <h4>Phone</h4>
            <p>+1 (212) 555-0199</p>
          </div>
        </div>
        <div class="info-item">
          <div class="info-icon">💬</div>
          <div>
            <h4>WhatsApp</h4>
            <p>+1 (212) 555-0198</p>
          </div>
        </div>
        <div class="info-item">
          <div class="info-icon">⏰</div>
          <div>
            <h4>Hours</h4>
            <p>Mon–Fri: 9am–7pm<br>Sat: 9am–1pm</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<footer>
  <p>© 2026 Dermavita Clinic — This is a commercial demo site</p>
  <p style="margin-top:8px;font-size:12px;opacity:0.6">Dermavita is a demo project for sales prospecting</p>
</footer>

<script>
// Header scroll
window.addEventListener('scroll', () => {
  document.getElementById('header').classList.toggle('scrolled', window.scrollY > 50);
});

// Simular chat demo
let step = 0;
const messages = [
  {tipo:'ia', texto:'Great! I can help with: dermatology consultation, aesthetic medicine, laser treatment, or follow-up visit. Which interests you?'},
  {tipo:'cliente', texto:'I want to treat some spots on my face.'},
  {tipo:'ia', texto:'We have availability with Dr. Sofia:\n• Tomorrow at 2:30pm\n• Thursday at 10am\n• Friday at 11am\nWhich do you prefer?'},
  {tipo:'cliente', texto:'Thursday at 10am works great.'},
  {tipo:'ia', texto:'Perfect! ✔️ Appointment booked: Thursday, 10am, with Dr. Sofia. We sent confirmation via WhatsApp. Any questions?'},
  {tipo:'cliente', texto:'No thanks!'},
  {tipo:'ia', texto:'See you Thursday! 🌿 Take care of your skin.'},
];

const chatArea = document.getElementById('chat-demo');
const typingDots = document.getElementById('typing-demo');

function addMessage(tipo, texto) {
  const div = document.createElement('div');
  div.className = `message ${tipo}`;
  if (tipo === 'ia') {
    div.innerHTML = '<span class="label">DERMAVITA ASSISTANT</span>' + texto.replace(/\n/g,'<br>');
  } else {
    div.textContent = texto;
  }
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

// Começar chat automático após 2s
setTimeout(nextMessage, 2000);

// ── CALENDAR BOOKING SYSTEM ─────────────────────────────────────
let allSlots = {};
let weeks = [];
let currentWeek = 0;
let selectedDate = '';
let selectedTime = '';

const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const DAYS = ['Sun','Mon','Tue','Wed','Thu','Fri','Sat'];

function fmtDate(d) {
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
}

function formatDisplay(dateStr) {
  const d = new Date(dateStr + 'T12:00:00');
  return `${DAYS[d.getDay()]}, ${MONTHS[d.getMonth()]} ${d.getDate()}`;
}

async function loadSlots() {
  try {
    const r = await fetch('/api/slots');
    const data = await r.json();
    allSlots = data.dates || {};
    buildWeeks();
    renderCalendar();
  } catch(e) {
    console.error('Failed to load slots', e);
  }
}

function buildWeeks() {
  const dates = Object.keys(allSlots).sort();
  if (dates.length === 0) return;
  
  weeks = [];
  let i = 0;
  while (i < dates.length) {
    const week = dates.slice(i, i + 7);
    weeks.push(week);
    i += 7;
  }
  currentWeek = 0;
}

function renderCalendar() {
  if (weeks.length === 0) return;
  const week = weeks[currentWeek] || [];
  const cal = document.getElementById('calendar');
  const label = document.getElementById('weekLabel');
  
  // Header
  let html = '';
  DAYS.forEach(d => { html += `<div style="text-align:center;font-size:11px;color:#888;font-weight:600;padding:4px">${d}</div>`; });
  
  // Pad before first day
  const firstDate = new Date(week[0] + 'T12:00:00');
  const pad = firstDate.getDay();
  for (let p = 0; p < pad; p++) {
    html += '<div></div>';
  }
  
  week.forEach(dateStr => {
    const slots = (allSlots[dateStr] || []).length;
    const isSelected = dateStr === selectedDate;
    html += `
      <div onclick="selectDate('${dateStr}')" style="
        background:${isSelected ? '#1a6e5c' : slots > 0 ? '#e8f4f0' : '#f5f5f5'};
        color:${isSelected ? '#fff' : slots > 0 ? '#1a6e5c' : '#ccc'};
        border-radius:10px;padding:10px 6px;text-align:center;cursor:${slots > 0 ? 'pointer' : 'default'};
        transition:all 0.2s;font-size:14px;font-weight:${slots > 0 ? '600' : '400'};
        border:${isSelected ? '2px solid #14594a' : '2px solid transparent'};
      ">
        <div>${new Date(dateStr + 'T12:00:00').getDate()}</div>
        <div style="font-size:9px;font-weight:400;margin-top:2px;opacity:0.7">${slots} slots</div>
      </div>`;
  });
  
  cal.innerHTML = html;
  
  if (week.length > 0) {
    const first = formatDisplay(week[0]);
    const last = formatDisplay(week[week.length-1]);
    label.textContent = `${first} — ${last}`;
  }
  
  document.getElementById('prevWeek').disabled = currentWeek === 0;
  document.getElementById('nextWeek').disabled = currentWeek >= weeks.length - 1;
}

function selectDate(dateStr) {
  const slots = allSlots[dateStr];
  if (!slots || slots.length === 0) return;
  
  selectedDate = dateStr;
  renderCalendar();
  
  // Show time slots
  document.getElementById('bookingStep1').style.display = 'none';
  document.getElementById('bookingStep2').style.display = 'block';
  document.getElementById('selectedDateLabel').textContent = `Selected: ${formatDisplay(dateStr)}`;
  
  const container = document.getElementById('timeSlots');
  container.innerHTML = slots.map(time => `
    <div onclick="selectTime('${time}')" style="
      background:#e8f4f0;border-radius:8px;padding:12px 8px;text-align:center;
      cursor:pointer;font-size:14px;font-weight:600;color:#1a6e5c;
      border:2px solid transparent;transition:all 0.2s;
      hover:background:#d0ece2;
    ">${time}</div>
  `).join('');
}

function selectTime(time) {
  selectedTime = time;
  document.getElementById('bookingStep2').style.display = 'none';
  document.getElementById('bookingStep3').style.display = 'block';
  document.getElementById('selectedDateTimeLabel').textContent = 
    `📅 ${formatDisplay(selectedDate)} at ${selectedTime}`;
}

document.getElementById('backToCalendar').onclick = () => {
  document.getElementById('bookingStep2').style.display = 'none';
  document.getElementById('bookingStep1').style.display = 'block';
};

document.getElementById('backToTimes').onclick = () => {
  document.getElementById('bookingStep3').style.display = 'none';
  document.getElementById('bookingStep2').style.display = 'block';
};

document.getElementById('prevWeek').onclick = () => {
  if (currentWeek > 0) { currentWeek--; renderCalendar(); }
};

document.getElementById('nextWeek').onclick = () => {
  if (currentWeek < weeks.length - 1) { currentWeek++; renderCalendar(); }
};

document.getElementById('confirmBooking').onclick = async () => {
  const name = document.getElementById('bookName').value.trim();
  const email = document.getElementById('bookEmail').value.trim();
  const phone = document.getElementById('bookPhone').value.trim();
  const service = document.getElementById('bookService').value;
  const feedback = document.getElementById('formFeedback');
  
  if (!name || !email || !phone) {
    feedback.innerHTML = '<span style="color:#c9785c">❌ Please fill in all fields</span>';
    return;
  }
  
  const btn = document.getElementById('confirmBooking');
  btn.textContent = '⏳ Confirming...';
  btn.disabled = true;
  
  try {
    const r = await fetch('/api/booking', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({
        name, email, phone, service,
        date: selectedDate,
        time: selectedTime
      }),
    });
    const res = await r.json();
    
    if (res.ok) {
      document.getElementById('bookingStep3').style.display = 'none';
      document.getElementById('bookingStep4').style.display = 'block';
      document.getElementById('confirmationDetails').innerHTML = `
        <strong>${name}</strong><br>
        ${service}<br>
        ${formatDisplay(selectedDate)} at <strong>${selectedTime}</strong>
      `;
    } else {
      feedback.innerHTML = `<span style="color:#c9785c">❌ ${res.message}</span>`;
    }
  } catch(err) {
    feedback.innerHTML = '<span style="color:#c9785c">❌ Error. Please try again.</span>';
  }
  
  btn.textContent = '✅ Confirm Booking';
  btn.disabled = false;
};

document.getElementById('bookAnother').onclick = () => {
  document.getElementById('bookingStep4').style.display = 'none';
  selectedDate = '';
  selectedTime = '';
  document.getElementById('bookName').value = '';
  document.getElementById('bookEmail').value = '';
  document.getElementById('bookPhone').value = '';
  document.getElementById('formFeedback').innerHTML = '';
  document.getElementById('bookingStep1').style.display = 'block';
  renderCalendar();
};

// Load slots on page load
loadSlots();
</script>

<!-- ── Vapi Web Widget (botão flutuante) ─────────────────────────── -->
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
        idle:{
          color:"#1a6e5c", type:"pill",
          title:"Talk to us 🎤", subtitle:"Dermavita Assistant",
          icon:"https://unpkg.com/lucide-static@0.321.0/icons/phone.svg",
        },
        active:{
          color:"#c9785c", type:"pill",
          title:"Call in progress...", subtitle:"Click to end",
          icon:"https://unpkg.com/lucide-static@0.321.0/icons/phone-off.svg",
        },
      }
    });
  };
})(document,"script");
</script>

</body>
</html>
"""


# ── ROUTES ──────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index():
    return LANDING_PAGE


@app.get("/health")
async def health():
    slots = load_db()
    available = sum(1 for s in slots if s["status"] == "available")
    return {"status": "ok", "clinic": "Dermavita Demo", "available_slots": available}


@app.get("/api/slots")
async def get_slots():
    slots = load_db()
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
        return {"ok": False, "message": "Please fill in your name, date, and time."}

    slots = load_db()
    for s in slots:
        if (s["date"] == date_str and s["time"] == time_str 
            and s["status"] == "available"):
            s["status"] = "booked"
            s["client_name"] = name
            s["client_email"] = email
            s["client_phone"] = phone
            s["service"] = service
            s["booked_at"] = datetime.now().isoformat()
            save_db(slots)
            
            log.info(f"📅 BOOKED: {name} → {date_str} at {time_str} ({service})")
            return {
                "ok": True, 
                "message": f"✅ Confirmed! Your {service} appointment is booked for {date_str} at {time_str}.",
                "date": date_str,
                "time": time_str
            }
    
    return {"ok": False, "message": "Sorry, that slot is no longer available. Please choose another."}


@app.get("/api/admin/bookings")
async def admin_bookings(request: Request):
    """View all bookings (for demo / prospecting).
    
    Protected by ADMIN_PASSWORD env var or query param.
    Usage: https://site.onrender.com/api/admin/bookings?token=SEU_TOKEN
    """
    # Get token from query param or env var default
    env_token = os.environ.get("ADMIN_PASSWORD", "dermavita2026")
    token = request.query_params.get("token", "")
    
    if token != env_token:
        return JSONResponse(
            status_code=401,
            content={"error": "Unauthorized. Provide ?token=YOUR_TOKEN to access."}
        )
    
    slots = load_db()
    booked = [s for s in slots if s["status"] == "booked"]
    return {
        "total_bookings": len(booked),
        "bookings": sorted(booked, key=lambda x: x["booked_at"], reverse=True)[:50]
    }


@app.post("/webhook/vapi")
async def vapi_webhook(request: Request):
    """
    Vapi webhook — handles function calls from the voice AI.
    Connected to REAL calendar database.
    """
    data = await request.json()
    log.info(f"📞 Vapi event type: {data.get('type', 'unknown')}")

    # ── Handle tool/function calls from Vapi ───────────────
    if data.get("type") == "tool-calls" or "tool_calls" in data:
        calls = data.get("tool_calls", data.get("message", {}).get("tool_calls", []))
        if not calls:
            calls = data.get("tool_calls", [])
        
        results = []
        for call in calls if isinstance(calls, list) else [calls]:
            fn_name = call.get("function", {}).get("name", "") if isinstance(call, dict) else ""
            fn_args = call.get("function", {}).get("arguments", {})
            if isinstance(fn_args, str):
                try:
                    fn_args = json.loads(fn_args)
                except:
                    fn_args = {}
            
            call_id = call.get("id", "")

            if fn_name == "check_availability":
                slots = load_db()
                available = get_available_slots(slots)
                # Get next 3 days with availability
                today = date.today()
                next_days = []
                for d in range(14):
                    d_str = (today + timedelta(days=d)).isoformat()
                    if d_str in available and available[d_str]:
                        times = available[d_str]
                        # Format a nice response
                        from datetime import datetime as dt
                        day_name = dt.strptime(d_str, "%Y-%m-%d").strftime("%A")
                        next_days.append(f"{day_name} ({d_str}): {', '.join(times[:6])}")
                        if len(next_days) >= 3:
                            break
                
                result = "Here is the availability for the next few days:\n" + "\n".join(next_days)
                results.append({
                    "tool_call_id": call_id,
                    "output": result
                })

            elif fn_name == "book_appointment":
                date_str = fn_args.get("date", "")
                time_str = fn_args.get("time", "")
                name = fn_args.get("name", "")
                phone = fn_args.get("phone", "")
                service = fn_args.get("service", "Consultation")

                slots_db = load_db()
                booked = False
                for s in slots_db:
                    if (s["date"] == date_str and s["time"] == time_str 
                        and s["status"] == "available"):
                        s["status"] = "booked"
                        s["client_name"] = name
                        s["client_phone"] = phone
                        s["service"] = service
                        s["booked_at"] = datetime.now().isoformat()
                        save_db(slots_db)
                        booked = True
                        log.info(f"📞 Vapi BOOKED: {name} → {date_str} at {time_str}")
                        break

                if booked:
                    results.append({
                        "tool_call_id": call_id,
                        "output": f"Successfully booked {service} for {name} on {date_str} at {time_str}. Confirmation will be sent."
                    })
                else:
                    results.append({
                        "tool_call_id": call_id,
                        "output": "Sorry, that slot is no longer available. Please choose another time."
                    })
            else:
                results.append({
                    "tool_call_id": call_id,
                    "output": "I'm not sure how to help with that. How can I assist you?"
                })
        
        return {"results": results}

    # ── Handle other events (transcript, status, etc.) ─────
    # For simple message/transcript events, return a general response
    msg = data.get("message", {})
    content = ""
    if isinstance(msg, dict):
        content = msg.get("content", "")
    else:
        content = str(msg)
    
    transcript = str(data.get("transcript", ""))
    all_text = (content + " " + transcript).lower()

    if any(w in all_text for w in ["price", "cost", "how much", "how expensive"]):
        return {"response": "Our dermatology consultation is $185, aesthetic medicine starts at $250, laser treatments at $350, and follow-up visits at $125. Which service interests you?"}
    
    if any(w in all_text for w in ["hour", "schedule", "when", "time", "open"]):
        return {"response": "We're open Monday through Friday from 9am to 7pm, and Saturday from 9am to 1pm. We're closed on Sundays."}
    
    if any(w in all_text for w in ["address", "where", "location"]):
        return {"response": "We're located at 123 Medical Plaza, Suite 200, New York, NY 10001."}
    
    if any(w in all_text for w in ["thank", "thanks"]):
        return {"response": "You're very welcome! Is there anything else I can help you with?"}
    
    return {"response": "How can I help you? I can book appointments, check prices, answer questions, or give you our address and hours."}


@app.post("/api/vapi/assistant")
async def vapi_assistant_config():
    """
    Config Vapi can fetch to configure the voice assistant.
    """
    return {
        "name": "Dermavita Assistant",
        "greeting": "Hi! Welcome to Dermavita Clinic. I'm your virtual assistant. How can I help you today?",
        "voice": {
            "provider": "elevenlabs",
            "voice_id": "21m00Tcm4TlvDq8ikWAM",
        },
        "model": {
            "provider": "openai",
            "model": "gpt-4o-mini",
        },
        "functions": [
                    {
                        "name": "check_availability",
                        "description": "Check available appointment slots for a given date",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "date": {"type": "string", "description": "Requested date (YYYY-MM-DD)"}
                            }
                        }
                    },
                    {
                        "name": "book_appointment",
                        "description": "Book an appointment for the client",
                        "parameters": {
                            "type": "object",
                            "properties": {
                                "date": {"type": "string"},
                                "time": {"type": "string"},
                                "service": {"type": "string"},
                                "name": {"type": "string"},
                                "phone": {"type": "string"}
                            },
                            "required": ["date", "time", "name"]
                        }
                    }
                ]
    }


# ── START ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
