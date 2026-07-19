import streamlit as st

def render_glow_backdrop():
    """Renders the central radial glow background backdrop."""
    st.markdown('<div class="radial-glow"></div>', unsafe_allow_html=True)

def render_metric_card(title, value, delta_text, is_positive=True):
    """Renders a glassmorphic dashboard KPI metric card."""
    delta_class = "delta-up" if is_positive else "delta-down"
    delta_emoji = "🟢" if is_positive else "🔴"
    st.markdown(f"""
    <div class="premium-card">
        <h3>{title}</h3>
        <div class="value">{value}</div>
        <div class="delta {delta_class}">{delta_emoji} {delta_text}</div>
    </div>
    """, unsafe_allow_html=True)
