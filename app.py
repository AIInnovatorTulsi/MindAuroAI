import os
import sys
import json
import time
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


sys.path.insert(0, str(Path(__file__).parent))                             # path setup

from components.ai_generator import generate_content, generate_quiz_content
from components.mindmap import render_mind_map
from components.export import export_notes_pdf, export_notes_txt, export_notes_docx
from database.db import save_content, save_quiz, get_recent_topics, get_content_by_topic, add_bookmark, get_bookmarks

st.set_page_config(                                                    # page config
    page_title="MindAuro",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={"About": "MindAuro — Intelligent Mind Map Generator"},
)

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

  :root {
    --purple:  #7C3AED;
    --purple2: #6D28D9;
    --blue:    #2563EB;
    --cyan:    #0891B2;
    --green:   #059669;
    --red:     #DC2626;
    --orange:  #D97706;
    --pink:    #BE185D;
    --bg:      #0F0F1A;
    --bg2:     #13131F;
    --bg3:     #1A1A2E;
    --border:  #2D2B55;
    --text:    #E2E8F0;
    --muted:   #94A3B8;
  }

  html, body, .stApp {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', sans-serif !important;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border);
  }
  [data-testid="stSidebar"] * { color: var(--text) !important; }

  /* Main header */
  .mf-header {
    background: linear-gradient(135deg, #1a0533 0%, #0d1b47 50%, #051520 100%);
    border: 1px solid #3730a3;
    border-radius: 20px;
    padding: 2.5rem 2rem 2rem 2rem;
    text-align: center;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
  }
  .mf-header::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 50% 0%, #7c3aed22 0%, transparent 70%);
    pointer-events: none;
  }
  .mf-header h1 {
    font-size: 3rem; font-weight: 800;
    background: linear-gradient(135deg, #A78BFA, #60A5FA, #67E8F9);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0; letter-spacing: -1px;
  }
  .mf-header p {
    color: #94A3B8; font-size: 1.05rem; margin: 0.5rem 0 0;
  }

  /* Glass cards */
  .glass-card {
    background: rgba(30, 27, 75, 0.6);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(109, 40, 217, 0.3);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: border-color .25s, box-shadow .25s;
  }
  .glass-card:hover {
    border-color: rgba(167, 139, 250, 0.5);
    box-shadow: 0 8px 32px rgba(109, 40, 217, 0.2);
  }

  /* Section headers */
  .section-header {
    display: flex; align-items: center; gap: .6rem;
    font-size: 1.2rem; font-weight: 700;
    margin-bottom: 1rem; padding-bottom: .5rem;
    border-bottom: 2px solid var(--border);
  }

  /* Tabs */
  .stTabs [data-baseweb="tab-list"] {
    background: var(--bg3);
    border-radius: 12px;
    padding: 4px;
    gap: 4px;
    border: 1px solid var(--border);
  }
  .stTabs [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--muted) !important;
    border-radius: 8px !important;
    font-weight: 500 !important;
    padding: .5rem 1.2rem !important;
    border: none !important;
  }
  .stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, var(--purple), var(--blue)) !important;
    color: #fff !important;
  }

  /* Buttons */
  .stButton > button {
    background: linear-gradient(135deg, var(--purple), var(--blue));
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    font-size: .95rem !important;
    padding: .65rem 1.6rem !important;
    transition: transform .15s, box-shadow .15s !important;
    width: 100%;
  }
  .stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(109, 40, 217, 0.5) !important;
  }
  .stButton > button:active { transform: translateY(0px); }

  /* Input */
  .stTextInput > div > div > input {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    font-size: 1rem !important;
    padding: .75rem 1rem !important;
  }
  .stTextInput > div > div > input:focus {
    border-color: var(--purple) !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,.25) !important;
  }

  /* Selectbox */
  .stSelectbox > div > div {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
  }

  /* Metric cards */
  .metric-card {
    background: linear-gradient(135deg, rgba(109,40,217,.15), rgba(37,99,235,.15));
    border: 1px solid rgba(109,40,217,.4);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
  }
  .metric-card .val { font-size: 2rem; font-weight: 800; color: #A78BFA; }
  .metric-card .lbl { font-size: .8rem; color: var(--muted); font-weight: 500; }

  /* Tag pills */
  .tag {
    display: inline-block;
    background: rgba(109,40,217,.25);
    color: #C4B5FD;
    border: 1px solid rgba(167,139,250,.3);
    border-radius: 20px;
    padding: .2rem .75rem;
    font-size: .8rem;
    font-weight: 500;
    margin: .15rem;
  }

  /* Content sections */
  .content-block {
    background: var(--bg3);
    border-left: 4px solid var(--purple);
    border-radius: 0 12px 12px 0;
    padding: 1rem 1.2rem;
    margin-bottom: .75rem;
    line-height: 1.7;
  }
  .content-block.green  { border-left-color: var(--green); }
  .content-block.red    { border-left-color: var(--red); }
  .content-block.orange { border-left-color: var(--orange); }
  .content-block.blue   { border-left-color: var(--blue); }
  .content-block.cyan   { border-left-color: var(--cyan); }
  .content-block.pink   { border-left-color: var(--pink); }

  /* Bullet items */
  .bullet-item {
    display: flex; align-items: flex-start; gap: .6rem;
    padding: .5rem .75rem;
    background: rgba(255,255,255,.03);
    border-radius: 8px;
    margin-bottom: .4rem;
    line-height: 1.6;
    font-size: .95rem;
  }
  .bullet-icon { flex-shrink: 0; margin-top: .15rem; }

  /* MCQ */
  .mcq-card {
    background: var(--bg3);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem;
    margin-bottom: 1rem;
  }
  .mcq-opt {
    padding: .4rem .8rem;
    border-radius: 6px;
    margin: .3rem 0;
    cursor: pointer;
    transition: background .15s;
    font-size: .9rem;
  }

  /* Flashcard */
  .flashcard {
    background: linear-gradient(135deg, rgba(109,40,217,.2), rgba(37,99,235,.2));
    border: 1px solid rgba(109,40,217,.5);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: .75rem;
    min-height: 100px;
    display: flex; flex-direction: column; justify-content: center;
  }

  /* Progress / loading */
  .loading-text {
    text-align: center; padding: 2rem;
    background: linear-gradient(135deg, #A78BFA, #60A5FA, #67E8F9);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    font-size: 1.1rem; font-weight: 600;
    animation: pulse 1.5s ease-in-out infinite;
  }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:.5} }

  /* Scrollbar */
  ::-webkit-scrollbar { width: 6px; height: 6px; }
  ::-webkit-scrollbar-track { background: var(--bg2); }
  ::-webkit-scrollbar-thumb { background: #3730a3; border-radius: 3px; }
  ::-webkit-scrollbar-thumb:hover { background: var(--purple); }

  /* Expander */
  .streamlit-expanderHeader {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
  }

  /* Radio */
  .stRadio label { color: var(--text) !important; }

  /* Hide default Streamlit branding */
  #MainMenu, footer { visibility: hidden; }
  header[data-testid="stHeader"] { background: transparent !important; }
</style>
""", unsafe_allow_html=True)


# ── session state ─────────────────────────────────────────────────────────────
def _init_state():
    defaults = {
        "content": None,
        "quiz": None,
        "topic": "",
        "mode": "student",
        "session_id": None,
        "show_quiz": False,
        "active_flashcard": 0,
        "fc_flipped": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


_init_state()

# ── sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center;padding:1rem 0 .5rem'>
      <div style='font-size:2.5rem'>🧠</div>
      <div style='font-size:1.3rem;font-weight:800;
           background:linear-gradient(135deg,#A78BFA,#60A5FA);
           -webkit-background-clip:text;-webkit-text-fill-color:transparent'>
        MindAuro
      </div>
      <div style='font-size:.75rem;color:#64748B'>Intelligent Mind Map Generator</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Mode selector
    st.markdown("### 🎓 Learning Mode")
    mode_options = {
        "Student":       "student",
        "College":       "college",
        "Professional":  "professional",
        "Exam Prep":     "exam",
    }
    selected_mode_label = st.radio(
        "Select mode",
        list(mode_options.keys()),
        label_visibility="collapsed",
    )
    st.session_state.mode = mode_options[selected_mode_label]

    mode_desc = {
        "student":      "Simple, beginner-friendly explanations.",
        "college":      "Moderate technical depth for college students.",
        "professional": "Advanced technical content for professionals.",
        "exam":         "Revision-focused bullet notes.",
    }
    st.caption(mode_desc[st.session_state.mode])

    st.markdown("---")

    # Recent topics
    st.markdown("### 🕒 Recent Topics")
    recent = get_recent_topics(8)
    if recent:
        for r in recent:
            if st.button(f" {r['topic']}", key=f"recent_{r['topic']}_{r['created_at']}",
                         use_container_width=True):
                st.session_state.topic = r["topic"]
                cached = get_content_by_topic(r["topic"], r["mode"])
                if cached:
                    st.session_state.content = cached
                    st.rerun()
    else:
        st.caption("No topics yet.")

    st.markdown("---")

    # Bookmarks
    st.markdown("### Bookmarks")
    bookmarks = get_bookmarks()
    if bookmarks:
        for bm in bookmarks[:5]:
            st.markdown(f"<span class='tag'> {bm['topic']}</span>", unsafe_allow_html=True)
    else:
        st.caption("No bookmarks yet.")

    st.markdown("---")
    st.caption("Built with ❤️ using Streamlit + Groq AI")


# ── main area ─────────────────────────────────────────────────────────────────
st.markdown("""
<div class="mf-header">
  <div style='font-size:3rem;margin-bottom:.5rem'>🧠</div>
  <h1>MindAuro</h1>
  <p>Real-Time Intelligent Mind Map Generator & AI Study Assistant</p>
  <div style='margin-top:1rem;display:flex;justify-content:center;gap:.5rem;flex-wrap:wrap'>
    <span class='tag'> AI-Powered</span>
    <span class='tag'> Mind Maps</span>
    <span class='tag'> Study Notes</span>
    <span class='tag'> Quiz Generator</span>
<span class='tag'> Export</span>
  </div>
</div>
""", unsafe_allow_html=True)

# Stats row
if st.session_state.content:
    c1, c2, c3, c4 = st.columns(4)
    content = st.session_state.content
    with c1:
        st.markdown(f"""<div class='metric-card'>
            <div class='val'>{len(content.get('advantages',[]))}</div>
            <div class='lbl'>Advantages</div></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class='metric-card'>
            <div class='val'>{len(content.get('examples',[]))}</div>
            <div class='lbl'>Examples</div></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class='metric-card'>
            <div class='val'>{len(content.get('related',[]))}</div>
            <div class='lbl'>Concepts</div></div>""", unsafe_allow_html=True)
    with c4:
        word_count = len(content.get('explanation','').split())
        st.markdown(f"""<div class='metric-card'>
            <div class='val'>{word_count}</div>
            <div class='lbl'>Words</div></div>""", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

# ── search bar ────────────────────────────────────────────────────────────────
col_input, col_btn = st.columns([6, 2])

with col_input:
    topic_input = st.text_input(
        "topic_input",
        value=st.session_state.topic,
        placeholder="Enter any topic — e.g. Artificial Intelligence, Quantum Computing, DNA...",
        label_visibility="collapsed",
    )
    st.session_state.topic = topic_input

with col_btn:
    generate_btn = st.button("⚡ Generate Mind Map", use_container_width=True, type="primary")

# ── suggestions ───────────────────────────────────────────────────────────────
if not st.session_state.content:
    st.markdown("<div style='margin:.5rem 0 1.5rem;text-align:center'>", unsafe_allow_html=True)
    st.markdown("**💡 Popular Topics:**", unsafe_allow_html=False)
    suggestion_cols = st.columns(5)
    suggestions = [
        "Artificial Intelligence", "Machine Learning", "Blockchain",
        "Data Structures", "Photosynthesis", "Operating Systems",
        "Neural Networks", "Quantum Computing", "Climate Change", "DNA",
    ]
    for i, sug in enumerate(suggestions):
        with suggestion_cols[i % 5]:
            if st.button(sug, key=f"sug_{sug}", use_container_width=True):
                st.session_state.topic = sug
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ── generation ────────────────────────────────────────────────────────────────
if generate_btn:
    if not st.session_state.topic.strip():
        st.warning("⚠️ Please enter a topic to generate content.")
    else:
        topic = st.session_state.topic.strip()
        mode = st.session_state.mode

        # Check cache
        cached = get_content_by_topic(topic, mode)
        if cached:
            st.session_state.content = cached
            st.success(f"✅ Loaded cached content for **{topic}** ({mode} mode)")
        else:
            progress_container = st.container()
            with progress_container:
                steps = [
                    " Analyzing topic…",
                    " Generating AI content…",
                    " Building mind map…",
                    " Compiling study notes…",
                    " Almost done…",
                ]
                progress_bar = st.progress(0)
                status_text = st.empty()

                try:
                    for i, step in enumerate(steps[:2]):
                        status_text.markdown(f"<div class='loading-text'>{step}</div>", unsafe_allow_html=True)
                        progress_bar.progress((i + 1) * 20)
                        time.sleep(0.3)

                    content = generate_content(topic, mode)

                    for i, step in enumerate(steps[2:], 2):
                        status_text.markdown(f"<div class='loading-text'>{step}</div>", unsafe_allow_html=True)
                        progress_bar.progress((i + 1) * 20)
                        time.sleep(0.2)

                    session_id = save_content(topic, mode, content)
                    st.session_state.content = content
                    st.session_state.session_id = session_id
                    st.session_state.quiz = None
                    st.session_state.show_quiz = False

                    progress_bar.progress(100)
                    status_text.empty()
                    st.success(f"✅ Mind map generated for **{topic}**!")

                except Exception as e:
                    progress_bar.empty()
                    status_text.empty()
                    st.error(f"❌ Error: {e}")

# ── results ───────────────────────────────────────────────────────────────────
if st.session_state.content:
    content = st.session_state.content
    topic = content.get("topic", st.session_state.topic)

    st.markdown("---")

    main_tabs = st.tabs([
        " Mind Map",
        " Definition",
        " Analysis",
        " Detailed Notes",
        " Quiz & Practice",
        " Export",
    ])

    # ── TAB 1: Mind Map ──────────────────────────────────────────────────────
    with main_tabs[0]:
        st.markdown(f"""
        <div class='glass-card'>
          <div class='section-header'>
            <span>🗺️</span>
            <span>Interactive Mind Map — <strong style='color:#A78BFA'>{topic}</strong></span>
          </div>
          <p style='color:#94A3B8;font-size:.9rem'>
            🖱️ Drag nodes • 🔍 Scroll to zoom • 👆 Hover for details
          </p>
        </div>
        """, unsafe_allow_html=True)

        render_mind_map(topic, content, height=660)

        # Branch summary pills
        st.markdown("**Branches:**")
        branch_info = [
            ("📖 Definition", "#7C3AED"),
            ("✅ Advantages", "#059669"),
            ("⚠️ Disadvantages", "#DC2626"),
            ("⭐ Importance", "#D97706"),
            ("💡 Examples", "#2563EB"),
            (" Applications", "#0891B2"),
            ("🔮 Future Scope", "#9333EA"),
            ("📝 Notes", "#7C3AED"),
            ("🔗 Related", "#BE185D"),
        ]
        pill_html = "".join(
            f"<span class='tag' style='border-color:{c}33;color:{c}'>{b}</span>"
            for b, c in branch_info
        )
        st.markdown(pill_html, unsafe_allow_html=True)

    # ── TAB 2: Definition ────────────────────────────────────────────────────
    with main_tabs[1]:
        col_def, col_rel = st.columns([3, 2])

        with col_def:
            st.markdown("""<div class='section-header'><span>📖</span><span>Definition</span></div>""",
                        unsafe_allow_html=True)
            st.markdown(f"""
            <div class='content-block' style='font-size:1.05rem;line-height:1.8'>
                {content.get('definition', '')}
            </div>""", unsafe_allow_html=True)

            st.markdown("""<div class='section-header' style='margin-top:1.5rem'><span>⭐</span><span>Importance</span></div>""",
                        unsafe_allow_html=True)
            st.markdown(f"""
            <div class='content-block orange' style='line-height:1.8'>
                {content.get('importance', '')}
            </div>""", unsafe_allow_html=True)

        with col_rel:
            st.markdown("""<div class='section-header'><span>🔗</span><span>Related Concepts</span></div>""",
                        unsafe_allow_html=True)
            for rel in content.get("related", []):
                if isinstance(rel, dict):
                    st.markdown(f"""
                    <div class='bullet-item'>
                      <span class='bullet-icon'>🔵</span>
                      <div><strong style='color:#A78BFA'>{rel.get('concept','')}</strong><br>
                      <span style='color:#94A3B8;font-size:.88rem'>{rel.get('relation','')}</span></div>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='bullet-item'><span>🔵</span> {rel}</div>",
                                unsafe_allow_html=True)

    # ── TAB 3: Analysis ──────────────────────────────────────────────────────
    with main_tabs[2]:
        col_adv, col_dis = st.columns(2)

        with col_adv:
            st.markdown("""<div class='section-header'><span>✅</span>
            <span style='color:#10B981'>Advantages</span></div>""", unsafe_allow_html=True)
            for a in content.get("advantages", []):
                st.markdown(f"""
                <div class='bullet-item'>
                  <span class='bullet-icon' style='color:#10B981'>✓</span>
                  <span>{str(a).lstrip('•-* ')}</span>
                </div>""", unsafe_allow_html=True)

        with col_dis:
            st.markdown("""<div class='section-header'><span>⚠️</span>
            <span style='color:#EF4444'>Disadvantages</span></div>""", unsafe_allow_html=True)
            for d in content.get("disadvantages", []):
                st.markdown(f"""
                <div class='bullet-item'>
                  <span class='bullet-icon' style='color:#EF4444'>✗</span>
                  <span>{str(d).lstrip('•-* ')}</span>
                </div>""", unsafe_allow_html=True)

        st.markdown("---")
        col_ex, col_app = st.columns(2)

        with col_ex:
            st.markdown("""<div class='section-header'><span>💡</span>
            <span style='color:#3B82F6'>Real-World Examples</span></div>""", unsafe_allow_html=True)
            for ex in content.get("examples", []):
                if isinstance(ex, dict):
                    st.markdown(f"""
                    <div class='bullet-item'>
                      <span class='bullet-icon'>💡</span>
                      <div><strong style='color:#60A5FA'>{ex.get('title','')}</strong><br>
                      <span style='color:#94A3B8;font-size:.88rem'>{ex.get('description','')}</span></div>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='bullet-item'><span>💡</span> {ex}</div>",
                                unsafe_allow_html=True)

        with col_app:
            st.markdown("""<div class='section-header'><span>🚀</span>
            <span style='color:#06B6D4'>Applications</span></div>""", unsafe_allow_html=True)
            for app in content.get("applications", []):
                if isinstance(app, dict):
                    st.markdown(f"""
                    <div class='bullet-item'>
                      <span class='bullet-icon'>🚀</span>
                      <div><strong style='color:#22D3EE'>{app.get('field','')}</strong><br>
                      <span style='color:#94A3B8;font-size:.88rem'>{app.get('description','')}</span></div>
                    </div>""", unsafe_allow_html=True)
                else:
                    st.markdown(f"<div class='bullet-item'><span>🚀</span> {app}</div>",
                                unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("""<div class='section-header'><span>🔮</span>
        <span style='color:#C084FC'>Future Scope</span></div>""", unsafe_allow_html=True)
        st.markdown(f"""
        <div class='content-block' style='border-left-color:#9333EA;line-height:1.8'>
            {content.get('future_scope', '')}
        </div>""", unsafe_allow_html=True)

    # ── TAB 4: Detailed Notes ────────────────────────────────────────────────
    with main_tabs[3]:
        st.markdown(f"""
        <div class='glass-card'>
          <div class='section-header'><span>📝</span>
          <span>Detailed Explanation — <em style='color:#A78BFA'>{topic}</em></span></div>
        </div>
        """, unsafe_allow_html=True)

        explanation = content.get("explanation", "")
        paragraphs = [p.strip() for p in explanation.split("\n") if p.strip()]
        for para in paragraphs:
            st.markdown(f"""
            <div class='content-block' style='border-left-color:#6366F1;line-height:1.85;
                 font-size:.97rem;margin-bottom:.75rem'>
                {para}
            </div>""", unsafe_allow_html=True)

        wc = len(explanation.split())
        st.caption(f"📊 Word count: {wc} | Reading time: ~{max(1, wc//200)} min")

        # Bookmark
        if st.button("🔖 Bookmark this Topic", use_container_width=False):
            add_bookmark(topic)
            st.success(f"🔖 **{topic}** bookmarked!")

    # ── TAB 5: Quiz & Practice ───────────────────────────────────────────────
    with main_tabs[4]:
        if not st.session_state.quiz:
            st.markdown("""
            <div class='glass-card' style='text-align:center'>
              <div style='font-size:3rem'>🎯</div>
              <h3 style='color:#A78BFA'>Ready to Test Your Knowledge?</h3>
              <p style='color:#94A3B8'>Generate MCQs, Flashcards, Interview Questions, Summary & Cheat Sheet</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button("🎯 Generate Quiz & Practice Material", use_container_width=True):
                with st.spinner("🎯 Generating quiz content…"):
                    try:
                        quiz = generate_quiz_content(
                            topic, content,
                            st.session_state.mode,
                        )
                        st.session_state.quiz = quiz
                        if st.session_state.session_id:
                            save_quiz(st.session_state.session_id, topic, quiz)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error generating quiz: {e}")
        else:
            quiz = st.session_state.quiz

            quiz_tabs = st.tabs(["📝 MCQs", "🃏 Flashcards", "💼 Interview Q&A",
                                  "📋 Summary", "📌 Cheat Sheet"])

            # MCQs
            with quiz_tabs[0]:
                st.markdown(f"### 📝 Multiple Choice Questions — {topic}")
                for i, q in enumerate(quiz.get("mcqs", []), 1):
                    with st.expander(f"Q{i}: {q.get('question','')[:80]}…", expanded=(i == 1)):
                        st.markdown(f"**{q.get('question','')}**")
                        for opt in q.get("options", []):
                            st.markdown(f"""<div class='mcq-opt' style='background:rgba(255,255,255,.04);
                                border:1px solid #2D2B55;color:#E2E8F0'>{opt}</div>""",
                                        unsafe_allow_html=True)
                        st.markdown(
                            f"<div style='background:rgba(5,150,105,.15);border:1px solid #065F46;"
                            f"border-radius:8px;padding:.6rem 1rem;margin-top:.5rem'>"
                            f"✅ <strong>Answer:</strong> {q.get('answer','')}<br>"
                            f"<em style='color:#94A3B8;font-size:.9rem'>{q.get('explanation','')}</em></div>",
                            unsafe_allow_html=True
                        )

            # Flashcards
            with quiz_tabs[1]:
                flashcards = quiz.get("flashcards", [])
                st.markdown(f"### 🃏 Flashcards — {len(flashcards)} cards")

                if flashcards:
                    idx = st.session_state.active_flashcard % len(flashcards)
                    fc = flashcards[idx]
                    flipped = st.session_state.fc_flipped

                    st.markdown(f"""
                    <div class='flashcard'>
                      <div style='font-size:.8rem;color:#64748B;margin-bottom:.5rem'>
                        {'ANSWER' if flipped else 'QUESTION'} • Card {idx+1}/{len(flashcards)}
                      </div>
                      <div style='font-size:1.15rem;font-weight:600;color:#E2E8F0'>
                        {fc.get('back','') if flipped else fc.get('front','')}
                      </div>
                    </div>""", unsafe_allow_html=True)

                    fc_c1, fc_c2, fc_c3 = st.columns(3)
                    with fc_c1:
                        if st.button("⬅ Previous", use_container_width=True):
                            st.session_state.active_flashcard = (idx - 1) % len(flashcards)
                            st.session_state.fc_flipped = False
                            st.rerun()
                    with fc_c2:
                        if st.button("🔄 Flip Card", use_container_width=True):
                            st.session_state.fc_flipped = not flipped
                            st.rerun()
                    with fc_c3:
                        if st.button("Next ➡", use_container_width=True):
                            st.session_state.active_flashcard = (idx + 1) % len(flashcards)
                            st.session_state.fc_flipped = False
                            st.rerun()

                    st.markdown("**All Flashcards:**")
                    for j, card in enumerate(flashcards):
                        with st.expander(f"Card {j+1}: {card.get('front','')[:60]}…"):
                            st.markdown(f"**Q:** {card.get('front','')}")
                            st.markdown(f"**A:** {card.get('back','')}")

            # Interview Q&A
            with quiz_tabs[2]:
                st.markdown(f"### 💼 Interview Questions — {topic}")
                for i, iq in enumerate(quiz.get("interview_questions", []), 1):
                    with st.expander(f"Q{i}: {iq.get('question','')[:80]}…"):
                        st.markdown(f"**Question:** {iq.get('question','')}")
                        st.markdown(f"""
                        <div class='content-block blue' style='font-size:.95rem;line-height:1.7'>
                            <strong>Answer:</strong> {iq.get('answer','')}
                        </div>""", unsafe_allow_html=True)

            # Summary
            with quiz_tabs[3]:
                st.markdown(f"### 📋 Quick Summary — {topic}")
                st.markdown(f"""
                <div class='content-block' style='font-size:1rem;line-height:1.85;
                     font-style:italic;border-left-color:#9333EA'>
                    {quiz.get('summary','')}
                </div>""", unsafe_allow_html=True)

            # Cheat Sheet
            with quiz_tabs[4]:
                st.markdown(f"### 📌 Cheat Sheet — {topic}")
                for item in quiz.get("cheat_sheet", []):
                    if isinstance(item, dict):
                        st.markdown(f"""
                        <div class='bullet-item'>
                          <span class='bullet-icon'>📌</span>
                          <div><strong style='color:#FBBF24'>{item.get('point','')}</strong><br>
                          <span style='color:#CBD5E1;font-size:.9rem'>{item.get('detail','')}</span></div>
                        </div>""", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div class='bullet-item'><span>📌</span> {item}</div>",
                                    unsafe_allow_html=True)

            if st.button("🔄 Regenerate Quiz", use_container_width=False):
                st.session_state.quiz = None
                st.rerun()

    # ── TAB 6: Export ────────────────────────────────────────────────────────
    with main_tabs[5]:
        st.markdown(f"""
        <div class='glass-card'>
          <div class='section-header'><span>📤</span><span>Export Study Material</span></div>
          <p style='color:#94A3B8'>Download your mind map content as various formats.</p>
        </div>""", unsafe_allow_html=True)

        col_e1, col_e2 = st.columns(2)

        with col_e1:
            st.markdown("### 📄 Notes Export")

            try:
                pdf_data = export_notes_pdf(topic, content, st.session_state.quiz)
                st.download_button(
                    "📄 Download PDF",
                    data=pdf_data,
                    file_name=f"MindAuro_{topic.replace(' ','_')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            except ImportError:
                st.warning("Install `reportlab` for PDF export.")

            try:
                docx_data = export_notes_docx(topic, content)
                st.download_button(
                    "📝 Download DOCX",
                    data=docx_data,
                    file_name=f"MindAuro_{topic.replace(' ','_')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )
            except ImportError:
                st.warning("Install `python-docx` for Word export.")

            txt_data = export_notes_txt(topic, content)
            st.download_button(
                "📃 Download TXT",
                data=txt_data.encode("utf-8"),
                file_name=f"MindAuro_{topic.replace(' ','_')}.txt",
                mime="text/plain",
                use_container_width=True,
            )

        with col_e2:
            st.markdown("### 🗂️ JSON Data")
            json_data = json.dumps(content, indent=2)
            st.download_button(
                "🗂️ Download JSON (Raw Content)",
                data=json_data.encode("utf-8"),
                file_name=f"MindAuro_{topic.replace(' ','_')}.json",
                mime="application/json",
                use_container_width=True,
            )

            if st.session_state.quiz:
                quiz_json = json.dumps(st.session_state.quiz, indent=2)
                st.download_button(
                    "🎯 Download Quiz JSON",
                    data=quiz_json.encode("utf-8"),
                    file_name=f"MindAuro_{topic.replace(' ','_')}_quiz.json",
                    mime="application/json",
                    use_container_width=True,
                )

            st.markdown("### 📊 Content Preview")
            with st.expander("View raw content structure"):
                st.json({k: (v[:200] if isinstance(v, str) and len(v) > 200 else v)
                         for k, v in content.items()})


# ── empty state ───────────────────────────────────────────────────────────────
if not st.session_state.content:
    st.markdown("""
    <div style='text-align:center;padding:3rem 1rem;color:#475569'>
      <div style='font-size:4rem;margin-bottom:1rem'>🗺️</div>
      <h3 style='color:#64748B;font-weight:600'>Your Mind Map Appears Here</h3>
      <p style='color:#475569;max-width:500px;margin:0 auto'>
        Enter any topic above and click <strong style='color:#A78BFA'>Generate Mind Map</strong>
        to instantly create an interactive visual map with detailed study notes.
      </p>
      <div style='margin-top:2rem;display:flex;justify-content:center;gap:2rem;flex-wrap:wrap'>
        <div style='text-align:center'>
          <div style='font-size:2rem'>🧠</div>
          <div style='font-size:.85rem;color:#64748B'>AI-Powered</div>
        </div>
        <div style='text-align:center'>
          <div style='font-size:2rem'>⚡</div>
          <div style='font-size:.85rem;color:#64748B'>Instant</div>
        </div>
        <div style='text-align:center'>
          <div style='font-size:2rem'>🎨</div>
          <div style='font-size:.85rem;color:#64748B'>Interactive</div>
        </div>
        <div style='text-align:center'>
          <div style='font-size:2rem'>📤</div>
          <div style='font-size:.85rem;color:#64748B'>Exportable</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
