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
    .pill-group {
        display:inline-flex; flex-direction:column; align-items:center;
        gap:.55rem; margin-top:1.2rem; max-width:100%;
    }
    .pills { display:flex; gap:.55rem; flex-wrap:wrap; justify-content:center; }
    .pill {
        padding:.38rem .85rem; border-radius:999px; font-size:.82rem; font-weight:600;
        background:#fff; color:var(--navy); border:1px solid var(--line); white-space:nowrap;
    }
    .pill.red { background:var(--red); color:#fff; border-color:var(--red); }
    .pill.navy { background:var(--navy); color:#fff; border-color:var(--navy); }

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

    .transcript-card.small {
        font-size:1.2rem; line-height:1.9; padding:1rem 1.3rem; margin-bottom:1rem; box-shadow:none;
    }
    .translation-card {
        border-radius:20px; padding:1.2rem 1.5rem; margin-bottom:.4rem;
        background:#fff; color:var(--ink); direction:ltr; text-align:left;
        border:1px solid var(--line); border-left:7px solid var(--navy);
        box-shadow:0 12px 30px rgba(14,42,92,.08);
        font-size:1.3rem; line-height:1.7;
    }
    .approach-title { color:var(--navy); font-weight:800; font-size:1.1rem; margin:.2rem 0 .1rem; }
    .approach-caption { color:var(--muted); font-size:.9rem; margin-bottom:.9rem; }
    .task-caption { color:var(--muted); font-size:.9rem; margin:.1rem 0 .8rem; }
    .tip-line {
        margin-top:.9rem; padding-top:.8rem; border-top:1px dashed var(--line);
        color:#5B6577; font-size:.88rem; line-height:1.5;
    }

    /* ---------- Chargement ---------- */
    .loading-card {
        margin-top:1rem; padding:2rem 1.4rem 1.8rem; text-align:center;
        background:#fff; border:1px solid var(--line); border-radius:20px;
        box-shadow:0 12px 30px rgba(14,42,92,.08);
    }
    .bars { display:flex; justify-content:center; align-items:center; gap:7px; height:64px; margin-bottom:1.1rem; }
    .bars span {
        width:8px; height:100%; border-radius:99px; background:var(--red);
        animation:kelma-wave 1.1s ease-in-out infinite;
    }
    .bars span:nth-child(even) { background:var(--navy); }
    .bars span:nth-child(1) { animation-delay:-1.0s; }
    .bars span:nth-child(2) { animation-delay:-0.85s; }
    .bars span:nth-child(3) { animation-delay:-0.7s; }
    .bars span:nth-child(4) { animation-delay:-0.55s; }
    .bars span:nth-child(5) { animation-delay:-0.4s; }
    .bars span:nth-child(6) { animation-delay:-0.25s; }
    .bars span:nth-child(7) { animation-delay:-0.1s; }
    @keyframes kelma-wave { 0%, 100% { transform:scaleY(.25); } 50% { transform:scaleY(1); } }
    .loading-title { color:var(--navy); font-weight:800; font-size:1.12rem; }
    .loading-sub { color:var(--muted); font-size:.9rem; margin-top:.35rem; }

    /* ---------- Résultat prêt ---------- */
    .ready-check {
        position:relative; width:64px; height:64px; margin:0 auto 1.1rem; border-radius:50%;
        display:flex; align-items:center; justify-content:center;
        background:var(--red); color:#fff; font-size:2rem; font-weight:800;
        box-shadow:0 10px 22px rgba(231,0,19,.28);
    }
    .ready-check.fresh { animation:kelma-pop .55s cubic-bezier(.2,.9,.3,1.3) both; }
    .ready-check.fresh::after {
        content:""; position:absolute; inset:0; border-radius:50%;
        border:3px solid var(--red); animation:kelma-ring 1s ease-out .35s both;
    }
    @keyframes kelma-pop { 0% { transform:scale(0); } 100% { transform:scale(1); } }
    @keyframes kelma-ring { 0% { transform:scale(1); opacity:.8; } 100% { transform:scale(1.8); opacity:0; } }
    .ready-sub .arrow { display:inline-block; color:var(--red); font-weight:800; animation:kelma-bounce 1.2s ease-in-out infinite; }
    @keyframes kelma-bounce { 0%, 100% { transform:translateY(0); } 50% { transform:translateY(5px); } }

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
    div[data-testid="stDownloadButton"] button,
    div.stButton > button[kind="secondary"] {
        border-radius:12px; border:1.5px solid var(--navy); color:var(--navy); font-weight:700;
        background:#fff; min-height:2.9rem;
    }
    div[data-testid="stDownloadButton"] button:hover,
    div.stButton > button[kind="secondary"]:hover { background:var(--navy); color:#fff; }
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
             Kelma l’écoute, l’écrit et le traduit en anglais en quelques secondes.</p>
          <div class="pill-group">
            <div class="pills">
              <span class="pill red">🇹🇳 Dialecte tunisien</span>
              <span class="pill navy">🌍 Traduction vers l’anglais</span>
              <span class="pill">🎙️ Micro ou fichier</span>
            </div>
            <div class="pills">
              <span class="pill">⚡ Résultat rapide</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Tâches proposées et état de la session (tâche en cours, réinitialisation)
# ----------------------------------------------------------------------------
TASKS = {
    "📝 Transcrire": dict(
        endpoint="asr", mode=None,
        caption="Le texte en tunisien, tel que Kelma l’entend.",
        button="✨  Transcrire en tunisien", spinner="Kelma écoute votre message…",
    ),
    "🎯 Directe": dict(
        endpoint="translate", mode="e2e",
        caption="Traduction en anglais : un seul modèle, de la voix au texte anglais.",
        button="✨  Traduire en anglais", spinner="Traduction directe en cours…",
    ),
    "🔗 Cascade": dict(
        endpoint="translate", mode="cascade",
        caption="Traduction en anglais : transcription en tunisien, puis traduction du texte.",
        button="✨  Traduire en anglais", spinner="Transcription puis traduction en cours…",
    ),
    "⚖️ Comparer": dict(
        endpoint="translate", mode="both",
        caption="Les deux traductions côte à côte.",
        button="✨  Comparer les deux traductions", spinner="Kelma compare les deux approches…",
    ),
}
SOURCES = ["📁 Importer un fichier", "🎙️ Enregistrer au micro"]

st.session_state.setdefault("kelma_busy", False)
st.session_state.setdefault("kelma_widget_key", 0)
busy = st.session_state["kelma_busy"]
widget_key = st.session_state["kelma_widget_key"]


def start_task() -> None:
    st.session_state["kelma_busy"] = True
    st.session_state.pop("kelma_error", None)


def reset() -> None:
    # Nouvelles clés pour l'import et le micro : les widgets repartent vides
    st.session_state["kelma_widget_key"] += 1
    for name in ("kelma_result", "kelma_result_key", "kelma_error"):
        st.session_state.pop(name, None)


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
    source = st.segmented_control(
        "Source audio",
        SOURCES,
        default=SOURCES[0],
        required=True,
        label_visibility="collapsed",
        disabled=busy,
        key="kelma_source",
        width="stretch",
    )
    if source.startswith("📁"):
        audio_file = st.file_uploader(
            "Déposez votre audio ici",
            type=["wav", "mp3", "m4a", "ogg", "flac"],
            help=f"Durée maximale : {MAX_DURATION_SECONDS} secondes.",
            disabled=busy,
            key=f"kelma_upload_{widget_key}",
        )
    else:
        audio_file = st.audio_input(
            "Enregistrer un message en tunisien",
            disabled=busy,
            key=f"kelma_record_{widget_key}",
        )

    audio_bytes = audio_file.getvalue() if audio_file is not None else None
    audio_digest = hashlib.sha256(audio_bytes).hexdigest() if audio_bytes is not None else None
    if audio_bytes is not None:
        st.audio(audio_bytes)

    st.markdown(
        '<div class="section-title" style="margin-top:1.2rem">'
        '<span class="badge">2</span>Choisissez et lancez</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-caption">Transcrivez en tunisien ou traduisez en anglais.</div>',
        unsafe_allow_html=True,
    )
    task_label = st.segmented_control(
        "Tâche",
        list(TASKS),
        default=next(iter(TASKS)),
        required=True,
        label_visibility="collapsed",
        disabled=busy,
        key="kelma_task",
        width="stretch",
    )
    task = TASKS[task_label]
    st.markdown(f'<div class="task-caption">{task["caption"]}</div>', unsafe_allow_html=True)
    with st.form("transcription_form", border=False):
        st.form_submit_button(
            task["button"],
            type="primary",
            use_container_width=True,
            disabled=audio_file is None or busy,
            on_click=start_task,
        )

    # Emplacement de la carte de chargement, rempli pendant le traitement (voir plus bas)
    loading_slot = st.empty()

    error = st.session_state.get("kelma_error")
    if error is not None:
        st.error(error[0])
        with st.expander("Détails"):
            st.write(error[1])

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
          <div class="tip-line">💡 Parlez clairement, près du micro, dans un endroit calme,
            %d secondes au maximum.</div>
        </div>
        <div class="card">
          <h4>Deux façons de traduire</h4>
          <div class="step"><div class="n">🎯</div>
            <div><b>Directe</b><br><span>Un seul modèle passe de votre voix au texte anglais.</span></div></div>
          <div class="step"><div class="n">🔗</div>
            <div><b>Cascade</b><br><span>Kelma transcrit d’abord en tunisien, puis traduit le texte.</span></div></div>
        </div>
        """
        % MAX_DURATION_SECONDS,
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------------
# Appel à l'API
# ----------------------------------------------------------------------------
# La tâche s'exécute au passage suivant le clic : les commandes sont alors désactivées,
# puis la page est relancée une fois le résultat (ou l'erreur) enregistré.
if busy:
    if audio_file is not None and audio_bytes is not None:
        loading_slot.markdown(
            f"""
            <div class="loading-card">
              <div class="bars"><span></span><span></span><span></span><span></span>
                <span></span><span></span><span></span></div>
              <div class="loading-title">{task["spinner"]}</div>
              <div class="loading-sub">⚡ Quelques secondes, et c’est prêt !</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        try:
            response = requests.post(
                f"{API_URL}/api/{task['endpoint']}",
                files={
                    "file": (
                        audio_file.name or "audio",
                        audio_bytes,
                        audio_file.type or "application/octet-stream",
                    )
                },
                data={"mode": task["mode"]} if task["mode"] else None,
                timeout=600,
            )
            if not response.ok:
                try:
                    detail = response.json().get("detail", response.text)
                except ValueError:
                    detail = response.text
                action = "transcrire" if task["mode"] is None else "traduire"
                st.session_state["kelma_error"] = (
                    f"Kelma n’a pas pu {action} cet audio. Vérifiez le fichier et réessayez.",
                    detail,
                )
                st.session_state.pop("kelma_result", None)
                st.session_state.pop("kelma_result_key", None)
            else:
                st.session_state["kelma_result"] = response.json()
                st.session_state["kelma_result_key"] = (audio_digest, task_label)
                st.session_state["kelma_scroll"] = True   # défilement vers le résultat, une seule fois
        except requests.RequestException as exc:
            st.session_state["kelma_error"] = (
                "Le service Kelma est momentanément indisponible. Veuillez réessayer dans un instant.",
                f"{API_URL} : {exc}",
            )
    st.session_state["kelma_busy"] = False
    st.rerun()

# ----------------------------------------------------------------------------
# Résultat
# ----------------------------------------------------------------------------
def show_transcript(text: str, small: bool = False) -> None:
    body = html.escape(text) if text.strip() else "Aucune parole détectée."
    css = "transcript-card small" if small else "transcript-card"
    st.markdown(f'<div class="{css}">{body}</div>', unsafe_allow_html=True)


def show_translation(text: str) -> None:
    body = html.escape(text) if text.strip() else "Aucune traduction produite."
    st.markdown(f'<div class="translation-card">{body}</div>', unsafe_allow_html=True)


def seconds(ms: float) -> str:
    return f"{ms / 1000:.1f} s"


def show_cascade(res: dict) -> None:
    st.markdown(
        '<div class="approach-title">🔗 Cascade</div>'
        '<div class="approach-caption">Transcription en tunisien, puis traduction du texte.</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="result-label">Transcription intermédiaire</div>', unsafe_allow_html=True)
    show_transcript(res["transcription"], small=True)
    st.markdown('<div class="result-label">Traduction en anglais</div>', unsafe_allow_html=True)
    show_translation(res["translation"])
    t = res["timings_ms"]
    st.caption(
        f"⚡ Prêt en {seconds(t['total'])} · transcription {seconds(t['asr'])} · traduction {seconds(t['mt'])}"
    )


def show_direct(res: dict) -> None:
    st.markdown(
        '<div class="approach-title">🎯 Directe</div>'
        '<div class="approach-caption">Un seul modèle, de la voix au texte anglais.</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="result-label">Traduction en anglais</div>', unsafe_allow_html=True)
    show_translation(res["translation"])
    st.caption(f"⚡ Prêt en {seconds(res['timings_ms']['total'])}")


result = st.session_state.get("kelma_result")
if result is not None and st.session_state.get("kelma_result_key") == (audio_digest, task_label):
    # La carte de chargement devient « résultat prêt » (pas d'espace vide sous l'étape 2)
    ready_title, ready_sub = {
        None: ("Votre transcription est prête !", "Elle vous attend juste en dessous"),
        "both": ("Vos deux traductions sont prêtes !", "Elles vous attendent juste en dessous"),
    }.get(task["mode"], ("Votre traduction est prête !", "Elle vous attend juste en dessous"))
    fresh = " fresh" if st.session_state.get("kelma_scroll", False) else ""   # animation au premier affichage
    loading_slot.markdown(
        f"""
        <div class="loading-card">
          <div class="ready-check{fresh}">✓</div>
          <div class="loading-title">{ready_title}</div>
          <div class="loading-sub ready-sub">{ready_sub} <span class="arrow">↓</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.html('<div id="kelma-result"></div>')
    if st.session_state.pop("kelma_scroll", False):
        st.html(
            """<script>
            setTimeout(() => {
              const el = document.getElementById("kelma-result");
              if (el) el.scrollIntoView({behavior: "smooth", block: "start"});
            }, 200);
            </script>""",
            unsafe_allow_javascript=True,
        )
    st.divider()
    mode = task["mode"]
    if mode is None:
        title = "Votre transcription"
    elif mode == "both":
        title = "Les deux traductions"
    else:
        title = "Votre traduction"
    st.markdown(
        f'<div class="section-title"><span class="badge">3</span>{title}</div>',
        unsafe_allow_html=True,
    )

    if mode is None:
        st.markdown('<div class="result-label">Texte en tunisien</div>', unsafe_allow_html=True)
        show_transcript(result["text"])
        download_text, download_name = result["text"], "kelma-transcription.txt"
    else:
        cascade, direct = result.get("cascade"), result.get("e2e")
        if mode == "both":
            col_cascade, col_direct = st.columns(2, gap="large")
            with col_cascade:
                show_cascade(cascade)
            with col_direct:
                show_direct(direct)
        elif mode == "cascade":
            show_cascade(cascade)
        else:
            show_direct(direct)
        lines = []
        if cascade is not None:
            lines += [f"Cascade, transcription : {cascade['transcription']}",
                      f"Cascade, traduction : {cascade['translation']}"]
        if direct is not None:
            lines.append(f"Directe, traduction : {direct['translation']}")
        download_text, download_name = "\n".join(lines), "kelma-traduction.txt"

    st.write("")
    col_duration, col_download, col_reset = st.columns(3, vertical_alignment="center")
    col_duration.metric("Durée de l’audio", f'{result["duration_s"]:.1f} s')
    col_download.download_button(
        "⬇️  Télécharger (.txt)",
        data=download_text.encode("utf-8"),
        file_name=download_name,
        mime="text/plain",
        use_container_width=True,
    )
    col_reset.button("🔄  Nouvel audio", on_click=reset, use_container_width=True)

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
