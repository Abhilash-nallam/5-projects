import streamlit as st

def apply_theme():
    st.markdown("""
    <style>
    :root { --bg:#101114; --panel:#1c1e23; --line:#353840; --muted:#b5b8c2; --accent:#ffe16a; }
    .stApp { background:var(--bg); color:#fff; }
    .block-container { max-width:1500px; padding:1.2rem 2rem 4rem; }
    [data-testid="stSidebar"] { background:#191b20; border-right:1px solid var(--line); }
    h1,h2,h3 { letter-spacing:-.035em; }
    h1 { font-size:clamp(2rem,4vw,3.5rem)!important; line-height:1.08!important; }
    .brand { font-size:1.35rem; font-weight:750; color:#fff; }
    .brand-mark { display:inline-grid; place-items:center; background:var(--accent); color:#151515; width:32px; height:32px; border-radius:10px; }
    .hero { background:linear-gradient(100deg,rgba(12,15,22,.94),rgba(12,15,22,.30)),url('https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=1800&q=85') center/cover; border:1px solid var(--line); border-radius:20px; min-height:290px; padding:clamp(24px,5vw,64px); display:flex; flex-direction:column; justify-content:center; color:white; }
    .hero h1 { color:white; margin:.5rem 0; }
    .hero p { color:#f2f2f2; max-width:520px; }
    .eyebrow { font-size:.75rem; letter-spacing:.13em; font-weight:700; text-transform:uppercase; color:var(--accent); }
    .market-strip { display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px; background:#fff; color:#17181c; border-radius:12px; padding:12px 18px; margin-bottom:12px; }
    .trustbar { display:flex; flex-wrap:wrap; gap:8px; margin:8px 0 14px; }
    .trustbar span,.track-step { background:#24262c; border:1px solid var(--line); border-radius:20px; padding:7px 12px; font-size:.8rem; color:#e8e8ec; }
    .track-steps { display:flex; flex-wrap:wrap; gap:7px; margin:12px 0; }
    .track-step.done { background:#164c38; color:#c8ffe1; }
    .section-label { border-bottom:1px solid var(--line); margin:1.7rem 0 .9rem; padding-bottom:.5rem; }
    .section-label h2 { font-size:1.5rem!important; color:#fff; }
    [data-testid="stVerticalBlockBorderWrapper"] { background:var(--panel); border:1px solid var(--line); border-radius:16px; }
    [data-testid="stVerticalBlockBorderWrapper"] img { border-radius:10px; }
    .product-title { color:#fff; font-size:1.05rem; font-weight:700; }
    .muted { color:var(--muted); font-size:.85rem; }
    .price { color:#fff; font-size:1.2rem; font-weight:750; }
    .old-price { color:#aeb1bb; text-decoration:line-through; margin-left:.4rem; }
    .discount { color:#80e7aa; font-weight:700; margin-left:.4rem; }
    .promo,.store-card { background:#fff; color:#17181c; border-radius:16px; padding:20px; height:100%; }
    .promo .eyebrow,.store-card .eyebrow { color:#525761; }
    .promo.dark-promo { background:#272a32; color:#fff; }
    .dark-promo .eyebrow { color:#ffe16a; }
    [data-testid="stButton"] button,[data-testid="stDownloadButton"] button { border-radius:10px; min-height:2.7rem; font-weight:650; }
    [data-testid="stButton"] button[kind="primary"] { background:var(--accent)!important; color:#161616!important; border-color:var(--accent)!important; }
    [data-testid="stButton"] button:focus-visible { outline:3px solid #fff; outline-offset:2px; }
    [data-testid="stMetric"] { background:var(--panel); border-radius:12px; padding:12px; }
    @media(max-width:768px) {
      .block-container { padding:1rem .75rem 3rem!important; }
      .hero { min-height:200px; padding:20px; }
      [data-testid="stHorizontalBlock"] { flex-wrap:wrap; gap:.5rem; }
      [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { min-width:min(100%,140px)!important; flex:1 1 140px!important; }
      [data-testid="stVerticalBlockBorderWrapper"] { padding:.5rem!important; }
    }
    /* Retail storefront header and polish */
    [data-testid="stDecoration"], [data-testid="stToolbar"], [data-testid="stStatusWidget"] { display:none!important; }
    header[data-testid="stHeader"] { background:transparent; height:2rem; }
    .block-container { padding-top:2.2rem!important; }
    .brand { display:flex; align-items:center; gap:8px; white-space:nowrap; font-size:1.4rem; letter-spacing:-.055em; }
    .brand-mark { flex-shrink:0; box-shadow:0 3px 14px #ffe16a33; }
    .stApp { background:radial-gradient(ellipse at top right,#20232c 0%,#101114 48%); }
    [data-testid="stTextInput"] input { border-radius:12px; background:#24262c; border:1px solid #50545f; min-height:2.9rem; color:white; }
    [data-testid="stVerticalBlockBorderWrapper"] { box-shadow:0 4px 18px #0003; transition:transform .18s, border-color .18s; }
    [data-testid="stVerticalBlockBorderWrapper"]:hover { border-color:#777b87; transform:translateY(-2px); }
    [data-testid="stVerticalBlockBorderWrapper"] img { width:100%; object-fit:cover; }
    .hero { border-radius:22px; box-shadow:0 12px 32px #0004; }
    .section-label h2 { font-weight:750; }
    .discount { background:#164c38; padding:3px 7px; border-radius:6px; }
    .market-strip { background:#272a32; color:#fff; border:1px solid #41444d; }
    [data-testid="stButton"] button { border-radius:12px; }
    @media(max-width:768px) {
      .brand { font-size:1.05rem; white-space:normal; }
      .block-container { padding-top:1.6rem!important; }
      .hero { min-height:180px; }
    }
    @media(prefers-reduced-motion:reduce) {
      [data-testid="stVerticalBlockBorderWrapper"] { transition:none; }
    }
    </style>
    """, unsafe_allow_html=True)
