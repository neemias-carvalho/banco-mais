import base64
from pathlib import Path
import streamlit as st

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
ICON_PNG_PATH = ASSETS_DIR / "banco_mais_icon.png"
ICON_SVG_PATH = ASSETS_DIR / "banco_mais_icon.svg"

BRAND_SVG_INLINE = """<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 512 512">
  <defs>
    <linearGradient id="bmBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0A3A82"/>
      <stop offset="100%" stop-color="#06265B"/>
    </linearGradient>
    <linearGradient id="bmPlus" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#22B14C"/>
      <stop offset="100%" stop-color="#128A38"/>
    </linearGradient>
  </defs>
  <rect x="24" y="24" width="464" height="464" rx="116" fill="url(#bmBg)"/>
  <rect x="44" y="44" width="424" height="424" rx="98" fill="none" stroke="#F59027" stroke-width="8" stroke-opacity="0.8"/>
  <path d="M110 132 H214 C264 132 294 156 294 198 C294 226 276 244 252 252 C282 260 304 282 304 316 C304 362 268 388 212 388 H110 Z M168 178 V232 H208 C228 232 240 222 240 205 C240 188 228 178 208 178 Z M168 274 V342 H212 C236 342 248 330 248 308 C248 286 235 274 212 274 Z" fill="#FFFFFF"/>
  <path d="M362 184 H406 V236 H458 V280 H406 V332 H362 V280 H310 V236 H362 Z" fill="url(#bmPlus)"/>
  <circle cx="436" cy="128" r="16" fill="#F59027"/>
</svg>"""


def get_page_icon():
    if ICON_PNG_PATH.exists():
        return str(ICON_PNG_PATH)
    return "🏦"


