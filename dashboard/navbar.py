import streamlit as st

def render_navbar():
    """Renders the top sticky navigation header."""
    st.markdown("""
    <div class="sticky-nav">
        <div class="logo-text">DataCLEAN</div>
        <div class="nav-links">
            <a class="nav-link" href="#home-section">Home</a>
            <a class="nav-link" href="#profiling-section">Profiling</a>
            <a class="nav-link" href="#logs-section">Logs</a>
            <a class="nav-link" href="#results-section">Results</a>
            <a class="nav-link" href="#reports-section">Reports</a>
        </div>
    </div>
    """, unsafe_allow_html=True)
