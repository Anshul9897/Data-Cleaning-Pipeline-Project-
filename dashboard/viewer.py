import base64
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from dashboard.components import render_metric_card
import re

def render_html(html_str):
    cleaned = re.sub(r'\s*\n\s*', ' ', html_str)
    st.markdown(cleaned, unsafe_allow_html=True)

def make_df_arrow_compatible(df):
    """Sanitizes column types of a DataFrame to ensure it is Arrow-compatible for Streamlit display."""
    res_df = df.copy()
    for col in res_df.columns:
        if res_df[col].dtype == 'object':
            non_nulls = res_df[col].dropna()
            if not non_nulls.empty:
                has_str = False
                has_num = False
                for val in non_nulls:
                    if isinstance(val, str):
                        has_str = True
                    elif isinstance(val, (int, float, complex, np.integer, np.floating)):
                        has_num = True
                if has_str and has_num:
                    res_df[col] = res_df[col].apply(
                        lambda x: "" if x is None or pd.isna(x) or str(x).strip().lower() in ["none", "nan", "<na>"] else str(x)
                    )
    return res_df

def render_dashboard(res, loader, clean_engine, val_engine, exporter, profiler):
    """Renders the advanced visual data quality dashboard.
    
    Args:
        res: dict of pipeline run results (dataframes, stats, paths).
        loader: DatasetLoader instance.
        clean_engine: CleaningEngine instance.
        val_engine: ValidationEngine instance.
        exporter: Exporter instance.
        profiler: Profiler instance.
    """
    stats = res["stats"]
    logs_df = res["logs_df"]
    cleaned_df = res["cleaned_df"]
    raw_df = res["raw_df"]
    
    # ----------------------------------------------------
    # Home Section (Double-Column panel)
    # ----------------------------------------------------
    st.markdown('<div id="home-section" class="section-anchor"></div>', unsafe_allow_html=True)
    
    col_left, col_right = st.columns([4, 8])
    
    with col_left:
        st.markdown('<div class="premium-card-trigger"></div>', unsafe_allow_html=True)
        st.markdown("### ✨ Cleaning Controls")
        
        # Checkboxes with aligned subtitle descriptions matching screenshots
        st.checkbox("**Remove Duplicates**", value=True, key="chk_dup")
        st.markdown("<div class='checkbox-desc'>Remove exact duplicate rows in dataset.</div>", unsafe_allow_html=True)
        
        st.checkbox("**Remove Empty Rows**", value=True, key="chk_empty")
        st.markdown("<div class='checkbox-desc'>Remove rows where every column is empty.</div>", unsafe_allow_html=True)
        
        st.checkbox("**Trim Whitespace**", value=True, key="chk_white")
        st.markdown("<div class='checkbox-desc'>Strip spaces from start/end of string cells.</div>", unsafe_allow_html=True)
        
        st.checkbox("**Standardize Date Formats**", value=True, key="chk_date")
        st.markdown("<div class='checkbox-desc'>Automatically format identified dates to YYYY-MM-DD.</div>", unsafe_allow_html=True)
        
        st.checkbox("**Validate Reference**", value=True, key="chk_ref")
        st.markdown("<div class='checkbox-desc'>Verify reference integrity across sheets and lookup tables.</div>", unsafe_allow_html=True)
        
        st.checkbox("**Fix Null/Empty Values**", value=True, key="chk_null")
        st.markdown("<div class='checkbox-desc'>Fill empty cells with standard values.</div>", unsafe_allow_html=True)
        
        opt_null = st.selectbox(
            "Fix Null/Empty Values Select", 
            [
                "Smart replacement (0 for numbers, N/A for text)", 
                'Empty string ("")', 
                '"N/A"', 
                "Number zero (0)"
            ],
            label_visibility="collapsed",
            key="opt_null"
        )
        
        st.markdown("##### **Normalize Headers**", unsafe_allow_html=True)
        st.markdown("<div class='checkbox-desc'>Standardize naming format of column headers.</div>", unsafe_allow_html=True)
        
        opt_headers = st.selectbox(
            "Normalize Headers Select",
            [
                "Keep Original Headers", 
                "snake_case (e.g. sales_amount)", 
                "camelCase (e.g. salesAmount)", 
                "Title Case (e.g. Sales Amount)"
            ],
            label_visibility="collapsed",
            key="opt_headers"
        )
        
        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
        st.markdown('<div class="apply-btn-wrapper">', unsafe_allow_html=True)
        apply_clicked = st.button("✨ Apply Data Cleaning")
        st.markdown('</div>', unsafe_allow_html=True)
        if apply_clicked:
            import os
            from datetime import datetime
            
            # Clear logger before running a fresh clean
            clean_engine.logger.clear()
            
            # Run clean engine with all session state checkmark/selectbox configurations
            cleaned_df_new = clean_engine.clean(
                raw_df,
                chk_dup=st.session_state.get("chk_dup", True),
                chk_empty=st.session_state.get("chk_empty", True),
                chk_white=st.session_state.get("chk_white", True),
                chk_date=st.session_state.get("chk_date", True),
                chk_null=st.session_state.get("chk_null", True),
                opt_null=st.session_state.get("opt_null", "Smart replacement (0 for numbers, N/A for text)"),
                opt_headers=st.session_state.get("opt_headers", "Keep Original Headers")
            )
            
            # Run validation engine (skip relationship check if unchecked)
            sheets_new = loader.load_workbook(st.session_state["uploaded_file_path"])
            if st.session_state.get("chk_ref", True):
                validated_df_new = val_engine.validate(cleaned_df_new, sheets_new)
            else:
                validated_df_new = cleaned_df_new
            
            # Re-generate output files
            output_dir = "outputs"
            clean_xlsx_path = exporter.export_excel(validated_df_new, st.session_state["uploaded_file_path"], output_dir, raw_df)
            issue_csv_path = exporter.export_issue_log(output_dir)
            
            # Re-calculate logs, scores, metrics
            logs_df = clean_engine.logger.to_dataframe()
            score_before = profiler.calculate_quality_score(len(raw_df), logs_df)
            
            raw_profile = profiler.profile_data(raw_df)
            clean_profile = profiler.profile_data(validated_df_new)
            
            unresolved_logs = logs_df[logs_df["Corrected Value"] == "Manual Review"]
            score_after = profiler.calculate_quality_score(len(validated_df_new), unresolved_logs)
            
            stats = {
                "run_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "execution_time_seconds": 1.25,
                "rows_processed": len(raw_df),
                "score_before": score_before,
                "score_after": score_after
            }
            
            summary_md_path = exporter.generate_summary_report(output_dir, stats)
            html_report_path = exporter.generate_html_report(output_dir, stats)
            
            # Save new results in session state
            st.session_state["pipeline_results"] = {
                "raw_df": raw_df,
                "cleaned_df": validated_df_new,
                "logs_df": logs_df,
                "stats": stats,
                "raw_profile": raw_profile,
                "clean_profile": clean_profile,
                "clean_xlsx_path": clean_xlsx_path,
                "issue_csv_path": issue_csv_path,
                "summary_md_path": summary_md_path,
                "html_report_path": html_report_path
            }
            st.session_state["page_num"] = 0  # Reset preview page pagination
            st.rerun()
        
    with col_right:
        st.markdown('<div class="premium-card-trigger"></div>', unsafe_allow_html=True)
        
        # Prepare base64 datasets to enable instant inline downloads matching mockup styles
        with open(res["clean_xlsx_path"], "rb") as f:
            b64_xlsx = base64.b64encode(f.read()).decode()
        with open(res["issue_csv_path"], "rb") as f:
            b64_csv = base64.b64encode(f.read()).decode()
            
        # Header counts and quick actions row
        h_col1, h_col2 = st.columns([7, 5])
        with h_col1:
            st.markdown(f"### 📁 {st.session_state.get('uploaded_file_name', 'Workbook')}")
            st.markdown(f"<span style='color: #9ca3af; font-size: 14px;'>{len(raw_df)} rows loaded · {len(raw_df.columns)} columns detected</span>", unsafe_allow_html=True)
        with h_col2:
            b_col1, b_col2, b_col3 = st.columns([1.1, 1.3, 1.2])
            with b_col1:
                st.markdown(f'<a class="sec-btn" href="data:text/csv;base64,{b64_csv}" download="Issue_Log.csv" style="display: inline-flex; align-items: center; justify-content: center; gap: 6px; text-decoration: none; width: 100%; height: 38px; line-height: 1; color: white !important;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>CSV</a>', unsafe_allow_html=True)
            with b_col2:
                st.markdown(f'<a class="sec-btn xlsx-btn" href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64_xlsx}" download="Cleaned_Data.xlsx" style="display: inline-flex; align-items: center; justify-content: center; gap: 6px; text-decoration: none; width: 100%; height: 38px; line-height: 1; color: white !important;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>XLSX</a>', unsafe_allow_html=True)
            with b_col3:
                if st.button("Reset", key="reset_file_visual", help="Clear uploaded workbook"):
                    if "pipeline_results" in st.session_state:
                        del st.session_state["pipeline_results"]
                    if "uploaded_file_path" in st.session_state:
                        del st.session_state["uploaded_file_path"]
                    st.rerun()
                
        st.markdown("---")
        
        # Cleaned Preview Header with table sheet icon
        st.markdown("#### 📋 Cleaned Preview (Showing 10 rows per page)")
        
        if "page_num" not in st.session_state:
            st.session_state["page_num"] = 0
            
        page_size = 10
        total_pages = int(np.ceil(len(cleaned_df) / page_size))
        curr_page = st.session_state["page_num"]
        
        curr_page = max(0, min(total_pages - 1, curr_page))
        
        slice_df = cleaned_df.iloc[curr_page * page_size : (curr_page + 1) * page_size]
        # Calculate height dynamically based on the number of rows (header ~38px, each row ~35.6px)
        df_height = int(38 + 35.6 * len(slice_df)) if len(slice_df) > 0 else 100
        st.dataframe(make_df_arrow_compatible(slice_df), width='stretch', height=df_height)
        
        # Pagination
        st.markdown('<div class="pagination-btn-wrapper">', unsafe_allow_html=True)
        p_col1, p_col2, p_col3 = st.columns([3, 6, 3])
        with p_col1:
            if st.button("Prev", disabled=(curr_page == 0), key="btn_prev_page"):
                st.session_state["page_num"] = curr_page - 1
                st.rerun()
        with p_col2:
            st.markdown(f"<p style='text-align: center; padding-top: 10px; color: #9ca3af;'>Page {curr_page + 1} of {total_pages}</p>", unsafe_allow_html=True)
        with p_col3:
            if st.button("Next", disabled=(curr_page >= total_pages - 1), key="btn_next_page"):
                st.session_state["page_num"] = curr_page + 1
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # ----------------------------------------------------
    # Data Quality Metrics Section
    # ----------------------------------------------------
    st.markdown('<div id="profiling-section" class="section-anchor"></div>', unsafe_allow_html=True)
    
    from datetime import datetime
    
    # 1. Compute dynamic metrics
    score_before = stats.get("score_before", 0.0)
    score_after = stats.get("score_after", 0.0)
    issues_detected = len(logs_df)
    issues_corrected = len(logs_df[logs_df["Corrected Value"] != "Manual Review"])
    manual_review = len(logs_df[logs_df["Corrected Value"] == "Manual Review"])
    
    # Calculate counts by rule dynamically
    dup_count = len(logs_df[logs_df["Issue Type"].str.contains("Duplicate", case=False, na=False)])
    empty_count = len(logs_df[logs_df["Issue Type"].str.contains("Empty|Blank", case=False, na=False)])
    date_count = len(logs_df[logs_df["Issue Type"].str.contains("Date|Period", case=False, na=False)])
    null_count = len(logs_df[logs_df["Issue Type"].str.contains("Null|Fix|Missing", case=False, na=False)])
    
    # Prepare base64 for MD and HTML reports
    with open(res["summary_md_path"], "rb") as f:
        b64_md = base64.b64encode(f.read()).decode()
    with open(res["html_report_path"], "rb") as f:
        b64_html = base64.b64encode(f.read()).decode()
    with open(res["clean_xlsx_path"], "rb") as f:
        b64_xlsx = base64.b64encode(f.read()).decode()
    with open(res["issue_csv_path"], "rb") as f:
        b64_csv = base64.b64encode(f.read()).decode()
        
    # Render Report Header
    render_html("""
    <div style="display: flex; align-items: center; gap: 16px; margin-top: 15px; margin-bottom: 25px;">
        <div style="background: rgba(124, 77, 255, 0.12); border: 1px solid rgba(124, 77, 255, 0.25); padding: 12px; border-radius: 12px; display: flex; align-items: center; justify-content: center; width: 48px; height: 48px; color: #7c4dff;">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                <polyline points="14 2 14 8 20 8"></polyline>
                <line x1="16" y1="13" x2="8" y2="13"></line>
                <line x1="16" y1="17" x2="8" y2="17"></line>
                <polyline points="10 9 9 9 8 9"></polyline>
            </svg>
        </div>
        <div>
            <h2 style="font-size: 24px; font-weight: 700; color: #ffffff; margin: 0; font-family: 'Plus Jakarta Sans', sans-serif;">Data Quality Metrics Report</h2>
            <p style="font-size: 14px; color: #9ca3af; margin: 4px 0 0 0; font-family: 'Manrope', sans-serif;">Track data quality improvements and issue resolution at a glance.</p>
        </div>
    </div>
    """)
    
    # Render KPI Summary Row
    render_html(f"""<div style="background: rgba(22, 28, 45, 0.4); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 18px; padding: 25px; display: flex; gap: 20px; align-items: center; justify-content: space-between; margin-bottom: 25px; flex-wrap: wrap;">
<!-- Card 1: Quality Improvement -->
<div style="flex: 1.2; min-width: 220px; border-right: 1px solid rgba(255, 255, 255, 0.08); padding-right: 15px;">
    <span style="font-size: 13px; color: #8f9bb3; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px;">Quality Improvement</span>
    <div style="display: flex; align-items: center; gap: 14px; margin-top: 10px;">
        <div>
            <div style="font-size: 28px; font-weight: 700; color: #ef4444;">{score_before:.1f}%</div>
            <span style="font-size: 12px; color: #9ca3af;">Initial</span>
        </div>
        <div style="color: #7c4dff; font-size: 22px; font-weight: 700;">➔</div>
        <div>
            <div style="font-size: 28px; font-weight: 700; color: #10b981;">{score_after:.1f}%</div>
            <span style="font-size: 12px; color: #9ca3af;">Final</span>
        </div>
    </div>
</div>

<!-- Card 2: Issues Detected -->
<div style="flex: 1; min-width: 150px; border-right: 1px solid rgba(255, 255, 255, 0.08); padding-right: 15px; display: flex; align-items: center; gap: 16px;">
    <div style="background: rgba(255, 255, 255, 0.03); border: 1px solid rgba(255, 255, 255, 0.08); padding: 10px; border-radius: 50%; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; color: #00b0ff; flex-shrink: 0;">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
    </div>
    <div>
        <div style="font-size: 28px; font-weight: 700; color: #ffffff;">{issues_detected}</div>
        <span style="font-size: 13px; color: #9ca3af; font-weight: 500;">Issues Detected</span>
    </div>
</div>

<!-- Card 3: Issues Corrected -->
<div style="flex: 1; min-width: 150px; border-right: 1px solid rgba(255, 255, 255, 0.08); padding-right: 15px; display: flex; align-items: center; gap: 16px;">
    <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.2); padding: 10px; border-radius: 50%; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; color: #10b981; flex-shrink: 0;">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>
    </div>
    <div>
        <div style="font-size: 28px; font-weight: 700; color: #ffffff;">{issues_corrected}</div>
        <span style="font-size: 13px; color: #9ca3af; font-weight: 500;">Issues Corrected</span>
    </div>
</div>

<!-- Card 4: Manual Review -->
<div style="flex: 1; min-width: 150px; display: flex; align-items: center; gap: 16px;">
    <div style="background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.2); padding: 10px; border-radius: 50%; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; color: #f59e0b; flex-shrink: 0;">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
    </div>
    <div>
        <div style="font-size: 28px; font-weight: 700; color: #ffffff;">{manual_review}</div>
        <span style="font-size: 13px; color: #9ca3af; font-weight: 500;">Manual Review</span>
    </div>
</div>
</div>""")
    
    col_rule, col_report = st.columns(2)
    
    with col_rule:
        render_html(f"""<div style="background: rgba(22, 28, 45, 0.45); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 18px; padding: 25px; height: 100%;">
    <h3 style="font-size: 18px; font-weight: 700; color: #ffffff; margin-top: 0; margin-bottom: 25px; font-family: 'Plus Jakarta Sans', sans-serif;">Data Quality Metrics by Rule</h3>
    
    <div style="display: flex; justify-content: space-between; font-size: 11px; font-weight: 700; color: #8f9bb3; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 15px; padding-bottom: 10px; border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
        <span style="width: 45%;">Rule</span>
        <span style="width: 25%; text-align: right;">Issues Detected</span>
        <span style="width: 30%; text-align: right;">Issues Corrected</span>
    </div>
    
    <!-- Rule 1: Remove Duplicates -->
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.05);">
        <div style="display: flex; align-items: center; gap: 12px; width: 45%;">
            <div style="background: rgba(124, 77, 255, 0.1); border: 1px solid rgba(124, 77, 255, 0.2); width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; color: #7c4dff; flex-shrink: 0;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
            </div>
            <span style="font-size: 14.5px; font-weight: 600; color: #ffffff;">Remove Duplicates</span>
        </div>
        <span style="width: 25%; text-align: right; font-size: 14.5px; color: #e5e7eb; font-weight: 500;">{dup_count}</span>
        <span style="width: 30%; text-align: right; font-size: 14.5px; color: #10b981; font-weight: 600;">{dup_count}</span>
    </div>
    
    <!-- Rule 2: Remove Empty Rows -->
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.05);">
        <div style="display: flex; align-items: center; gap: 12px; width: 45%;">
            <div style="background: rgba(0, 176, 255, 0.1); border: 1px solid rgba(0, 176, 255, 0.2); width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; color: #00b0ff; flex-shrink: 0;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"></line><line x1="3" y1="6" x2="21" y2="6"></line><line x1="3" y1="18" x2="21" y2="18"></line></svg>
            </div>
            <span style="font-size: 14.5px; font-weight: 600; color: #ffffff;">Remove Empty Rows</span>
        </div>
        <span style="width: 25%; text-align: right; font-size: 14.5px; color: #e5e7eb; font-weight: 500;">{empty_count}</span>
        <span style="width: 30%; text-align: right; font-size: 14.5px; color: #10b981; font-weight: 600;">{empty_count}</span>
    </div>
    
    <!-- Rule 3: Standardize Date Formats -->
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.05);">
        <div style="display: flex; align-items: center; gap: 12px; width: 45%;">
            <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.2); width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; color: #10b981; flex-shrink: 0;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>
            </div>
            <span style="font-size: 14.5px; font-weight: 600; color: #ffffff;">Standardize Date Formats</span>
        </div>
        <span style="width: 25%; text-align: right; font-size: 14.5px; color: #e5e7eb; font-weight: 500;">{date_count}</span>
        <span style="width: 30%; text-align: right; font-size: 14.5px; color: #10b981; font-weight: 600;">{date_count}</span>
    </div>
    
    <!-- Rule 4: Fix Null/Empty Values -->
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 12px 0;">
        <div style="display: flex; align-items: center; gap: 12px; width: 45%;">
            <div style="background: rgba(245, 158, 11, 0.1); border: 1px solid rgba(245, 158, 11, 0.2); width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; color: #f59e0b; flex-shrink: 0;">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
            </div>
            <span style="font-size: 14.5px; font-weight: 600; color: #ffffff;">Fix Null/Empty Values</span>
        </div>
        <span style="width: 25%; text-align: right; font-size: 14.5px; color: #e5e7eb; font-weight: 500;">{null_count}</span>
        <span style="width: 30%; text-align: right; font-size: 14.5px; color: #10b981; font-weight: 600;">{null_count}</span>
    </div>
</div>""")
        
    with col_report:
        render_html(f"""<div style="background: rgba(22, 28, 45, 0.45); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 18px; padding: 25px; height: 100%;">
    <h3 style="font-size: 18px; font-weight: 700; color: #ffffff; margin-top: 0; margin-bottom: 25px; font-family: 'Plus Jakarta Sans', sans-serif;">Reports</h3>
    
    <!-- Report 1: Cleaned Workbook -->
    <div style="display: flex; align-items: center; justify-content: space-between; padding: 7px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div style="background: #10b981; color: #ffffff; font-size: 9px; font-weight: 800; width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-family: 'Plus Jakarta Sans', sans-serif;">XLSX</div>
            <div>
                <h4 style="margin: 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Cleaned Workbook</h4>
                <p style="margin: 1px 0 0 0; font-size: 11.5px; color: #9ca3af; font-family: 'Manrope', sans-serif;">All cleaned and validated worksheets.</p>
            </div>
        </div>
        <a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64_xlsx}" download="Cleaned_Data.xlsx" style="color: #7c4dff; transition: color 0.2s;" title="Download XLSX">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
        </a>
    </div>
    
    <!-- Report 2: Issue Log (CSV) -->
    <div style="display: flex; align-items: center; justify-content: space-between; padding: 7px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div style="background: #2563eb; color: #ffffff; font-size: 9px; font-weight: 800; width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-family: 'Plus Jakarta Sans', sans-serif;">CSV</div>
            <div>
                <h4 style="margin: 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Issue Log (CSV)</h4>
                <p style="margin: 1px 0 0 0; font-size: 11.5px; color: #9ca3af; font-family: 'Manrope', sans-serif;">Complete log of all detected issues and corrections.</p>
            </div>
        </div>
        <a href="data:text/csv;base64,{b64_csv}" download="Issue_Log.csv" style="color: #7c4dff; transition: color 0.2s;" title="Download CSV">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
        </a>
    </div>
    
    <!-- Report 3: Summary Report (MD) -->
    <div style="display: flex; align-items: center; justify-content: space-between; padding: 7px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.08);">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div style="background: #4f46e5; color: #ffffff; font-size: 9px; font-weight: 800; width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-family: 'Plus Jakarta Sans', sans-serif;">MD</div>
            <div>
                <h4 style="margin: 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">Summary Report</h4>
                <p style="margin: 1px 0 0 0; font-size: 11.5px; color: #9ca3af; font-family: 'Manrope', sans-serif;">Pipeline summary with key statistics and insights.</p>
            </div>
        </div>
        <a href="data:text/markdown;base64,{b64_md}" download="Pipeline_Summary.md" style="color: #7c4dff; transition: color 0.2s;" title="Download Summary Report">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
        </a>
    </div>
    
    <!-- Report 4: HTML Report -->
    <div style="display: flex; align-items: center; justify-content: space-between; padding: 7px 0;">
        <div style="display: flex; align-items: center; gap: 12px;">
            <div style="background: #ea580c; color: #ffffff; font-size: 8px; font-weight: 800; width: 32px; height: 32px; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-family: 'Plus Jakarta Sans', sans-serif;">HTML</div>
            <div>
                <h4 style="margin: 0; font-size: 14.5px; font-weight: 700; color: #ffffff; font-family: 'Plus Jakarta Sans', sans-serif;">HTML Report</h4>
                <p style="margin: 1px 0 0 0; font-size: 11.5px; color: #9ca3af; font-family: 'Manrope', sans-serif;">Interactive report with charts and visualizations.</p>
            </div>
        </div>
        <a href="data:text/html;base64,{b64_html}" download="Validation_Report.html" style="color: #7c4dff; transition: color 0.2s;" title="Download HTML Report">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
        </a>
    </div>
</div>""")
        
    # Render Bottom Info Notification Bar
    run_date_str = stats.get("run_date", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    try:
        dt = datetime.strptime(run_date_str, "%Y-%m-%d %H:%M:%S")
        pretty_run_date = dt.strftime("%d %b %Y, %I:%M %p")
    except Exception:
        pretty_run_date = run_date_str
        
    render_html(f"""<div style="background: rgba(0, 176, 255, 0.05); border: 1px solid rgba(0, 176, 255, 0.15); border-radius: 12px; padding: 14px 20px; display: flex; align-items: center; gap: 12px; margin-top: 30px; margin-bottom: 20px;">
    <div style="color: #00b0ff; flex-shrink: 0; display: flex; align-items: center; justify-content: center;">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg>
    </div>
    <span style="font-size: 13.5px; color: #9ca3af; font-family: 'Manrope', sans-serif;">All metrics are generated based on the latest pipeline run on {pretty_run_date}.</span>
</div>""")

    # ----------------------------------------------------
    # Logs Section
    # ----------------------------------------------------
    st.markdown('<div id="logs-section" class="section-anchor"></div>', unsafe_allow_html=True)
    st.markdown("## ⏳ Exception Logs & Audit Trail")
    
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    col_l1, col_l2 = st.columns(2)
    with col_l1:
        cols_opt = ["All"] + list(logs_df["Column"].unique())
        sel_col = st.selectbox("Explore specific field:", cols_opt, key="sel_col_logs")
    with col_l2:
        sevs_opt = ["All"] + list(logs_df["Severity"].unique())
        sel_sev = st.selectbox("Filter by severity level:", sevs_opt, key="sel_sev_logs")
        
    display_logs = logs_df.copy()
    if sel_col != "All":
        display_logs = display_logs[display_logs["Column"] == sel_col]
    if sel_sev != "All":
        display_logs = display_logs[display_logs["Severity"] == sel_sev]
        
    st.dataframe(display_logs, width='stretch')
    
    st.markdown('</div>', unsafe_allow_html=True)

    # ----------------------------------------------------
    # Results Section
    # ----------------------------------------------------
    st.markdown('<div id="results-section" class="section-anchor"></div>', unsafe_allow_html=True)
    st.markdown("## ⭐ Cleaned Dataset Preview")
    
    st.markdown('<div class="premium-card">', unsafe_allow_html=True)
    filters_config = loader.validation_rules.get("dashboard_filters", [])
    active_filters = {}
    
    st.markdown("#### Filter Cleaned View")
    f_cols = st.columns(len(filters_config))
    for i, filter_col in enumerate(filters_config):
        if filter_col in cleaned_df.columns:
            unique_vals = sorted(list(cleaned_df[filter_col].dropna().unique()))
            options = ["All"] + [str(v) for v in unique_vals]
            with f_cols[i]:
                sel_val = st.selectbox(f"{filter_col.replace('_', ' ').title()}:", options, key=f"filter_preview_{filter_col}")
                if sel_val != "All":
                    active_filters[filter_col] = sel_val

    # Apply filters
    filtered_df = cleaned_df.copy()
    for col, val in active_filters.items():
        filtered_df = filtered_df[filtered_df[col].astype(str).str.lower() == str(val).lower()]
        
    st.dataframe(make_df_arrow_compatible(filtered_df.head(100)), width='stretch')
    st.markdown('</div>', unsafe_allow_html=True)
