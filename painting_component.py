import json
from pathlib import Path

import streamlit as st

from painting_component import render_painting
from writing_component import render_writing

st.set_page_config(
    page_title="La Alegría de Leer",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded",
)

ASSETS_SVG = Path("assets/svg")
SOUNDS = Path("sounds")


@st.cache_data
def load_content():
    with open("data/content.json", "r", encoding="utf-8") as f:
        return json.load(f)


content = load_content()
lessons = content["lessons"]

if "completed" not in st.session_state:
    st.session_state.completed = set()
if "current_idx" not in st.session_state:
    st.session_state.current_idx = 0


# ---------- SIDEBAR ----------
with st.sidebar:
    st.markdown(
        "<h2 style='color:#ff8fab; margin-bottom:0'>📖 La Alegría de Leer</h2>",
        unsafe_allow_html=True,
    )
    st.caption("Método ideovisual para leer, colorear y escribir")

    categories: dict[str, list] = {}
    for i, lesson in enumerate(lessons):
        categories.setdefault(lesson["category"], []).append((i, lesson))

    for cat, items in categories.items():
        st.markdown(f"#### {cat}")
        for i, lesson in items:
            done = lesson["id"] in st.session_state.completed
            icon = "✅" if done else "📝"
            if st.button(
                f"{icon} {lesson['title']}",
                key=f"nav_{lesson['id']}",
                use_container_width=True,
            ):
                st.session_state.current_idx = i
                st.rerun()

    st.markdown("---")
    progress = (
        len(st.session_state.completed) / len(lessons) * 100 if lessons else 0
    )
    st.markdown(f"### 🏆 Progreso: {progress:.0f}%")
    st.progress(progress / 100)


# ---------- CONTENIDO ----------
lesson = lessons[st.session_state.current_idx]
bg = lesson.get("background", "#fffaf2")

st.markdown(
    f"""
    <style>
        .stApp {{ background: {bg}; }}
        .letter-display {{
            text-align: center; font-size: 140px; font-weight: bold;
            color: #ff6b6b; line-height: 1;
            text-shadow: 4px 4px 0 #fff, -4px -4px 0 #fff,
                         4px -4px 0 #fff, -4px 4px 0 #fff;
            margin: 8px 0; font-family: 'Comic Sans MS', sans-serif;
        }}
        .phrase-box {{
            background: white; border-left: 6px solid #ff8fab;
            padding: 14px 20px; border-radius: 12px;
            font-size: 20px; margin: 12px 0;
            box-shadow: 0 3px 10px rgba(0,0,0,.06);
        }}
        .word-card {{
            background: white; padding: 12px 16px;
            border-radius: 10px; margin: 8px 0;
            box-shadow: 0 2px 6px rgba(0,0,0,.06);
        }}
        .word-card b {{ color: #ff6b6b; font-size: 18px; }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(f"# {lesson['title']}")

tab_color, tab_write = st.tabs(["🎨 Colorear", "✏️ Escribir"])

with tab_color:
    col_img, col_info = st.columns([1.1, 1])

    with col_img:
        if lesson.get("svg"):
            svg_path = ASSETS_SVG / lesson["svg"]
            if svg_path.exists():
                svg_content = svg_path.read_text(encoding="utf-8")
                sound_path = None
                if lesson.get("sound"):
                    candidate = SOUNDS / lesson["sound"]
                    if candidate.exists():
                        sound_path = str(candidate)
                render_painting(
                    svg_content=svg_content,
                    accent="#ffd8a8",
                    sound_file=sound_path,
                    done_msg=f"¡{lesson.get('image_word', 'Bien')}! ⭐",
                    height=680,
                    key=f"canvas_{lesson['id']}",
                )
            else:
                st.warning(f"Ilustración pendiente: {lesson['svg']}")
        else:
            st.info("🎨 Ilustración en preparación.")

    with col_info:
        if lesson.get("letter"):
            st.markdown(
                f'<div class="letter-display">{lesson["letter"]}</div>',
                unsafe_allow_html=True,
            )
        if lesson.get("image_word"):
            st.markdown(f"### 🖼️ {lesson['image_word']}")
        if lesson.get("words"):
            st.markdown("### Palabras")
            for w in lesson["words"]:
                st.markdown(
                    f"""<div class='word-card'>
                        <b>{w['word']}</b><br>
                        <span style='color:#666;font-size:14px'>{w['description']}</span>
                    </div>""",
                    unsafe_allow_html=True,
                )
        if lesson.get("phrase"):
            st.markdown("### Frase")
            st.markdown(
                f"<div class='phrase-box'>📝 {lesson['phrase']}</div>",
                unsafe_allow_html=True,
            )

with tab_write:
    st.markdown(
        "### ✏️ Planas para practicar\n"
        "Escribe con el dedo o lápiz sobre la pantalla, "
        "o imprime la plana para escribirla en papel."
    )
    if lesson.get("planas"):
        render_writing(
            rows=lesson["planas"],
            lesson_key=lesson["id"],
            height=640,
        )
    else:
        st.info("Esta lección aún no tiene planas.")

st.markdown("---")
c1, c2, c3 = st.columns([1, 1, 1])
with c1:
    if st.session_state.current_idx > 0:
        if st.button("← Anterior", use_container_width=True):
            st.session_state.current_idx -= 1
            st.rerun()
with c2:
    if lesson["id"] not in st.session_state.completed:
        if st.button("✅ Marcar completada", use_container_width=True):
            st.session_state.completed.add(lesson["id"])
            st.rerun()
    else:
        st.success("🎉 ¡Completada!")
with c3:
    if st.session_state.current_idx < len(lessons) - 1:
        if st.button("Siguiente →", use_container_width=True):
            st.session_state.current_idx += 1
            st.rerun()