def get_icon_data_uri() -> str:
    if ICON_PNG_PATH.exists():
        b64 = base64.b64encode(ICON_PNG_PATH.read_bytes()).decode("ascii")
        return f"data:image/png;base64,{b64}"
    b64 = base64.b64encode(BRAND_SVG_INLINE.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def apply_banco_mais_theme():
    st.markdown(
        """
        <style>
            :root {
                --bm-navy: #072E6F;
                --bm-navy-deep: #041D47;
                --bm-navy-mid: #0C429B;
                --bm-orange: #F59027;
                --bm-green: #179C3E;
                --bm-surface: #F4F7FB;
                --bm-card: #FFFFFF;
                --bm-border: #D6E1F0;
                --bm-text: #0F2342;
                --bm-muted: #526582;
            }

            /* Plano de fundo escolar tecnológico com grade sutil */
            .stApp {
                background-color: var(--bm-surface);
                background-image:
                    radial-gradient(circle at 12% 8%, rgba(7, 46, 111, 0.08) 0%, transparent 38%),
                    radial-gradient(circle at 88% 12%, rgba(245, 144, 39, 0.10) 0%, transparent 34%),
                    radial-gradient(circle at 82% 88%, rgba(23, 156, 62, 0.07) 0%, transparent 36%),
                    linear-gradient(to right, rgba(7, 46, 111, 0.035) 1px, transparent 1px),
                    linear-gradient(to bottom, rgba(7, 46, 111, 0.035) 1px, transparent 1px);
                background-size: 100% 100%, 100% 100%, 100% 100%, 28px 28px, 28px 28px;
                color: var(--bm-text);
            }

            /* Barra lateral inspirada na identidade Banco Mais */
            [data-testid="stSidebar"] {
                background: linear-gradient(180deg, var(--bm-navy-deep) 0%, var(--bm-navy) 55%, var(--bm-navy-mid) 100%);
                border-right: 3px solid var(--bm-orange);
            }
            [data-testid="stSidebar"] * {
                color: #F4F7FB !important;
            }
            [data-testid="stSidebar"] .stCaption,
            [data-testid="stSidebar"] small {
                color: #FFD29D !important;
                font-weight: 700;
                letter-spacing: 0.04em;
                text-transform: uppercase;
            }
            [data-testid="stSidebar"] hr {
                border-color: rgba(255, 255, 255, 0.18) !important;
            }
            [data-testid="stSidebar"] .stButton > button[kind="secondary"] {
                background: rgba(255, 255, 255, 0.09);
                border: 1px solid rgba(255, 255, 255, 0.22);
                border-radius: 10px;
                transition: all 0.18s ease;
            }
            [data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
                background: rgba(245, 144, 39, 0.22);
                border-color: var(--bm-orange);
            }
            [data-testid="stSidebar"] .stButton > button[kind="primary"] {
                background: linear-gradient(90deg, var(--bm-orange) 0%, #FFAE42 100%);
                color: #072E6F !important;
                font-weight: 800;
                border: none;
                border-radius: 10px;
                box-shadow: 0 4px 14px rgba(245, 144, 39, 0.35);
            }

            /* Cabeçalho / Hero do Banco Mais */
            .bm-hero {
                display: flex;
                align-items: center;
                gap: 18px;
                background: linear-gradient(115deg, var(--bm-navy-deep) 0%, var(--bm-navy) 62%, var(--bm-navy-mid) 100%);
                border-radius: 18px;
                padding: 20px 24px;
                border: 1px solid rgba(255, 255, 255, 0.14);
                border-bottom: 4px solid var(--bm-orange);
                box-shadow: 0 12px 28px rgba(7, 46, 111, 0.16);
                margin-bottom: 18px;
            }
            .bm-hero-badge {
                flex-shrink: 0;
                width: 68px;
                height: 68px;
                border-radius: 16px;
                background: #FFFFFF;
                padding: 4px;
                display: flex;
                align-items: center;
                justify-content: center;
                box-shadow: 0 6px 16px rgba(0, 0, 0, 0.2);
            }
            .stApp .bm-hero .bm-hero-title,
            .stApp .bm-hero h1.bm-hero-title {
                margin: 0 !important;
                padding: 0 !important;
                color: #FFFFFF !important;
                -webkit-text-fill-color: #FFFFFF !important;
                font-size: 1.75rem !important;
                font-weight: 800 !important;
                letter-spacing: -0.01em !important;
                line-height: 1.15 !important;
            }
            .stApp .bm-hero .bm-hero-sub {
                margin: 4px 0 0 0 !important;
                color: #DCE8FA !important;
                -webkit-text-fill-color: #DCE8FA !important;
                font-size: 0.95rem !important;
            }
            .stApp .bm-hero .bm-pill {
                display: inline-block;
                margin-top: 8px;
                padding: 3px 10px;
                border-radius: 999px;
                font-size: 0.78rem;
                font-weight: 700;
                background: rgba(23, 156, 62, 0.28) !important;
                color: #B7F7C9 !important;
                -webkit-text-fill-color: #B7F7C9 !important;
                border: 1px solid rgba(23, 156, 62, 0.65);
            }

            /* Cartões, formulários e métricas */
            [data-testid="stForm"],
            [data-testid="stMetric"] {
                background: var(--bm-card);
                border: 1px solid var(--bm-border);
                border-radius: 14px;
                box-shadow: 0 6px 18px rgba(7, 46, 111, 0.06);
            }
            [data-testid="stMetric"] {
                padding: 14px 18px;
                border-left: 5px solid var(--bm-green);
            }
            [data-testid="stMetricValue"] {
                color: var(--bm-navy) !important;
                font-weight: 800;
            }

            /* Botões principais no corpo */
            .stApp .stButton > button[kind="primary"],
            .stApp .stFormSubmitButton > button[kind="primary"] {
                background: linear-gradient(90deg, var(--bm-navy) 0%, var(--bm-navy-mid) 100%);
                color: #FFFFFF !important;
                border: none;
                border-bottom: 3px solid var(--bm-orange);
                border-radius: 10px;
                font-weight: 700;
            }
            .stApp .stButton > button[kind="primary"]:hover,
            .stApp .stFormSubmitButton > button[kind="primary"]:hover {
                background: linear-gradient(90deg, var(--bm-green) 0%, #128A38 100%);
                border-bottom-color: #A8F0BE;
            }

            /* Abas com identidade escolar */
            .stTabs [data-baseweb="tab-list"] {
                gap: 6px;
                background: rgba(255, 255, 255, 0.85);
                padding: 6px;
                border-radius: 14px;
                border: 1px solid var(--bm-border);
            }
            .stTabs [data-baseweb="tab"] {
                border-radius: 10px;
                padding: 8px 14px;
                font-weight: 700;
                color: var(--bm-navy);
            }
            .stTabs [aria-selected="true"] {
                background: var(--bm-navy) !important;
                color: #FFFFFF !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand_header(title: str, subtitle: str, tag: str = "Educação Financeira • Ensino Fundamental"):
    icon_uri = get_icon_data_uri()
    st.markdown(
        f"""
        <div class="bm-hero">
            <div class="bm-hero-badge">
                <img src="{icon_uri}" alt="Ícone Banco Mais" width="58" height="58" style="border-radius:12px;"/>
            </div>
            <div>
                <h1 class="bm-hero-title" style="color:#FFFFFF !important; -webkit-text-fill-color:#FFFFFF !important;">{title}</h1>
                <p class="bm-hero-sub" style="color:#DCE8FA !important; -webkit-text-fill-color:#DCE8FA !important;">{subtitle}</p>
                <span class="bm-pill">🏫 {tag}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
