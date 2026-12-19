import streamlit as st

def apply_theme():
    st.markdown("""
    <style>
    :root { --accent:#285c43; --surface:#fff; --ink:#182d24; }
    .stApp { background:#f8f7f3; }
    .block-container { max-width:1440px; padding-top:1.6rem; }
    [data-testid="stSidebar"] { background:#f0efe8; }
    [data-testid="stSidebar"] [role="radiogroup"] label { border-radius:10px; padding:5px 10px; }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover { background:#e2e7db; }
    [data-testid="stVerticalBlockBorderWrapper"] { background:#fff; border-radius:18px; }
    [data-testid="stVerticalBlockBorderWrapper"] img { border-radius:12px; }
    .stButton > button, .stDownloadButton > button { border-radius:12px; font-weight:600; transition:transform .15s ease, box-shadow .15s ease; }
    .stButton > button:hover { transform:translateY(-1px); box-shadow:0 4px 12px #233b2b20; }
    .stButton > button:focus-visible { outline:3px solid #759a5e; outline-offset:2px; }
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span { color:#182d24; }
    [data-testid="stSidebar"] [data-baseweb="select"] * { color:#182d24; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p { color:#4b5a50; }
    .hero { box-shadow:0 14px 32px #263c291a; overflow:hidden; }
    .hero h1 { font-size:clamp(2.2rem,5vw,4.5rem)!important; }
    .section-label { margin-top:1.7rem; }
    .product-title { font-size:1.1rem; color:#182d24; }
    .price { color:#285c43; }
    .promo { border:1px solid #b9d34b; }
    .store-card { border:1px solid #e2e4d8; }
    @media (max-width:700px) {
      .block-container { padding-left:1rem; padding-right:1rem; }
      .hero { min-height:280px; padding:22px; }
      .stButton > button { min-height:2.6rem; }
    }
    @media (prefers-reduced-motion:reduce) {
      .stButton > button { transition:none; }
    }
    </style>
    """, unsafe_allow_html=True)
