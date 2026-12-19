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
    /* Marketplace visual system */
    .stApp { background:#f1f4f8; }
    .block-container { max-width:1500px; padding-top:1rem; }
    [data-testid="stSidebar"] { background:#fff; }
    .market-strip { display:flex; align-items:center; justify-content:space-between; gap:12px; background:#174aab; color:white; padding:12px 20px; border-radius:12px; margin-bottom:14px; }
    .market-strip span { font-size:.85rem; color:#e5efff; }
    .hero { min-height:260px; border-radius:14px; padding:clamp(24px,4vw,56px); background:linear-gradient(100deg,rgba(15,31,69,.95),rgba(21,47,86,.45)),url('https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=1800&q=85') center/cover; }
    .hero h1 { color:white; font-size:clamp(2rem,4.5vw,3.8rem)!important; }
    .hero .eyebrow { color:#ffda56; }
    .section-label { border:0; margin:1.25rem 0 .65rem; padding:0; }
    .section-label h2 { font-size:1.45rem!important; color:#18253a; }
    [data-testid="stVerticalBlockBorderWrapper"] { background:white; border:1px solid #e1e6ee; border-radius:14px; box-shadow:0 2px 8px #172b4d0b; }
    [data-testid="stVerticalBlockBorderWrapper"] img { border-radius:9px; object-fit:cover; }
    .product-title { font-weight:650; font-size:1.05rem; color:#172b4d; }
    .price { font-size:1.2rem; color:#172b4d; }
    .discount { color:#087b45; }
    .stButton > button[kind="primary"] { background:#ffce32!important; border-color:#ffce32!important; color:#172b4d!important; font-weight:700; }
    .stButton > button[kind="primary"]:hover { background:#f3bd16!important; }
    .promo { background:#ffdc63; }
    .dark-promo { background:#174aab; color:white; }
    .dark-promo .eyebrow { color:#dce8ff; }
    .brand { color:#174aab; }
    .brand-mark { background:#ffdc63; color:#174aab; }
    .stTextInput input { border:1px solid #c4d0e1; background:white; color:#172b4d; }
    @media (max-width:700px) {
      .market-strip { flex-wrap:wrap; }
      .hero { min-height:220px; }
      .block-container { padding-left:.75rem; padding-right:.75rem; }
    }
    /* Responsive shopping experience */
    .block-container { padding-top:1.1rem; padding-bottom:4rem; }
    .market-strip { background:linear-gradient(100deg,#123b86,#2463d2); box-shadow:0 4px 12px #174aab22; }
    .hero { min-height:230px; border-radius:20px; }
    .hero h1 { line-height:1.08!important; }
    .section-label { margin-top:1.4rem; }
    [data-testid="stVerticalBlockBorderWrapper"] { transition:box-shadow .18s ease; }
    [data-testid="stVerticalBlockBorderWrapper"]:hover { box-shadow:0 5px 20px #172b4d1c; }
    [data-testid="stButton"] button, [data-testid="stDownloadButton"] button { min-height:2.65rem; }
    .price { font-size:1.2rem; font-weight:750; }
    .product-title { font-size:1.05rem; line-height:1.3; }
    .discount { color:#087b45; font-weight:700; }
    .stTextInput input { min-height:2.8rem; }
    .shop-nav { display:flex; flex-wrap:wrap; gap:6px; }
    .track-steps { display:flex; flex-wrap:wrap; gap:8px; margin:12px 0; }
    .track-step { padding:7px 11px; border-radius:20px; background:#edf0f4; color:#596579; font-size:.8rem; }
    .track-step.done { background:#d9f4e5; color:#12613a; font-weight:700; }
    @media (max-width:768px) {
      .block-container { padding-left:.8rem!important; padding-right:.8rem!important; }
      .hero { min-height:180px; padding:20px; }
      .hero h1 { font-size:2rem!important; }
      .hero p { font-size:.9rem; }
      .market-strip { padding:10px 12px; }
      [data-testid="stHorizontalBlock"] { flex-wrap:wrap; gap:.55rem; }
      [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width: min(100%, 140px)!important; flex:1 1 140px!important; }
      [data-testid="stVerticalBlockBorderWrapper"] { padding:.55rem!important; }
      [data-testid="stButton"] button { min-height:2.7rem; }
      .brand { font-size:1.1rem; }
    }
    @media (max-width:420px) {
      .block-container { padding-left:.55rem!important; padding-right:.55rem!important; }
      .hero { min-height:150px; }
      .hero h1 { font-size:1.7rem!important; }
    }
    </style>
    """, unsafe_allow_html=True)
