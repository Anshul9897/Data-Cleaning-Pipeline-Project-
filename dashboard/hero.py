import streamlit as st

def render_hero():
    """Renders the landing page hero banner text and badge details."""
    st.markdown("""
    <div style="text-align: center; padding: 35px 20px 15px 20px; position: relative; z-index: 2;">
        <span style="background: rgba(124, 77, 255, 0.12); color: #FAEDFA; border: 1px solid rgba(124, 77, 255, 0.25); padding: 6px 16px; border-radius: 20px; font-size: 12px; font-weight: 600; letter-spacing: 1px; text-transform: uppercase;">
            DATA PRE-PROCESSING
        </span>
        <h1 style="font-size: 58px; font-weight: 800; margin: 15px 0 15px 0; color: #ffffff; letter-spacing: -1.5px; line-height: 1.15; background: linear-gradient(135deg, #ffffff 40%, #a5b4fc 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
            Intelligent Data Cleaning Pipeline
        </h1>
        <p style="font-size: 18px; color: #9ca3af; max-width: 800px; margin: 0 auto 28px auto; line-height: 1.6; font-weight: 400; font-family: 'Manrope', sans-serif;">
            Transform raw spreadsheets into clean, validated, and analysis-ready datasets using an automated data quality pipeline. Detect inconsistencies, apply intelligent validation rules, and generate comprehensive audit reports in just a few clicks.
        </p>
        <div style="display: flex; gap: 12px; justify-content: center; flex-wrap: wrap; margin-bottom: 10px;">
            <span style="background: rgba(255, 255, 255, 0.03); color: #e5e7eb; border: 1px solid rgba(255, 255, 255, 0.08); padding: 6px 14px; border-radius: 30px; font-size: 13.5px; font-weight: 500; font-family: 'Manrope', sans-serif;">
                🟢 Excel (.xlsx)
            </span>
            <span style="background: rgba(255, 255, 255, 0.03); color: #e5e7eb; border: 1px solid rgba(255, 255, 255, 0.08); padding: 6px 14px; border-radius: 30px; font-size: 13.5px; font-weight: 500; font-family: 'Manrope', sans-serif;">
                ⚡ Multi-sheet Workbooks
            </span>
            <span style="background: rgba(255, 255, 255, 0.03); color: #e5e7eb; border: 1px solid rgba(255, 255, 255, 0.08); padding: 6px 14px; border-radius: 30px; font-size: 13.5px; font-weight: 500; font-family: 'Manrope', sans-serif;">
                🛡️ Automated Validation
            </span>
            <span style="background: rgba(255, 255, 255, 0.03); color: #e5e7eb; border: 1px solid rgba(255, 255, 255, 0.08); padding: 6px 14px; border-radius: 30px; font-size: 13.5px; font-weight: 500; font-family: 'Manrope', sans-serif;">
                📊 Downloadable Reports
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
