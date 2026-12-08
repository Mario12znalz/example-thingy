"""
Clínica Dermavita — Demo Site
─────────────────────────────
Site de exemplo para prospecção comercial.
Serve landing page + webhook Vapi + simula agendamento.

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

app = FastAPI(title="Clínica Dermavita", version="1.0.0")

# ── Base de dados simulada (em memória) ──────────────────────────────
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
    {"nome": "Consulta Dermatologia", "duracao": "30 min", "preco": "€85"},
    {"nome": "Medicina Estética", "duracao": "45 min", "preco": "€120"},
    {"nome": "Tratamento Laser", "duracao": "60 min", "preco": "€150"},
    {"nome": "Consulta de Acompanhamento", "duracao": "20 min", "preco": "€55"},
]

# ── PÁGINA PRINCIPAL ───────────────────────────────────────────────────

LANDING_PAGE = r"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Clínica Dermavita — Dermatologia & Medicina Estética</title>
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
      <li><a href="#servicos">Serviços</a></li>
      <li><a href="#sobre">Sobre</a></li>
      <li><a href="#como-funciona">Como Funciona</a></li>
      <li><a href="#voice">Voz AI</a></li>
      <li><a href="#contactos">Contactos</a></li>
      <li><a href="#contactos" class="btn-nav">Marcar Consulta</a></li>
    </ul>
  </nav>
</header>

<!-- ─── HERO ─── -->
<section class="hero">
  <div class="hero-content">
    <div class="hero-text">
      <h1>A sua pele merece <span>cuidado inteligente</span></h1>
      <p>Na Dermavita, combinamos dermatologia de excelência com tecnologia de voz AI para tornar as marcações mais rápidas e humanas.</p>
      <div class="hero-buttons">
        <a href="#contactos" class="btn btn-primary">📅 Marcar Consulta</a>
        <a href="#voice" class="btn btn-secondary">🎧 Ouvir Assistente</a>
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
                <p>Assistente Virtual</p>
              </div>
              <div class="status"></div>
            </div>
            <div class="chat-area" id="chat-demo">
              <div class="message ia">
                <span class="label">ASSISTENTE DERMAVITA</span>
                Olá! 🌿 Sou a assistente virtual da Dermavita. Como posso ajudar? Quer marcar uma consulta?
              </div>
              <div class="message cliente">
                Gostaria de marcar dermatologia para esta semana.
              </div>
              <div class="message ia">
                <span class="label">ASSISTENTE DERMAVITA</span>
                Claro! Temos disponibilidade amanhã às 10h, 11h30 e 14h. Ou quarta às 9h, 15h e 16h30. Qual prefere?
              </div>
              <div class="typing-dots" id="typing-demo" style="display:none">
                <span></span><span></span><span></span>
              </div>
            </div>
            <div class="chat-input">
              <input type="text" placeholder="Escreva ou fale..." disabled>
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
      <h2>Os Nossos Serviços</h2>
      <p>Cuidados especializados para cada tipo de pele, com tecnologia de ponta e atendimento personalizado.</p>
    </div>
    <div class="services-grid">
      <div class="service-card">
        <div class="service-icon">🔬</div>
        <h3>Consulta Dermatologia</h3>
        <p>Diagnóstico e tratamento de doenças da pele, cabelo e unhas com especialistas dedicados.</p>
        <div class="price">€85</div>
      </div>
      <div class="service-card">
        <div class="service-icon">✨</div>
        <h3>Medicina Estética</h3>
        <p>Procedimentos minimamente invasivos para rejuvenescimento facial e corporal personalizados.</p>
        <div class="price">€120</div>
      </div>
      <div class="service-card">
        <div class="service-icon">💡</div>
        <h3>Tratamento Laser</h3>
        <p>Remoção de lesões, revitalização da pele e depilação a laser com equipamentos de última geração.</p>
        <div class="price">€150</div>
      </div>
      <div class="service-card">
        <div class="service-icon">📋</div>
        <h3>Acompanhamento</h3>
        <p>Consultas de seguimento personalizadas para garantir os melhores resultados do seu tratamento.</p>
        <div class="price">€55</div>
      </div>
    </div>
  </div>
</section>

<!-- ─── SOBRE ─── -->
<section class="section" id="sobre">
  <div class="section-inner">
    <div class="about-grid">
      <div class="about-text">
        <h3>Excelência em cuidados de pele desde 2018</h3>
        <p>A Clínica Dermavita nasceu da paixão pela dermatologia e do desejo de oferecer um atendimento mais humano, acessível e eficiente.</p>
        <p>A nossa equipa é composta por médicos especialistas que aliam experiência clínica às tecnologias mais avançadas — incluindo inteligência artificial para agilizar o agendamento e o acompanhamento de pacientes.</p>
        <div class="stats">
          <div class="stat">
            <div class="stat-value">5000+</div>
            <div class="stat-label">Pacientes</div>
          </div>
          <div class="stat">
            <div class="stat-value">98%</div>
            <div class="stat-label">Satisfação</div>
          </div>
          <div class="stat">
            <div class="stat-value">12</div>
            <div class="stat-label">Especialistas</div>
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
      <h2>Como Funciona a Marcação por Voz</h2>
      <p>Da chamada à confirmação em segundos. Sem esperas, sem formulários.</p>
    </div>
    <div class="steps">
      <div class="step">
        <div class="step-number">1</div>
        <h3>📞 Liga ou Fala</h3>
        <p>Ligue para a clínica ou clique no botão de voz no site. A nossa assistente AI atende.</p>
      </div>
      <div class="step">
        <div class="step-number">2</div>
        <h3>🗣️ Diz o que precisa</h3>
        <p>"Quero marcar dermatologia para quarta de manhã." Natural, como se falasse com a recepcionista.</p>
      </div>
      <div class="step">
        <div class="step-number">3</div>
        <h3>✅ Confirmação</h3>
        <p>A assistente verifica a disponibilidade, marca e envia confirmação por SMS/WhatsApp.</p>
      </div>
    </div>
  </div>
</section>

<!-- ─── VOICE AI ─── -->
<section class="section" id="voice">
  <div class="section-inner">
    <div class="section-title">
      <h2>🎧 Assistente com Voz AI</h2>
      <p>A nossa recepcionista virtual está disponível 24/7 para marcar consultas, esclarecer dúvidas e agilizar o seu atendimento.</p>
    </div>
    <div class="voice-cards">
      <div class="voice-card">
        <h3>📱 Marcação Instantânea</h3>
        <p>Sem espera em linha. A assistente vê os horários livres e marca na hora.</p>
      </div>
      <div class="voice-card">
        <h3>🌍 Disponível 24/7</h3>
        <p>Marque consultas a qualquer hora, incluindo fins de semana e feriados.</p>
      </div>
      <div class="voice-card">
        <h3>💬 WhatsApp Integrado</h3>
        <p>Receba confirmações, lembretes e acompanhamento pelo WhatsApp automaticamente.</p>
      </div>
      <div class="voice-card">
        <h3>📊 Agenda Sincronizada</h3>
        <p>Integração com Google Calendar, Calendly ou SimplyBook — a clínica não precisa mudar o sistema.</p>
      </div>
    </div>
  </div>
</section>

<!-- ─── CONTACTOS / BOOKING ─── -->
<section class="section" id="contactos">
  <div class="section-inner">
    <div class="section-title">
      <h2>Marque a Sua Consulta</h2>
      <p>Preencha o formulário ou ligue-nos. Ou experimente a nossa assistente virtual — o botão de voz está no canto inferior direito.</p>
    </div>
    <div class="contact-grid">
      <div class="contact-form">
        <form id="bookingForm">
          <div class="form-group">
            <label>Nome Completo</label>
            <input type="text" id="nome" placeholder="O seu nome" required>
          </div>
          <div class="form-group">
            <label>Email</label>
            <input type="email" id="email" placeholder="seu@email.com" required>
          </div>
          <div class="form-group">
            <label>Telefone</label>
            <input type="tel" id="telefone" placeholder="+351 9XX XXX XXX" required>
          </div>
          <div class="form-group">
            <label>Serviço</label>
            <select id="servico">
              <option>Consulta Dermatologia — €85</option>
              <option>Medicina Estética — €120</option>
              <option>Tratamento Laser — €150</option>
              <option>Acompanhamento — €55</option>
            </select>
          </div>
          <div class="form-group">
            <label>Mensagem (opcional)</label>
            <textarea id="mensagem" placeholder="Preferência de horário, dúvidas..."></textarea>
          </div>
          <button type="submit" class="btn btn-primary" style="width:100%;justify-content:center">
            📅 Pedir Marcação
          </button>
        </form>
        <div id="formFeedback" style="margin-top:16px;font-size:14px"></div>
      </div>
      <div class="contact-info">
        <h3>Informações</h3>
        <div class="info-item">
          <div class="info-icon">📍</div>
          <div>
            <h4>Morada</h4>
            <p>Av. da Liberdade, 200<br>1250-147 Lisboa</p>
          </div>
        </div>
        <div class="info-item">
          <div class="info-icon">📞</div>
          <div>
            <h4>Telefone</h4>
            <p>+351 210 000 000</p>
          </div>
        </div>
        <div class="info-item">
          <div class="info-icon">💬</div>
          <div>
            <h4>WhatsApp</h4>
            <p>+351 910 000 000</p>
          </div>
        </div>
        <div class="info-item">
          <div class="info-icon">⏰</div>
          <div>
            <h4>Horário</h4>
            <p>Seg–Sex: 09h–19h<br>Sáb: 09h–13h</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<footer>
  <p>© 2026 Clínica Dermavita — Este é um site de demonstração comercial</p>
  <p style="margin-top:8px;font-size:12px;opacity:0.6">Dermavita é um projeto demo para prospecção de vendas</p>
</footer>

<script>
// Header scroll
window.addEventListener('scroll', () => {
  document.getElementById('header').classList.toggle('scrolled', window.scrollY > 50);
});

// Simular chat demo
let step = 0;
const messages = [
  {tipo:'ia', texto:'Ótimo! Posso ajudar com: consulta dermatologia, medicina estética, tratamento laser ou acompanhamento. Qual o seu interesse?'},
  {tipo:'cliente', texto:'Quero tratar umas manchas no rosto.'},
  {tipo:'ia', texto:'Temos disponibilidade com a Dra. Sofia:\n• Amanhã às 14h30\n• Quinta às 10h\n• Sexta às 11h\nQual prefere?'},
  {tipo:'cliente', texto:'Quinta às 10h está ótimo.'},
  {tipo:'ia', texto:'Perfeito! ✔️ Consulta marcada: Quinta, 10h, com Dra. Sofia. Enviámos confirmação por WhatsApp. Alguma dúvida?'},
  {tipo:'cliente', texto:'Não, obrigado!'},
  {tipo:'ia', texto:'Até quinta! 🌿 Cuide da sua pele.'},
];

const chatArea = document.getElementById('chat-demo');
const typingDots = document.getElementById('typing-demo');

function addMessage(tipo, texto) {
  const div = document.createElement('div');
  div.className = `message ${tipo}`;
  if (tipo === 'ia') {
    div.innerHTML = '<span class="label">ASSISTENTE DERMAVITA</span>' + texto.replace(/\n/g,'<br>');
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
  btn.textContent = '⏳ A enviar...';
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
      `<span style="color:#c9785c">❌ Erro ao enviar. Tente novamente.</span>`;
  }

  btn.textContent = '📅 Pedir Marcação';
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
          title:"Fale connosco 🎤", subtitle:"Assistente Dermavita",
          icon:"https://unpkg.com/lucide-static@0.321.0/icons/phone.svg",
        },
        active:{
          color:"#c9785c", type:"pill",
          title:"Chamada em curso...", subtitle:"Clique para terminar",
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


# ── ROTAS ──────────────────────────────────────────────────────────────────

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
            return {"ok": True, "message": f"Pedido recebido! Entraremos em contacto em breve para confirmar."}

    return {"ok": False, "message": "Sem vagas disponíveis. Tente outro dia."}


@app.post("/webhook/vapi")
async def vapi_webhook(request: Request):
    """
    Endpoint que o Vapi chama durante/ após chamada de voz.
    """
    dados = await request.json()
    log.info(f"📞 Vapi event: {json.dumps(dados, indent=2)[:500]}")

    # Se o cliente disse algo com "marcar", simulamos resposta
    msg = dados.get("message", {}).get("content", "") if "message" in dados else ""
    transcript = str(dados.get("transcript", dados))

    if "marcar" in transcript.lower() or "marcar" in msg.lower():
        return {"response": "Claro! Tenho disponibilidade amanhã às 10h, 14h ou 16h. Que horário prefere?"}

    if "obrigado" in transcript.lower() or "obrigada" in transcript.lower():
        return {"response": "De nada! Enviámos a confirmação por WhatsApp. Até breve! 🌿"}

    return {"response": "Como posso ajudar? Pode marcar consulta, saber preços ou tirar dúvidas sobre tratamentos."}


@app.post("/api/vapi/assistant")
async def vapi_assistant_config():
    """
    Config que o Vapi pode buscar para configurar o assistente de voz.
    """
    return {
        "name": "Assistente Dermavita",
        "greeting": "Olá! Bem-vindo à Clínica Dermavita. Sou a assistente virtual. Como posso ajudar?",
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
                "name": "marcar_consulta",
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
