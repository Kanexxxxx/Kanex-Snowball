#!/usr/bin/env python3
"""Gera o conjunto de banners e cards SVG animados (Aurora Glacial) em assets/brand/."""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "brand"


def write_svg(name: str, content: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(content.strip() + "\n", encoding="utf-8")


def hero_desktop() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="304" viewBox="0 0 1120 304" role="img" aria-label="Kanex Snowball — De uma ideia solta a um projeto real">
  <title>Kanex Snowball — Ecossistema Vivo de Inteligência Criativa e Engenharia</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#071324"/>
      <stop offset="55%" stop-color="#0c1f36"/>
      <stop offset="100%" stop-color="#06101d"/>
    </linearGradient>
    <radialGradient id="aurora1" cx="18%" cy="12%" r="55%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="aurora2" cx="84%" cy="52%" r="42%">
      <stop offset="0%" stop-color="#34d399" stop-opacity="0.20"/>
      <stop offset="55%" stop-color="#22d3ee" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#22d3ee" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="borderGlow" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#a5f3fc" stop-opacity="0.52"/>
      <stop offset="50%" stop-color="#38bdf8" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#34d399" stop-opacity="0.40"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0.4">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="48%" stop-color="#a5f3fc" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="#7dd3fc" fill-opacity="0.14"/>
    </pattern>
    <clipPath id="clipHero">
      <rect width="1120" height="304" rx="24"/>
    </clipPath>
  </defs>
  <style>
    .sweep { animation: sweep 7.5s cubic-bezier(0.23,1,0.32,1) infinite; }
    .orbit1 { transform-origin: 912px 152px; animation: spinSlow 28s linear infinite; }
    .orbit2 { transform-origin: 912px 152px; animation: spinRev 38s linear infinite; }
    .pulse { animation: pulseCore 3.6s ease-in-out infinite; }
    @keyframes sweep { 0% { transform: translateX(-420px); } 55%, 100% { transform: translateX(1320px); } }
    @keyframes spinSlow { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
    @keyframes spinRev { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
    @keyframes pulseCore { 0%, 100% { opacity: 0.92; } 50% { opacity: 0.52; } }
    @media (prefers-reduced-motion: reduce) {
      .sweep, .orbit1, .orbit2, .pulse { animation: none !important; }
    }
  </style>
  <g clip-path="url(#clipHero)">
    <rect width="1120" height="304" fill="url(#bg)"/>
    <rect width="1120" height="304" fill="url(#dots)"/>
    <rect width="1120" height="304" fill="url(#aurora1)"/>
    <rect width="1120" height="304" fill="url(#aurora2)"/>
    <rect class="sweep" x="-260" y="-40" width="260" height="400" fill="url(#shine)" transform="skewX(-18)"/>

    <!-- Núcleo Orbital Snowball -->
    <g aria-hidden="true">
      <circle cx="912" cy="152" r="112" fill="none" stroke="#38bdf8" stroke-opacity="0.18" stroke-width="1.2"/>
      <circle cx="912" cy="152" r="76" fill="none" stroke="#a5f3fc" stroke-opacity="0.28" stroke-width="1.2" stroke-dasharray="4 7"/>
      <g class="orbit1">
        <line x1="912" y1="152" x2="988" y2="152" stroke="#38bdf8" stroke-opacity="0.34" stroke-width="1.2"/>
        <line x1="912" y1="152" x2="874" y2="86" stroke="#38bdf8" stroke-opacity="0.34" stroke-width="1.2"/>
        <line x1="912" y1="152" x2="874" y2="218" stroke="#38bdf8" stroke-opacity="0.34" stroke-width="1.2"/>
        <circle cx="988" cy="152" r="7.5" fill="#a5f3fc"/>
        <circle cx="874" cy="86" r="6.5" fill="#38bdf8"/>
        <circle cx="874" cy="218" r="6.5" fill="#34d399"/>
      </g>
      <g class="orbit2">
        <circle cx="1024" cy="152" r="5" fill="#818cf8"/>
        <circle cx="800" cy="152" r="5.5" fill="#fbbf24"/>
        <circle cx="912" cy="40" r="5" fill="#34d399"/>
        <circle cx="912" cy="264" r="5" fill="#a5f3fc"/>
      </g>
      <circle class="pulse" cx="912" cy="152" r="40" fill="#38bdf8" fill-opacity="0.22"/>
      <circle cx="912" cy="152" r="24" fill="#38bdf8"/>
      <text x="912" y="156" text-anchor="middle" fill="#04101c" font-family="Segoe UI, Inter, system-ui, sans-serif" font-size="11" font-weight="800" letter-spacing="0.8">IDEIA</text>
    </g>

    <!-- Tipografia e Pill -->
    <g font-family="Segoe UI, Inter, system-ui, sans-serif">
      <rect x="46" y="42" width="374" height="30" rx="15" fill="#0f2742" stroke="#38bdf8" stroke-opacity="0.45"/>
      <circle cx="66" cy="57" r="4.5" fill="#34d399"/>
      <text x="80" y="61" fill="#a5f3fc" font-size="11.5" font-weight="700" letter-spacing="1.6">ECOSSISTEMA ABERTO · MULTI-IA · SEM LOCK-IN</text>

      <text x="46" y="144" fill="#f0f9ff" font-size="66" font-weight="800" letter-spacing="-1.6">Kanex Snowball</text>
      <text x="48" y="184" fill="#b7d7ec" font-size="19" font-weight="500">De uma ideia solta a um projeto real, com direção, especialistas e qualidade.</text>

      <rect x="46" y="216" width="600" height="44" rx="12" fill="#091a2e" fill-opacity="0.85" stroke="#38bdf8" stroke-opacity="0.28"/>
      <rect x="46" y="216" width="4" height="44" rx="2" fill="#38bdf8"/>
      <text x="64" y="243" fill="#e2f3ff" font-size="14.5" font-weight="600">“Criado por um. Aprimorado por muitos. Construído para todos.”</text>
    </g>
  </g>
  <rect x="1" y="1" width="1118" height="302" rx="23" fill="none" stroke="url(#borderGlow)" stroke-width="1.5"/>
</svg>"""


def hero_mobile() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="640" height="280" viewBox="0 0 640 280" role="img" aria-label="Kanex Snowball Mobile">
  <title>Kanex Snowball</title>
  <defs>
    <linearGradient id="bgM" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#071324"/>
      <stop offset="100%" stop-color="#0d223b"/>
    </linearGradient>
    <radialGradient id="glowM" cx="80%" cy="20%" r="55%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="640" height="280" rx="22" fill="url(#bgM)" stroke="#38bdf8" stroke-opacity="0.38" stroke-width="1.5"/>
  <rect width="640" height="280" rx="22" fill="url(#glowM)"/>
  <g font-family="Segoe UI, Inter, system-ui, sans-serif">
    <rect x="28" y="28" width="290" height="28" rx="14" fill="#0f2742" stroke="#38bdf8" stroke-opacity="0.45"/>
    <circle cx="46" cy="42" r="4" fill="#34d399"/>
    <text x="58" y="46" fill="#a5f3fc" font-size="11" font-weight="700" letter-spacing="1.2">ECOSSISTEMA ABERTO · MULTI-IA</text>
    <text x="28" y="122" fill="#f0f9ff" font-size="48" font-weight="800" letter-spacing="-1">Kanex Snowball</text>
    <text x="28" y="160" fill="#b7d7ec" font-size="16">De uma ideia solta a um projeto real.</text>
    <text x="28" y="186" fill="#93b4cc" font-size="14">105 skills · 40 especialistas · 14 modelos IA · CLI universal</text>
    <rect x="28" y="212" width="584" height="38" rx="10" fill="#091a2e" stroke="#38bdf8" stroke-opacity="0.28"/>
    <text x="44" y="236" fill="#e2f3ff" font-size="13" font-weight="600">“Criado por um. Aprimorado por muitos. Construído para todos.”</text>
  </g>
</svg>"""


def nav_pill(label: str, accent: str, delay: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="196" height="44" viewBox="0 0 196 44" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1c30"/>
      <stop offset="100%" stop-color="#102944"/>
    </linearGradient>
    <linearGradient id="sh" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="c"><rect width="196" height="44" rx="12"/></clipPath>
  </defs>
  <style>
    .s {{ animation: sw 6.5s cubic-bezier(0.23,1,0.32,1) {delay} infinite; }}
    @keyframes sw {{ 0% {{ transform: translateX(-110px); }} 55%, 100% {{ transform: translateX(260px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .s {{ animation: none !important; }} }}
  </style>
  <g clip-path="url(#c)">
    <rect width="196" height="44" rx="12" fill="url(#g)"/>
    <rect class="s" x="-70" y="0" width="70" height="44" fill="url(#sh)" transform="skewX(-18)"/>
    <circle cx="24" cy="22" r="4.5" fill="{accent}"/>
    <text x="38" y="26.5" fill="#eaf6ff" font-family="Segoe UI, Inter, system-ui, sans-serif" font-size="13.5" font-weight="700">{escape(label)}</text>
    <text x="174" y="26.5" fill="{accent}" font-family="Segoe UI, sans-serif" font-size="14" font-weight="700">→</text>
  </g>
  <rect x="0.75" y="0.75" width="194.5" height="42.5" rx="11.25" fill="none" stroke="{accent}" stroke-opacity="0.42" stroke-width="1.2"/>
</svg>"""


def flow_card(step: str, title: str, line1: str, line2: str, accent: str, delay: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="272" height="148" viewBox="0 0 272 148" role="img" aria-label="{escape(title)}">
  <title>{escape(step)} — {escape(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#091728"/>
      <stop offset="100%" stop-color="#0f253e"/>
    </linearGradient>
    <linearGradient id="sh" x1="0" y1="0" x2="1" y2="0.3">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="cp"><rect width="272" height="148" rx="18"/></clipPath>
  </defs>
  <style>
    .sw {{ animation: sw 7.2s cubic-bezier(0.23,1,0.32,1) {delay} infinite; }}
    @keyframes sw {{ 0% {{ transform: translateX(-160px); }} 55%, 100% {{ transform: translateX(360px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .sw {{ animation: none !important; }} }}
  </style>
  <g clip-path="url(#cp)">
    <rect width="272" height="148" fill="url(#bg)"/>
    <rect x="0" y="0" width="272" height="3.5" fill="{accent}"/>
    <rect class="sw" x="-110" y="0" width="110" height="160" fill="url(#sh)" transform="skewX(-16)"/>
    <g font-family="Segoe UI, Inter, system-ui, sans-serif">
      <rect x="18" y="18" width="84" height="22" rx="11" fill="{accent}" fill-opacity="0.14" stroke="{accent}" stroke-opacity="0.45"/>
      <text x="60" y="32.5" text-anchor="middle" fill="{accent}" font-size="10.5" font-weight="800" letter-spacing="0.8">{escape(step)}</text>
      <text x="18" y="72" fill="#f0f9ff" font-size="20" font-weight="800">{escape(title)}</text>
      <text x="18" y="100" fill="#a8c8df" font-size="12.5">{escape(line1)}</text>
      <text x="18" y="120" fill="#a8c8df" font-size="12.5">{escape(line2)}</text>
    </g>
  </g>
  <rect x="0.75" y="0.75" width="270.5" height="146.5" rx="17.25" fill="none" stroke="{accent}" stroke-opacity="0.34" stroke-width="1.2"/>
</svg>"""


def capability_card(
    tag: str, title: str, line1: str, line2: str, pill: str, accent: str, delay: str
) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="416" height="168" viewBox="0 0 416 168" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#081525"/>
      <stop offset="60%" stop-color="#0d223a"/>
      <stop offset="100%" stop-color="#071220"/>
    </linearGradient>
    <radialGradient id="orb" cx="88%" cy="18%" r="48%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sh" x1="0" y1="0" x2="1" y2="0.35">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dt" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="1.5" cy="1.5" r="0.9" fill="#93c5fd" fill-opacity="0.14"/>
    </pattern>
    <clipPath id="cp"><rect width="416" height="168" rx="22"/></clipPath>
  </defs>
  <style>
    .sw {{ animation: sw 7.6s cubic-bezier(0.23,1,0.32,1) {delay} infinite; }}
    .dot {{ animation: bk 3.2s ease-in-out {delay} infinite; }}
    @keyframes sw {{ 0% {{ transform: translateX(-200px); }} 55%, 100% {{ transform: translateX(540px); }} }}
    @keyframes bk {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.4; }} }}
    @media (prefers-reduced-motion: reduce) {{ .sw, .dot {{ animation: none !important; }} }}
  </style>
  <g clip-path="url(#cp)">
    <rect width="416" height="168" fill="url(#bg)"/>
    <rect width="416" height="168" fill="url(#dt)"/>
    <rect width="416" height="168" fill="url(#orb)"/>
    <rect class="sw" x="-140" y="0" width="140" height="190" fill="url(#sh)" transform="skewX(-18)"/>
    <path d="M22 1.2 H394" stroke="{accent}" stroke-opacity="0.55" stroke-width="1.4"/>
    <g font-family="Segoe UI, Inter, system-ui, sans-serif">
      <circle class="dot" cx="28" cy="30" r="4.5" fill="{accent}"/>
      <text x="41" y="34" fill="{accent}" font-size="11.5" font-weight="800" letter-spacing="1.4">{escape(tag)}</text>
      <text x="24" y="72" fill="#f0f9ff" font-size="22" font-weight="800" letter-spacing="-0.3">{escape(title)}</text>
      <text x="24" y="100" fill="#b4d2e8" font-size="13.5">{escape(line1)}</text>
      <text x="24" y="120" fill="#b4d2e8" font-size="13.5">{escape(line2)}</text>
      <rect x="24" y="132" width="368" height="24" rx="8" fill="#040d18" fill-opacity="0.72" stroke="{accent}" stroke-opacity="0.26"/>
      <text x="34" y="148" fill="#cdefff" font-family="Consolas, JetBrains Mono, monospace" font-size="11.5">{escape(pill)}</text>
    </g>
  </g>
  <rect x="0.75" y="0.75" width="414.5" height="166.5" rx="21.25" fill="none" stroke="{accent}" stroke-opacity="0.36" stroke-width="1.3"/>
</svg>"""


def section_banner(kicker: str, title: str, subtitle: str, accent: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="196" viewBox="0 0 1120 196" role="img" aria-label="{escape(title)}">
  <title>{escape(title)} — Kanex Snowball</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#071324"/>
      <stop offset="60%" stop-color="#0d2138"/>
      <stop offset="100%" stop-color="#06101c"/>
    </linearGradient>
    <radialGradient id="glow" cx="86%" cy="35%" r="44%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sh" x1="0" y1="0" x2="1" y2="0.3">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/>
      <stop offset="50%" stop-color="{accent}" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dt" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.9" fill="#93c5fd" fill-opacity="0.14"/>
    </pattern>
    <clipPath id="cp"><rect width="1120" height="196" rx="22"/></clipPath>
  </defs>
  <style>
    .sw {{ animation: sw 8s cubic-bezier(0.23,1,0.32,1) infinite; }}
    @keyframes sw {{ 0% {{ transform: translateX(-320px); }} 55%, 100% {{ transform: translateX(1320px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .sw {{ animation: none !important; }} }}
  </style>
  <g clip-path="url(#cp)">
    <rect width="1120" height="196" fill="url(#bg)"/>
    <rect width="1120" height="196" fill="url(#dt)"/>
    <rect width="1120" height="196" fill="url(#glow)"/>
    <rect class="sw" x="-220" y="0" width="220" height="220" fill="url(#sh)" transform="skewX(-18)"/>
    <g aria-hidden="true" opacity="0.72">
      <circle cx="965" cy="98" r="68" fill="none" stroke="{accent}" stroke-opacity="0.28" stroke-width="1.2"/>
      <circle cx="965" cy="98" r="42" fill="none" stroke="{accent}" stroke-opacity="0.42" stroke-width="1.2" stroke-dasharray="4 6"/>
      <circle cx="965" cy="98" r="14" fill="{accent}"/>
      <circle cx="1007" cy="98" r="4.5" fill="#eaf6ff"/>
      <circle cx="935" cy="54" r="4.5" fill="#a5f3fc"/>
      <circle cx="935" cy="142" r="4.5" fill="#34d399"/>
    </g>
    <g font-family="Segoe UI, Inter, system-ui, sans-serif">
      <circle cx="52" cy="48" r="4.5" fill="{accent}"/>
      <text x="66" y="52" fill="{accent}" font-size="12" font-weight="800" letter-spacing="1.8">{escape(kicker)}</text>
      <text x="46" y="110" fill="#f0f9ff" font-size="44" font-weight="800" letter-spacing="-1">{escape(title)}</text>
      <text x="48" y="148" fill="#b4d2e8" font-size="16.5">{escape(subtitle)}</text>
    </g>
  </g>
  <rect x="0.8" y="0.8" width="1118.4" height="194.4" rx="21.2" fill="none" stroke="{accent}" stroke-opacity="0.38" stroke-width="1.4"/>
</svg>"""


def founder_logo_slot() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96" role="img" aria-label="Slot reservado para a logo oficial aprovada pelo fundador do Kanex Snowball">
  <title>Kanex Snowball — Slot Oficial da Logo do Fundador</title>
  <defs>
    <linearGradient id="lg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1f36"/>
      <stop offset="100%" stop-color="#071324"/>
    </linearGradient>
  </defs>
  <rect x="2" y="2" width="92" height="92" rx="22" fill="url(#lg)" stroke="#38bdf8" stroke-opacity="0.55" stroke-width="2"/>
  <circle cx="48" cy="48" r="28" fill="none" stroke="#a5f3fc" stroke-opacity="0.38" stroke-width="1.4" stroke-dasharray="4 5"/>
  <path d="M48 22 V74 M25.5 35 L70.5 61 M70.5 35 L25.5 61" stroke="#38bdf8" stroke-width="2.4" stroke-linecap="round"/>
  <circle cx="48" cy="48" r="9.5" fill="#38bdf8"/>
  <circle cx="48" cy="48" r="4.5" fill="#04101c"/>
</svg>"""


def main() -> None:
    write_svg("hero.svg", hero_desktop())
    write_svg("hero-mobile.svg", hero_mobile())
    write_svg("logo-fundador-slot.svg", founder_logo_slot())
    write_svg("guia.svg", section_banner("PRIMEIRA SESSÃO", "Guia de Início Rápido", "Comece no celular, no chat ou pela CLI universal sem depender de Python.", "#38bdf8"))
    write_svg("seguranca.svg", section_banner("DEFESA EM CAMADAS", "Segurança e Governança Real", "Verificação por hash, assinaturas SSH, scanner estático e quarentena de contribuições.", "#fbbf24"))
    write_svg("licencas.svg", section_banner("TRANSPARÊNCIA LEGAL", "Licenças e Atribuições", "Licença MIT vigente separada com clareza de termos de terceiros e rascunhos futuros.", "#34d399"))
    write_svg("comunidade.svg", section_banner("ECOSSISTEMA ABERTO", "Comunidade e Contribuições", "Aberto para criadores e desenvolvedores com revisão transparente e zero paywall.", "#818cf8"))

    write_svg("nav-comecar.svg", nav_pill("Começar Agora", "#38bdf8", "0s"))
    write_svg("nav-biblioteca.svg", nav_pill("105 Skills & IA", "#34d399", "0.9s"))
    write_svg("nav-portal.svg", nav_pill("Portal Interativo", "#818cf8", "1.8s"))
    write_svg("nav-contribuir.svg", nav_pill("Contribuir", "#fbbf24", "2.7s"))

    write_svg(
        "card-entender.svg",
        flow_card(
            "ETAPA 01",
            "Entender",
            "Descreva sua ideia no chat ou",
            "celular — mesmo sem pasta criada.",
            "#38bdf8",
            "0s",
        ),
    )
    write_svg(
        "card-construir.svg",
        flow_card(
            "ETAPA 02",
            "Construir",
            "Carrega só as skills e modelos",
            "necessários (-81,4% contexto).",
            "#818cf8",
            "1.2s",
        ),
    )
    write_svg(
        "card-evoluir.svg",
        flow_card(
            "ETAPA 03",
            "Verificar & Evoluir",
            "QA real, 8 dimensões e bloqueio",
            "de aprovação humana simulada.",
            "#34d399",
            "2.4s",
        ),
    )

    write_svg(
        "card-web-saas.svg",
        capability_card(
            "WEB, PORTAIS & SAAS",
            "Interfaces com Identidade Real",
            "Design autoral, acessibilidade WCAG, dark/light,",
            "motion calmo e testes reais no navegador.",
            "snowball init \"meu site\" · pacote sites",
            "#38bdf8",
            "0s",
        ),
    )
    write_svg(
        "card-video-3d.svg",
        capability_card(
            "VÍDEO, ÁUDIO & 3D",
            "Estúdio Audiovisual & Blender",
            "Motion, FFmpeg, dublagem com vozes abertas/nuvem,",
            "comparador de VRAM/RAM e provas 3D reais.",
            "snowball search \"animar 3d\" · 14 fichas IA",
            "#818cf8",
            "1.1s",
        ),
    )
    write_svg(
        "card-jogos.svg",
        capability_card(
            "JOGOS & AUTOMAÇÕES",
            "Protótipos Jogáveis & Bots",
            "Fluxo estruturado para Godot, Roblox Studio,",
            "APIs, planilhas e automações verificáveis.",
            "snowball list packs · 44 pacotes prontos",
            "#34d399",
            "2.2s",
        ),
    )
    write_svg(
        "card-governanca.svg",
        capability_card(
            "SEGURANÇA & QUALIDADE",
            "Governança Sem Teatro",
            "Scanner anti-vazamento, quarentena de PRs,",
            "avaliador 8D e comprovante humano SHA-256.",
            "python security/scanner.py · MIT vigente",
            "#fbbf24",
            "3.3s",
        ),
    )
    print(f"Gerados SVGs animados em {OUT}")


if __name__ == "__main__":
    main()
