def get_css_markup():
    """Returns the CSS stylesheet markup for the dashboard."""
    return """
<style>
    /* Google Fonts: Plus Jakarta Sans for Headings, Manrope for Body */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=Manrope:wght@300;400;500;600;700;800&display=swap');
    
    /* Strict unified background styling across all outer container layers to resolve zoom-out seams */
    html, body, [class*="css"], .stApp, 
    div[data-testid="stAppViewContainer"], 
    div[data-testid="stMainViewContainer"], 
    div[data-testid="stMain"],
    section[data-testid="stSidebar"],
    div[data-testid="stAppViewBlockContainer"],
    section.main,
    .main {
        font-family: 'Manrope', sans-serif !important;
        background-color: #080c10 !important;
        background: #080c10 !important;
        color: #f3f4f6 !important;
        -ms-overflow-style: none !important;  /* IE and Edge */
        scrollbar-width: none !important;  /* Firefox */
    }
    
    /* Hide scrollbars for Chrome, Safari and Opera */
    ::-webkit-scrollbar {
        display: none !important;
    }
    
    h1, h2, h3, h4, h5, h6, .logo-text, .nav-link {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    
    /* Hide Streamlit default header */
    header[data-testid="stHeader"] {
        display: none !important;
    }
    
    /* Centered max-width block container to prevent scattering on zoom out */
    .main .block-container {
        max-width: 1200px !important;
        margin: 0 auto !important;
        padding-top: 10px !important;
        padding-bottom: 80px !important;
        padding-left: 20px !important;
        padding-right: 20px !important;
    }
    
    /* Sticky Top Navigation Bar */
    .sticky-nav {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        background-color: rgba(8, 12, 16, 0.85);
        backdrop-filter: blur(16px);
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        padding: 18px 60px;
        z-index: 9999;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .sticky-nav .logo-text {
        font-weight: 700;
        font-size: 22px;
        background: linear-gradient(135deg, #7c4dff 0%, #00b0ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 0.5px;
    }
    .sticky-nav .nav-links {
        display: flex;
        gap: 30px;
        margin-left: auto;
        margin-right: 20px;
    }
    .sticky-nav .nav-link {
        color: #9ca3af;
        text-decoration: none;
        font-weight: 600;
        font-size: 14px;
        transition: color 0.2s ease, text-shadow 0.2s ease;
    }
    .sticky-nav .nav-link:hover, .sticky-nav .nav-link:active {
        color: #ffffff !important;
        text-shadow: 0 0 8px rgba(255, 255, 255, 0.6);
    }
    
    /* Bottom Floating Action Bar */
    .bottom-bar {
        position: fixed;
        bottom: 25px;
        left: 50%;
        transform: translateX(-50%);
        background-color: rgba(22, 28, 45, 0.85);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 40px;
        padding: 12px 30px;
        z-index: 9999;
        display: flex;
        gap: 25px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
    }
    .bar-btn {
        color: #9ca3af;
        font-size: 20px;
        text-decoration: none;
        transition: transform 0.2s ease, color 0.2s ease;
    }
    .bar-btn:hover {
        transform: scale(1.25);
        color: #7c4dff;
    }
    
    /* Premium Central Glow Background Overlay - covers full screen uniformly */
    .radial-glow {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        background: radial-gradient(circle at 50% 40%, rgba(124, 77, 255, 0.08) 0%, rgba(0, 176, 255, 0.03) 60%, rgba(8, 12, 16, 0) 100%);
        pointer-events: none;
        z-index: 0;
    }
    
    /* Custom Card Style (Glassmorphism) */
    .premium-card,
    div[data-testid="column"]:has(.premium-card-trigger) {
        background: rgba(22, 28, 45, 0.55) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        padding: 25px !important;
        border-radius: 18px !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2) !important;
        margin-bottom: 24px !important;
        position: relative !important;
        z-index: 2 !important;
        /* Prevent columns from stretching to match taller columns in the row */
        align-self: flex-start !important;
    }
    .premium-card-trigger {
        display: none !important;
    }
    .premium-card h3 {
        color: #9ca3af;
        font-size: 14px;
        margin: 0 0 10px 0;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    .premium-card .value {
        color: #ffffff;
        font-size: 32px;
        font-weight: 700;
        margin: 0;
    }
    
    /* Checkbox description text indentation helper */
    .checkbox-desc {
        margin-left: 28px;
        margin-top: -12px;
        margin-bottom: 16px;
        font-size: 12.5px;
        color: #8f9bb3;
        line-height: 1.4;
    }
    
    /* Change checked checkboxes color to brand blue */
    div[data-testid="stCheckbox"] input[type="checkbox"]:checked + div,
    div[data-testid="stCheckbox"] input[type="checkbox"]:checked ~ div,
    div[data-testid="stCheckbox"] div[role="checkbox"][aria-checked="true"] > div,
    div[data-testid="stCheckbox"] [data-baseweb="checkbox"] > div:first-child {
        background-color: #00b0ff !important;
        border-color: #00b0ff !important;
        background: #00b0ff !important;
    }
    
    /* Custom Reset Button styling (matches mockup, with mild red hover) */
    div.stButton > button[key*="reset_file_visual"] {
        background-color: #1e2430 !important;
        border: 1px solid #2e374a !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 6px 16px !important;
        font-size: 14px !important;
        width: auto !important;
        height: auto !important;
        box-shadow: none !important;
        transform: none !important;
        transition: background-color 0.2s, color 0.2s, border-color 0.2s !important;
    }
    div.stButton > button[key*="reset_file_visual"]:hover {
        background-color: rgba(239, 68, 68, 0.12) !important;
        color: #ef4444 !important;
        border-color: rgba(239, 68, 68, 0.4) !important;
    }
    
    /* ===================================================
       CUSTOM DASHED UPLOADER CARD WITH CLICK OVERLAY
       =================================================== */
    .custom-uploader-card {
        position: relative !important;
        background-color: rgba(22, 28, 45, 0.3) !important;
        border: 2px dashed rgba(124, 77, 255, 0.25) !important;
        border-radius: 24px !important;
        height: 290px !important;
        box-sizing: border-box !important;
        padding: 40px 30px !important;
        text-align: center !important;
        max-width: 700px !important;
        margin: 20px auto 0 auto !important; /* Set to 0 since uploader pulls over it */
        z-index: 2 !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    .custom-uploader-card:hover {
        border-color: #7c4dff !important;
        box-shadow: 0 0 25px rgba(124, 77, 255, 0.15) !important;
    }
    .custom-uploader-visuals {
        pointer-events: none !important;
    }
    .custom-uploader-img {
        width: 76px !important;
        height: 76px !important;
        margin: 0 auto 15px auto !important;
        display: block !important;
    }
    .custom-uploader-card h3 {
        font-size: 20px !important;
        font-weight: 700 !important;
        color: #ffffff !important;
        margin-bottom: 8px !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }
    .custom-uploader-card p {
        font-size: 14px !important;
        color: #9ca3af !important;
        margin-bottom: 12px !important;
        line-height: 1.5 !important;
        font-family: 'Manrope', sans-serif !important;
    }
    .custom-uploader-link {
        font-size: 14px !important;
        color: #00b0ff !important;
        text-decoration: underline !important;
        font-weight: 500 !important;
        font-family: 'Manrope', sans-serif !important;
    }
    
    /* Overlay and hide native file uploader widget to cover the entire card */
    div[data-testid="stFileUploader"] {
        position: relative !important;
        margin: 0 auto !important;
        margin-top: -290px !important; /* Pull widget up directly on top of card */
        max-width: 700px !important;
        height: 290px !important;
        opacity: 0.001 !important; /* Completely transparent */
        z-index: 10 !important;
        cursor: pointer !important;
    }
    
    /* Make the dropzone fill the entire 290px height and width of the uploader card */
    div[data-testid="stFileUploader"] section,
    div[data-testid="stFileUploader"] [data-testid*="Dropzone"] {
        position: absolute !important;
        top: 0 !important;
        left: 0 !important;
        width: 100% !important;
        height: 290px !important;
        border: none !important;
        background-color: transparent !important;
        padding: 0 !important;
        z-index: 12 !important;
        cursor: pointer !important;
    }
    
    /* Premium Violet-Purple buttons styling (from Image 2) */
    .apply-btn-wrapper button,
    .pagination-btn-wrapper button {
        background: linear-gradient(135deg, #a78bfa 0%, #7c3aed 100%) !important;
        color: #080c10 !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 10px 24px !important;
        font-size: 15px !important;
        box-shadow: 0 4px 15px rgba(124, 77, 255, 0.25) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, background-color 0.2s !important;
        width: 100% !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 8px !important;
    }
    .apply-btn-wrapper button:hover,
    .pagination-btn-wrapper button:hover {
        background: linear-gradient(135deg, #c084fc 0%, #9333ea 100%) !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(124, 77, 255, 0.35) !important;
        color: #080c10 !important;
    }
    .apply-btn-wrapper button:active,
    .pagination-btn-wrapper button:active {
        transform: translateY(0) !important;
    }
    .apply-btn-wrapper button:disabled,
    .pagination-btn-wrapper button:disabled {
        background: #1e2430 !important;
        color: #4b5563 !important;
        border: 1px solid #2e374a !important;
        box-shadow: none !important;
        transform: none !important;
        cursor: not-allowed !important;
    }
    
    /* Ensure right side button alignments inside columns */
    .pagination-btn-wrapper button {
        width: auto !important;
        min-width: 90px !important;
    }
    
    /* Small secondary buttons (CSV, XLSX) */
    .sec-btn-container {
        display: flex;
        gap: 10px;
        justify-content: flex-end;
    }
    .sec-btn {
        background-color: #1e2430;
        border: 1px solid #2e374a;
        color: white;
        padding: 6px 14px;
        border-radius: 8px;
        text-decoration: none;
        font-size: 14px;
        transition: background-color 0.2s;
    }
    .sec-btn:hover {
        background-color: #2e374a;
        color: white !important;
    }
    .xlsx-btn {
        background: linear-gradient(135deg, #7c4dff 0%, #00b0ff 100%) !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(124, 77, 255, 0.25) !important;
        color: white !important;
    }
    
    /* Spacing gap margins */
    .top-margin-fixer {
        margin-top: 00px;
    }
    
    /* Style Streamlit selectboxes to look like classic dropdowns, not text input bars */
    div[data-testid="stSelectbox"] input {
        caret-color: transparent !important;
        cursor: pointer !important;
    }
    div[data-testid="stSelectbox"] div[role="combobox"] {
        cursor: pointer !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] {
        cursor: pointer !important;
    }
</style>
"""
