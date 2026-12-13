"""
Dermavita Clinic — Demo Site
─────────────────────────────
Demo site for commercial prospecting.
Landing page + Vapi webhook + booking simulation.

Deploy no Render:
  1. git push para GitHub
  2. Render → New Web Service → liga ao repo
  3. Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
"""

import os, json, logging
from datetime import datetime, timedelta
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("dermavita")

app = FastAPI(title="Dermavita Clinic", version="1.0.0")

# ── Simulated database (in-memory) ──────────────────────────────
SLOTS = []
HORARIOS = ["09:00","09:30","10:00","10:30","11:00","11:30",
            "14:00","14:30","15:00","15:30","16:00","16:30"]

def gerar_slots(dias=14):
    hoje = datetime.now()
    for d in range(dias):
        data = (hoje + timedelta(days=d)).strftime("%Y-%m-%d")
        for h in HORARIOS:
            SLOTS.append({"data": data, "hora": h, "status": "livre", "cliente": None})

gerar_slots()

SERVICOS = [
    {"nome": "Dermatology Consultation", "duracao": "30 min", "preco": "$185"},
    {"nome": "Aesthetic Medicine", "duracao": "45 min", "preco": "$250"},
    {"nome": "Laser Treatment", "duracao": "60 min", "preco": "$350"},
    {"nome": "Follow-up Visit", "duracao": "20 min", "preco": "$125"},
]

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
  .hero-content{grid-template-columns:1fr;gap:40px}
  .hero-text h1{font-size:36px}
  .about-grid{grid-template-columns:1fr}
  .contact-grid{grid-template-columns:1fr}
  .nav-links{display:none}
  .stats{grid-template-columns:repeat(3,1fr);gap:12px}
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
      <h2>Os Nossos Services</h2>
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
      <h2>How It Works a Marcação por Voz</h2>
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
      <h2>🎧 Assistente com AI Voice</h2>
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
        <form id="bookingForm">
          <div class="form-group">
            <label>Full Name</label>
            <input type="text" id="nome" placeholder="Your name" required>
          </div>
          <div class="form-group">
            <label>Email</label>
            <input type="email" id="email" placeholder="seu@email.com" required>
          </div>
          <div class="form-group">
            <label>Phone</label>
            <input type="tel" id="telefone" placeholder="+351 9XX XXX XXX" required>
          </div>
          <div class="form-group">
            <label>Service</label>
            <select id="servico">
              <option>Dermatology Consultation — $185</option>
              <option>Aesthetic Medicine — $250</option>
              <option>Laser Treatment — $350</option>
              <option>Follow-up Visit — $125</option>
            </select>
          </div>
          <div class="form-group">
            <label>Message (optional)</label>
            <textarea id="mensagem" placeholder="Time preference, questions..."></textarea>
          </div>
          <button type="submit" class="btn btn-primary" style="width:100%;justify-content:center">
            📅 Request Appointment
          </button>
        </form>
        <div id="formFeedback" style="margin-top:16px;font-size:14px"></div>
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

// Formulário
document.getElementById('bookingForm').addEventListener('submit', async(e) => {
  e.preventDefault();
  const btn = e.target.querySelector('button');
  btn.textContent = '⏳ Sending...';
  btn.disabled = true;

  const data = {
    nome: document.getElementById('nome').value,
    email: document.getElementById('email').value,
    telefone: document.getElementById('telefone').value,
    servico: document.getElementById('servico').value,
    mensagem: document.getElementById('mensagem').value,
  };

  try {
    const r = await fetch('/api/booking', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify(data),
    });
    const res = await r.json();
    document.getElementById('formFeedback').innerHTML =
      `<span style="color:#1a6e5c">✅ ${res.message}</span>`;
    e.target.reset();
  } catch(err) {
    document.getElementById('formFeedback').innerHTML =
      `<span style="color:#c9785c">❌ Error sending. Please try again.</span>`;
  }

  btn.textContent = '📅 Request Appointment';
  btn.disabled = false;
});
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
    return {"status": "ok", "clinica": "Dermavita Demo", "slots_livres": len([s for s in SLOTS if s["status"] == "livre"])}


@app.get("/api/slots")
async def get_slots():
    livres = [s for s in SLOTS if s["status"] == "livre"]
    # Agrupa por data
    from collections import defaultdict
    por_data = defaultdict(list)
    for s in livres[:50]:
        por_data[s["data"]].append(s["hora"])
    dias = [{"data": d, "horarios": h} for d, h in sorted(por_data.items())]
    return {"dias": dias, "total": len(livres)}


@app.post("/api/booking")
async def criar_reserva(request: Request):
    dados = await request.json()
    nome = dados.get("nome", "Cliente")
    servico = dados.get("servico", "Consulta")

    # Simula marcação — aloca primeiro slot livre
    for s in SLOTS:
        if s["status"] == "livre":
            s["status"] = "ocupado"
            s["cliente"] = nome
            log.info(f"📅 Marcação: {nome} → {s['data']} às {s['hora']} ({servico})")
            return {"ok": True, "message": f"Request received! We'll contact you shortly to confirm."}

    return {"ok": False, "message": "No slots available. Please try another day."}


@app.post("/webhook/vapi")
async def vapi_webhook(request: Request):
    """
    Endpoint Vapi calls during/after a voice call.
    """
    dados = await request.json()
    log.info(f"📞 Vapi event: {json.dumps(dados, indent=2)[:500]}")

    # If the client said something with "book", simulate response
    msg = dados.get("message", {}).get("content", "") if "message" in dados else ""
    transcript = str(dados.get("transcript", dados))

    if "book" in transcript.lower() or "book" in msg.lower():
        return {"response": "Sure! I have availability tomorrow at 10am, 2pm or 4pm. Which time works best?"}

    if "thank" in transcript.lower() or "thank" in transcript.lower():
        return {"response": "You're welcome! We sent the confirmation via WhatsApp. See you soon! 🌿"}

    return {"response": "How can I help? I can book appointments, check prices, or answer questions about treatments."}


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
                "name": "verificar_disponibilidade",
                "description": "Verifica horários disponíveis para marcação",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "data": {"type": "string", "description": "Data pretendida (YYYY-MM-DD)"}
                    }
                }
            },
            {
                "name": "book_consulta",
                "description": "Marca uma consulta para o cliente",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "data": {"type": "string"},
                        "hora": {"type": "string"},
                        "servico": {"type": "string"},
                        "nome": {"type": "string"},
                        "telefone": {"type": "string"},
                    },
                    "required": ["data", "hora", "nome"]
                }
            }
        ]
    }


# ── START ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
