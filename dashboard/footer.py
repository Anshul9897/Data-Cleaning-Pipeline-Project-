import streamlit as st

def render_footer():
    """Renders the bottom floating menu bar."""
    st.markdown("""
    <div class="bottom-bar">
        <a href="#home-section" class="bar-btn" title="Home">🏠</a>
        <a href="#profiling-section" class="bar-btn" title="Profiling">🔍</a>
        <a href="#logs-section" class="bar-btn" title="Logs">⏳</a>
        <a href="#results-section" class="bar-btn" title="Results">⭐</a>
        <a href="#reports-section" class="bar-btn" title="Reports">📊</a>
    </div>
    """, unsafe_allow_html=True)
