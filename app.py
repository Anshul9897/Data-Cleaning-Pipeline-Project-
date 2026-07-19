import os
import time
from datetime import datetime
import streamlit as st
import pandas as pd

from pipeline.loader import DatasetLoader
from pipeline.cleaning_engine import CleaningEngine
from pipeline.validation_engine import ValidationEngine
from pipeline.audit_logger import AuditLogger
from pipeline.exporter import Exporter
from pipeline.profiler import Profiler

# Import all frontend components from dashboard package
from dashboard import (
    get_css_markup,
    render_navbar,
    render_glow_backdrop,
    render_hero,
    render_uploader,
    render_footer,
    render_dashboard
)

# ----------------------------------------------------
# 1. Page Configuration & Custom CSS Injection
# ----------------------------------------------------
st.set_page_config(
    page_title="DataCLEAN – Intelligent Validation Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Inject visual styles (using Plus Jakarta Sans and Manrope fonts)
st.markdown(get_css_markup(), unsafe_allow_html=True)

# Render sticky navigation header
render_navbar()

# Render background central radial glow backdrop
render_glow_backdrop()

# Render floating bottom quick menu
# render_footer()

# Top spacing clear
st.markdown('<div class="top-margin-fixer"></div>', unsafe_allow_html=True)

# Determine config profile path dynamically from session state
if "active_profile_name" not in st.session_state:
    st.session_state["active_profile_name"] = "freshretail"
    
profile_name = st.session_state["active_profile_name"]
config_path = os.path.join("config", "profiles", profile_name)
if not os.path.exists(config_path):
    config_path = os.path.join("config", profile_name)

# Initialize data processing engines
logger = AuditLogger()
loader = DatasetLoader(config_path)
clean_engine = CleaningEngine(loader, logger)
val_engine = ValidationEngine(loader, logger)
profiler = Profiler(loader)
exporter = Exporter(loader, logger)

def detect_config_profile(sheets):
    """Detects config profile based on sheet names and columns of loaded workbook."""
    for sheet_name, df in sheets.items():
        cols = [str(c).strip().lower() for c in df.columns]
        if "sku_id" in cols or "period" in cols:
            return "uncleaned_sample"
        if "transaction_id" in cols or "transaction id" in cols:
            return "freshretail"
    return "freshretail"

# ----------------------------------------------------
# 2. Check Ingestion State (Active vs Inactive)
# ----------------------------------------------------
if "pipeline_results" not in st.session_state:
    
    # ----------------------------------------------------
    # Inactive State: Hero Header & File Upload Zone
    # ----------------------------------------------------
    st.markdown('<div id="home-section" class="section-anchor"></div>', unsafe_allow_html=True)
    
    # Render landing title and subtext
    render_hero()
    
    # Render uploader component
    uploaded_file = render_uploader()
    
    # ----------------------------------------------------
    # Why Data Cleaning Matters Section
    # ----------------------------------------------------
    # ----------------------------------------------------
    # Why Data Cleaning Matters Section
    # ----------------------------------------------------
    st.markdown('<div style="margin-top: 40px;"></div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([6, 5], gap="large")
    with col1:
        st.markdown("""
        <h2 style="font-size: 32px; font-weight: 700; color: #ffffff; margin-bottom: 20px; font-family: 'Plus Jakarta Sans', sans-serif;">
            Why Data Cleaning Matters
        </h2>
        <p style="font-size: 16px; color: #9ca3af; line-height: 1.7; margin-bottom: 20px; font-family: 'Manrope', sans-serif;">
            Every business decision depends on reliable data. Even small issues such as duplicate records, inconsistent date formats, missing values, or invalid references can lead to inaccurate reports, incorrect dashboards, and poor decision-making.
        </p>
        <p style="font-size: 16px; color: #9ca3af; line-height: 1.7; font-family: 'Manrope', sans-serif;">
            Our Intelligent Data Cleaning Pipeline automatically detects, validates, and corrects common data quality issues while maintaining a complete audit trail of every modification. The result is a clean, consistent dataset ready for analytics, reporting, or machine learning.
        </p>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown('<div style="margin-top: 25px;"></div>', unsafe_allow_html=True)
        st.image("assets/assets.png", width='stretch')
        
        # Captions below the assets.png image
        sub_col1, sub_col2 = st.columns([1, 1], gap="medium")
        with sub_col1:
            st.markdown("""
            <div style="text-align: center; font-family: 'Manrope', sans-serif; padding: 0 5px;">
                <div style="font-size: 15px; font-weight: 700; color: #ffffff; margin-bottom: 4px;">One messy sheet</div>
                <div style="font-size: 13px; color: #9ca3af; line-height: 1.4;">scattered tables, blanks, duplicates, mixed formats</div>
            </div>
            """, unsafe_allow_html=True)
        with sub_col2:
            st.markdown("""
            <div style="text-align: center; font-family: 'Manrope', sans-serif; padding: 0 5px;">
                <div style="font-size: 15px; font-weight: 700; color: #ffffff; margin-bottom: 4px;">One clean, tidy table</div>
                <div style="font-size: 13px; color: #9ca3af; line-height: 1.4;">+ a second sheet listing every issue found</div>
            </div>
            """, unsafe_allow_html=True)

    # ----------------------------------------------------
    # How the Pipeline Works Section
    # ----------------------------------------------------
    st.markdown('<div style="margin-top: 50px;"></div>', unsafe_allow_html=True)
    
    col_steps, col_flowchart = st.columns([5, 7], gap="large")
    with col_steps:
        st.markdown("""
        <div style="margin-bottom: 15px;">
            <span style="background: rgba(0, 176, 255, 0.12); color: #00b0ff; border: 1px solid rgba(0, 176, 255, 0.25); padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 600; letter-spacing: 0.8px; text-transform: uppercase;">
                Workflow Overview
            </span>
            <h2 style="font-size: 28px; font-weight: 700; margin: 8px 0 6px 0; color: #ffffff; letter-spacing: -0.5px; font-family: 'Plus Jakarta Sans', sans-serif;">
                How the Pipeline Works
            </h2>
            <h4 style="font-size: 15px; color: #9ca3af; font-weight: 500; font-family: 'Manrope', sans-serif; margin-bottom: 15px;">
                From Raw Data to Trusted Insights
            </h4>
        </div>
        
        <div class="pipeline-step-item" style="margin-bottom: 12px;">
            <div style="display: flex; align-items: flex-start; gap: 12px;">
                <span class="step-number" style="background: linear-gradient(135deg, #7c4dff 0%, #00b0ff 100%); color: #ffffff; width: 26px; height: 26px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 12px; flex-shrink: 0; box-shadow: 0 4px 8px rgba(124, 77, 255, 0.2); font-family: 'Plus Jakarta Sans', sans-serif;">
                    1
                </span>
                <div>
                    <h4 style="margin: 0 0 2px 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Upload Workbook</h4>
                    <p style="margin: 0; font-size: 12.5px; color: #9ca3af; line-height: 1.4; font-family: 'Manrope', sans-serif;">Import single or multi-sheet Excel workbooks.</p>
                </div>
            </div>
        </div>
        
        <div class="pipeline-step-item" style="margin-bottom: 12px;">
            <div style="display: flex; align-items: flex-start; gap: 12px;">
                <span class="step-number" style="background: linear-gradient(135deg, #7c4dff 0%, #00b0ff 100%); color: #ffffff; width: 26px; height: 26px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 12px; flex-shrink: 0; box-shadow: 0 4px 8px rgba(124, 77, 255, 0.2); font-family: 'Plus Jakarta Sans', sans-serif;">
                    2
                </span>
                <div>
                    <h4 style="margin: 0 0 2px 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Analyze Dataset</h4>
                    <p style="margin: 0; font-size: 12.5px; color: #9ca3af; line-height: 1.4; font-family: 'Manrope', sans-serif;">Profile columns, detect data types, identify missing values, duplicates, and inconsistencies.</p>
                </div>
            </div>
        </div>
        
        <div class="pipeline-step-item" style="margin-bottom: 12px;">
            <div style="display: flex; align-items: flex-start; gap: 12px;">
                <span class="step-number" style="background: linear-gradient(135deg, #7c4dff 0%, #00b0ff 100%); color: #ffffff; width: 26px; height: 26px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 12px; flex-shrink: 0; box-shadow: 0 4px 8px rgba(124, 77, 255, 0.2); font-family: 'Plus Jakarta Sans', sans-serif;">
                    3
                </span>
                <div>
                    <h4 style="margin: 0 0 2px 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Validate Relationships</h4>
                    <p style="margin: 0; font-size: 12.5px; color: #9ca3af; line-height: 1.4; font-family: 'Manrope', sans-serif;">Verify reference integrity across linked worksheets and lookup tables.</p>
                </div>
            </div>
        </div>
        
        <div class="pipeline-step-item" style="margin-bottom: 12px;">
            <div style="display: flex; align-items: flex-start; gap: 12px;">
                <span class="step-number" style="background: linear-gradient(135deg, #7c4dff 0%, #00b0ff 100%); color: #ffffff; width: 26px; height: 26px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 12px; flex-shrink: 0; box-shadow: 0 4px 8px rgba(124, 77, 255, 0.2); font-family: 'Plus Jakarta Sans', sans-serif;">
                    4
                </span>
                <div>
                    <h4 style="margin: 0 0 2px 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Apply Cleaning Rules</h4>
                    <p style="margin: 0; font-size: 12.5px; color: #9ca3af; line-height: 1.4; font-family: 'Manrope', sans-serif;">Standardize formats, normalize values, remove duplicates, and validate business rules.</p>
                </div>
            </div>
        </div>
        
        <div class="pipeline-step-item" style="margin-bottom: 12px;">
            <div style="display: flex; align-items: flex-start; gap: 12px;">
                <span class="step-number" style="background: linear-gradient(135deg, #7c4dff 0%, #00b0ff 100%); color: #ffffff; width: 26px; height: 26px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700; font-size: 12px; flex-shrink: 0; box-shadow: 0 4px 8px rgba(124, 77, 255, 0.2); font-family: 'Plus Jakarta Sans', sans-serif;">
                    5
                </span>
                <div>
                    <h4 style="margin: 0 0 2px 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Generate Reports</h4>
                    <p style="margin: 0; font-size: 12.5px; color: #9ca3af; line-height: 1.4; font-family: 'Manrope', sans-serif;">Export the cleaned workbook, issue log, and pipeline summary with complete traceability.</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with col_flowchart:
        st.markdown('<div style="margin-top: 55px;"></div>', unsafe_allow_html=True)
        st.image("assets/Workflowchart.png", width='stretch')

    # ----------------------------------------------------
    # What Gets Validated? Section
    # ----------------------------------------------------
    st.markdown('<div style="margin-top: 50px;"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="premium-card" style="padding: 35px; border-radius: 18px; background: rgba(22, 28, 45, 0.4); border: 1px solid rgba(255, 255, 255, 0.08); position: relative; z-index: 2;">
        <h2 style="font-size: 32px; font-weight: 700; color: #ffffff; margin: 0 0 25px 0; font-family: 'Plus Jakarta Sans', sans-serif; text-align: center; letter-spacing: -0.5px;">
            What Gets Validated?
        </h2>
        <div style="overflow-x: auto;">
            <table style="width: 100%; border-collapse: collapse; text-align: left; font-family: 'Manrope', sans-serif;">
                <thead>
                    <tr style="border-bottom: 2px solid rgba(255, 255, 255, 0.15);">
                        <th style="padding: 14px 16px; font-size: 15px; font-weight: 700; color: #ffffff; text-transform: uppercase; letter-spacing: 0.8px;">Validation</th>
                        <th style="padding: 14px 16px; font-size: 15px; font-weight: 700; color: #ffffff; text-transform: uppercase; letter-spacing: 0.8px;">Description</th>
                    </tr>
                </thead>
                <tbody>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff; width: 30%;">Duplicate Records</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Detects and removes duplicate entries</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff;">Missing Values</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Finds incomplete or empty fields</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff;">Date Formats</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Standardizes inconsistent date formats</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff;">Data Types</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Validates numeric, text, boolean, and date columns</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff;">Reference Integrity</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Validates linked sheets and lookup references</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff;">Business Rules</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Checks calculated values and custom rules</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff;">Text Normalization</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Removes extra spaces and standardizes text</td>
                    </tr>
                    <tr style="border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
                        <td style="padding: 16px; font-size: 15px; font-weight: 700; color: #00b0ff;">Category Consistency</td>
                        <td style="padding: 16px; font-size: 15px; color: #e5e7eb; line-height: 1.5;">Detects inconsistent naming and values</td>
                    </tr>
                </tbody>
            </table>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if uploaded_file:
        # Save uploaded file in temp folder
        temp_dir = os.path.join("outputs", "temp")
        os.makedirs(temp_dir, exist_ok=True)
        temp_path = os.path.join(temp_dir, uploaded_file.name)
        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
            
        st.session_state["uploaded_file_path"] = temp_path
        st.session_state["uploaded_file_name"] = uploaded_file.name
        # No rerun here to allow execution to flow to the processing block at the bottom!

else:
    # ----------------------------------------------------
    # Active State: Show Ingested Workbook Actions
    # ----------------------------------------------------
    res = st.session_state["pipeline_results"]
    
    # Delegate workspace layout and profiling elements to viewer
    render_dashboard(res, loader, clean_engine, val_engine, exporter, profiler)


# ----------------------------------------------------
# 3. Handle Ingestion Flow Trigger (Post-Upload Auto-run)
# ----------------------------------------------------
if "uploaded_file_path" in st.session_state and "pipeline_results" not in st.session_state:
    file_path = st.session_state["uploaded_file_path"]
    
    # Load workbook sheets
    sheets = loader.load_workbook(file_path)
    
    # Determine configuration profile dynamically
    detected_profile = detect_config_profile(sheets)
    st.session_state["active_profile_name"] = detected_profile
    
    # Re-initialize loading and validation engines with detected profile configuration
    config_path = os.path.join("config", "profiles", detected_profile)
    if not os.path.exists(config_path):
        config_path = os.path.join("config", detected_profile)
        
    loader = DatasetLoader(config_path)
    clean_engine = CleaningEngine(loader, logger)
    val_engine = ValidationEngine(loader, logger)
    profiler = Profiler(loader)
    exporter = Exporter(loader, logger)
    
    # Run pipeline
    raw_df = loader.prepare_target_data(sheets)
    
    cleaned_df = clean_engine.clean(raw_df)
    validated_df = val_engine.validate(cleaned_df, sheets)
    
    output_dir = "outputs"
    # Pass raw_df as the 4th parameter for in-place updates!
    clean_xlsx_path = exporter.export_excel(validated_df, file_path, output_dir, raw_df)
    issue_csv_path = exporter.export_issue_log(output_dir)
    
    logs_df = logger.to_dataframe()
    score_before = profiler.calculate_quality_score(len(raw_df), logs_df)
    
    raw_profile = profiler.profile_data(raw_df)
    clean_profile = profiler.profile_data(validated_df)
    
    unresolved_logs = logs_df[logs_df["Corrected Value"] == "Manual Review"]
    score_after = profiler.calculate_quality_score(len(validated_df), unresolved_logs)
    
    stats = {
        "run_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "execution_time_seconds": 1.25,
        "rows_processed": len(raw_df),
        "score_before": score_before,
        "score_after": score_after
    }
    
    summary_md_path = exporter.generate_summary_report(output_dir, stats)
    html_report_path = exporter.generate_html_report(output_dir, stats)
    
    st.session_state["pipeline_results"] = {
        "raw_df": raw_df,
        "cleaned_df": validated_df,
        "logs_df": logs_df,
        "stats": stats,
        "raw_profile": raw_profile,
        "clean_profile": clean_profile,
        "clean_xlsx_path": clean_xlsx_path,
        "issue_csv_path": issue_csv_path,
        "summary_md_path": summary_md_path,
        "html_report_path": html_report_path
    }
    st.rerun()
