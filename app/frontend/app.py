from __future__ import annotations

import base64
import hashlib
import html
import os
from pathlib import Path

import requests
import streamlit as st

API_URL = os.environ.get("KELMA_API_URL", "http://127.0.0.1:8000").rstrip("/")
MAX_DURATION_SECONDS = 30
SLOGAN = "Parlez librement, Kelma vous comprend."

ASSETS_DIR = Path(__file__).parent / "assets"
LOGO_PATH = ASSETS_DIR / "kelma_logo.png"


def load_logo_base64() -> str | None:
    try:
        return base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    except OSError:
        return None


LOGO_B64 = load_logo_base64()

st.set_page_config(
    page_title="Kelma · Parlez librement",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "🗣️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ----------------------------------------------------------------------------
# Style : palette inspirée du drapeau tunisien (rouge, blanc) + bleu nuit du logo
# ----------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Noto+Naskh+Arabic:wght@400;500;600;700&display=swap');

    :root {
        --red:#E70013;
        --red-dark:#B8000F;
        --navy:#0E2A5C;
        --blue:#0B4EA2;
        --sand:#FBF6EE;
        --sand-dark:#F1E6D2;
        --ink:#14213D;
        --muted:#6B7280;
        --line:#EADFCB;
    }

    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    #MainMenu, footer, header[data-testid="stHeader"] { visibility:hidden; height:0; }

    .stApp {
        color:var(--ink);
        background:
            radial-gradient(circle at 8% 0%, rgba(231,0,19,.07) 0, transparent 32%),
            radial-gradient(circle at 100% 18%, rgba(11,78,162,.07) 0, transparent 30%),
            linear-gradient(180deg, #FFFDF9 0%, var(--sand) 100%);
    }
    .block-container { max-width:1120px; padding-top:1.6rem; padding-bottom:3rem; }

    /* ---------- Hero ---------- */
    .hero {
        position:relative; overflow:hidden; border-radius:28px;
        background:#fff; border:1px solid var(--line);
        box-shadow:0 22px 50px rgba(14,42,92,.10);
        margin-bottom:1.8rem;
    }
    .hero-stripe {
        height:9px;
        background:repeating-linear-gradient(90deg,
            var(--red) 0 36px, #fff 36px 44px, var(--navy) 44px 80px, #fff 80px 88px);
    }
    .hero-inner {
        display:flex; align-items:center; gap:2.4rem; flex-wrap:wrap;
        padding:2rem 2.6rem 2.2rem;
        background:
            radial-gradient(circle at 92% 12%, rgba(231,0,19,.08) 0, transparent 26%),
            linear-gradient(120deg, #FFFFFF 0%, var(--sand) 100%);
    }
    .hero-logo { width:min(330px, 100%); height:auto; flex:0 0 auto; }
    .hero-text { flex:1 1 340px; min-width:260px; }
    .eyebrow {
        display:inline-flex; align-items:center; gap:.55rem;
        color:var(--red); font-weight:800; font-size:.8rem;
        letter-spacing:.18em; text-transform:uppercase;
    }
    .eyebrow .ar { font-family:'Noto Naskh Arabic',serif; font-size:1.15rem; letter-spacing:0; }
    .hero h1 {
        margin:.45rem 0 .7rem; padding:0; color:var(--navy);
        font-size:2.7rem; line-height:1.1; font-weight:800; letter-spacing:-.02em;
    }
    .hero h1 span { color:var(--red); }
    .hero p { color:#4A5568; margin:0; font-size:1.05rem; max-width:520px; line-height:1.55; }
    .pills { display:flex; gap:.55rem; flex-wrap:wrap; margin-top:1.2rem; }
    .pill {
        padding:.38rem .85rem; border-radius:999px; font-size:.82rem; font-weight:600;
        background:#fff; color:var(--navy); border:1px solid var(--line);
    }
    .pill.red { background:var(--red); color:#fff; border-color:var(--red); }

    /* ---------- Titres de section ---------- */
    .section-title {
        display:flex; align-items:center; gap:.7rem;
        color:var(--navy); font-size:1.25rem; font-weight:800; margin:.3rem 0 .25rem;
    }
    .badge {
        display:inline-flex; align-items:center; justify-content:center;
        width:2rem; height:2rem; border-radius:50%;
        background:var(--red); color:#fff; font-size:.95rem; font-weight:800;
        box-shadow:0 5px 12px rgba(231,0,19,.28);
    }
    .section-caption { color:var(--muted); margin:0 0 1rem 2.75rem; font-size:.93rem; }

    /* ---------- Cartes ---------- */
    .card {
        background:#fff; border:1px solid var(--line); border-radius:20px;
        padding:1.25rem 1.4rem; margin-bottom:1rem;
        box-shadow:0 8px 24px rgba(14,42,92,.05);
    }
    .card h4 { margin:0 0 .8rem; color:var(--navy); font-size:1.02rem; font-weight:800; }
    .step { display:flex; gap:.8rem; align-items:flex-start; margin-bottom:.85rem; }
    .step:last-child { margin-bottom:0; }
    .step .n {
        flex:0 0 1.7rem; height:1.7rem; border-radius:50%;
        background:var(--sand-dark); color:var(--red-dark);
        display:flex; align-items:center; justify-content:center;
        font-weight:800; font-size:.85rem;
    }
    .step b { color:var(--navy); }
    .step span { color:#5B6577; font-size:.92rem; line-height:1.45; }
    .tips { margin:0; padding-left:1.1rem; color:#5B6577; font-size:.92rem; line-height:1.7; }
    .tips li::marker { color:var(--red); }
    .soon {
        border-style:dashed; border-color:#E4B7BB; background:#FFF8F8;
        color:#7A2E36; font-size:.92rem;
    }
    .notice {
        border:1px solid var(--line); border-radius:14px; padding:.8rem 1rem;
        color:#5B6577; background:#fff; font-size:.88rem; margin-top:.8rem;
    }

    /* ---------- Résultat ---------- */
    .result-label {
        color:var(--red); font-weight:800; font-size:.78rem;
        letter-spacing:.14em; text-transform:uppercase; margin-bottom:.4rem;
    }
    .transcript-card {
        position:relative; border-radius:20px; padding:1.4rem 1.7rem;
        background:#fff; color:var(--ink); direction:rtl; text-align:right;
        border:1px solid var(--line); border-right:7px solid var(--red);
        box-shadow:0 12px 30px rgba(14,42,92,.08);
        font-family:'Noto Naskh Arabic',serif; font-size:1.6rem; line-height:2.1;
    }

    /* ---------- Widgets Streamlit ---------- */
    div[data-testid="stFileUploader"] section {
        border:2px dashed #D9B8BC; border-radius:18px; background:#FFFCFA;
    }
    div[data-testid="stFileUploader"] section:hover { border-color:var(--red); }
    div[data-testid="stFileUploader"] button {
        border-radius:10px; border:1px solid var(--navy); color:var(--navy);
    }
    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] > button[kind="primaryFormSubmit"] {
        border:0; border-radius:14px; min-height:3.2rem; font-weight:800; font-size:1.02rem;
        color:#fff; background:linear-gradient(90deg, var(--red-dark), var(--red));
        box-shadow:0 10px 22px rgba(231,0,19,.26);
        transition:transform .15s ease, box-shadow .15s ease;
    }
    div[data-testid="stFormSubmitButton"] > button:hover:not(:disabled) {
        transform:translateY(-1px); box-shadow:0 14px 26px rgba(231,0,19,.32);
    }
    div[data-testid="stFormSubmitButton"] > button:disabled {
        background:#E5DED2; color:#9A9384; box-shadow:none;
    }
    div[data-testid="stForm"] { border:0; padding:0; }
    div[data-testid="stDownloadButton"] button {
        border-radius:12px; border:1.5px solid var(--navy); color:var(--navy); font-weight:700;
        background:#fff;
    }
    div[data-testid="stDownloadButton"] button:hover { background:var(--navy); color:#fff; }
    div[data-testid="stMetric"] {
        background:#fff; border:1px solid var(--line); border-radius:16px; padding:.7rem 1rem;
    }
    div[data-testid="stMetricValue"] { color:var(--navy); }
    hr { border-color:var(--line) !important; }

    /* ---------- Pied de page ---------- */
    .footer { text-align:center; margin-top:2.4rem; color:var(--muted); font-size:.88rem; }
    .footer b { color:var(--red); }
    .footer-stripe {
        height:5px; border-radius:99px; margin:0 auto .9rem; max-width:220px;
        background:repeating-linear-gradient(90deg,
            var(--red) 0 22px, #fff 22px 28px, var(--navy) 28px 50px, #fff 50px 56px);
    }

    @media (max-width: 700px) {
        .hero h1 { font-size:2rem; }
        .hero-inner { padding:1.4rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# En-tête
# ----------------------------------------------------------------------------
logo_html = (
    f'<img class="hero-logo" alt="Logo Kelma" src="data:image/png;base64,{LOGO_B64}"/>'
    if LOGO_B64
    else ""
)

st.markdown(
    f"""
    <div class="hero">
      <div class="hero-stripe"></div>
      <div class="hero-inner">
        {logo_html}
        <div class="hero-text">
          <div class="eyebrow"><span class="ar">كلمة</span> Kelma</div>
          <h1>Parlez librement,<br><span>Kelma vous comprend.</span></h1>
          <p>Enregistrez ou importez un message en dialecte tunisien :
             Kelma l’écoute et l’écrit pour vous en quelques secondes.</p>
          <div class="pills">
            <span class="pill red">🇹🇳 Dialecte tunisien</span>
            <span class="pill">🎙️ Micro ou fichier audio</span>
            <span class="pill">⚡ Résultat rapide</span>
          </div>
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Zone principale
# ----------------------------------------------------------------------------
left, right = st.columns([1.5, 0.85], gap="large")

with left:
    st.markdown(
        '<div class="section-title"><span class="badge">1</span>Choisissez votre audio</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-caption">Importez un enregistrement ou parlez directement au micro.</div>',
        unsafe_allow_html=True,
    )
    source = st.radio(
        "Source audio",
        ["📁 Importer un fichier", "🎙️ Enregistrer au micro"],
        horizontal=True,
        label_visibility="collapsed",
    )
    if source.startswith("📁"):
        audio_file = st.file_uploader(
            "Déposez votre audio ici",
            type=["wav", "mp3", "m4a", "ogg", "flac"],
            help=f"Durée maximale : {MAX_DURATION_SECONDS} secondes.",
        )
    else:
        audio_file = st.audio_input("Enregistrer un message en tunisien")

    audio_bytes = audio_file.getvalue() if audio_file is not None else None
    audio_digest = hashlib.sha256(audio_bytes).hexdigest() if audio_bytes is not None else None
    if audio_bytes is not None:
        st.audio(audio_bytes)

    st.markdown(
        '<div class="section-title" style="margin-top:1.2rem">'
        '<span class="badge">2</span>Lancez la transcription</div>',
        unsafe_allow_html=True,
    )
    with st.form("transcription_form", border=False):
        submitted = st.form_submit_button(
            "✨  Transcrire en tunisien",
            type="primary",
            use_container_width=True,
            disabled=audio_file is None,
        )

    st.markdown(
        '<div class="notice">🔒 Votre audio n’est pas conservé après le traitement.</div>',
        unsafe_allow_html=True,
    )

with right:
    st.markdown(
        """
        <div class="card">
          <h4>Comment ça marche ?</h4>
          <div class="step"><div class="n">1</div>
            <div><b>Parlez</b><br><span>Enregistrez-vous ou importez un fichier audio.</span></div></div>
          <div class="step"><div class="n">2</div>
            <div><b>Kelma écoute</b><br><span>Votre message est analysé en quelques secondes.</span></div></div>
          <div class="step"><div class="n">3</div>
            <div><b>Lisez et gardez</b><br><span>Récupérez le texte et téléchargez-le.</span></div></div>
        </div>
        <div class="card">
          <h4>Pour un meilleur résultat</h4>
          <ul class="tips">
            <li>Parlez clairement, près du micro</li>
            <li>Choisissez un endroit calme</li>
            <li>Limitez-vous à %d secondes</li>
          </ul>
        </div>
        <div class="card soon">
          🌍 <b>Bientôt :</b> traduction de vos messages vers l’anglais et d’autres langues.
        </div>
        """
        % MAX_DURATION_SECONDS,
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# Appel à l'API
# ----------------------------------------------------------------------------
if submitted and audio_file is not None and audio_bytes is not None:
    try:
        with st.spinner("Kelma écoute votre message…"):
            response = requests.post(
                f"{API_URL}/api/asr",
                files={
                    "file": (
                        audio_file.name or "audio",
                        audio_bytes,
                        audio_file.type or "application/octet-stream",
                    )
                },
                timeout=300,
            )
        if not response.ok:
            try:
                detail = response.json().get("detail", response.text)
            except ValueError:
                detail = response.text
            st.error("Kelma n’a pas pu transcrire cet audio. Vérifiez le fichier et réessayez.")
            with st.expander("Détails"):
                st.write(detail)
            st.session_state.pop("kelma_result", None)
            st.session_state.pop("kelma_result_audio_digest", None)
        else:
            st.session_state["kelma_result"] = response.json()
            st.session_state["kelma_result_audio_digest"] = audio_digest
    except requests.RequestException as exc:
        st.error("Le service Kelma est momentanément indisponible. Veuillez réessayer dans un instant.")
        with st.expander("Détails"):
            st.write(f"{API_URL} : {exc}")

# ----------------------------------------------------------------------------
# Résultat
# ----------------------------------------------------------------------------
result = st.session_state.get("kelma_result")
if result is not None and audio_digest == st.session_state.get("kelma_result_audio_digest"):
    st.divider()
    st.markdown(
        '<div class="section-title"><span class="badge">3</span>Votre transcription</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="result-label">Texte en tunisien</div>', unsafe_allow_html=True)
    text = html.escape(result["text"]) if result["text"].strip() else "Aucune parole détectée."
    st.markdown(f'<div class="transcript-card">{text}</div>', unsafe_allow_html=True)

    st.write("")
    col_duration, col_download = st.columns([1, 2], vertical_alignment="center")
    col_duration.metric("Durée de l’audio", f'{result["duration_s"]:.1f} s')
    col_download.download_button(
        "⬇️  Télécharger la transcription (.txt)",
        data=result["text"].encode("utf-8"),
        file_name="kelma-transcription.txt",
        mime="text/plain",
    )

# ----------------------------------------------------------------------------
# Pied de page
# ----------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="footer">
      <div class="footer-stripe"></div>
      <b>Kelma</b> · {SLOGAN}
    </div>
    """,
    unsafe_allow_html=True,
)
