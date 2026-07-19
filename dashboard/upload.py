import os
import base64
import streamlit as st

def get_base64_icon():
    """Retrieves the clean base64 string for the upload icon."""
    # Priority 1: assets/Uploader.png
    uploader_path = os.path.join("assets", "Uploader.png")
    if os.path.exists(uploader_path):
        with open(uploader_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
            
    # Priority 2: assets/image.png
    image_path = os.path.join("assets", "image.png")
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
            
    # Priority 3: original b64.txt
    if os.path.exists("b64.txt"):
        with open("b64.txt", "r") as f:
            return f.read().strip()
    return ""

def render_uploader():
    """Renders the custom uploader card visually and lays the uploader overlay on top."""
    b64_icon = get_base64_icon()
    
    # Render all custom card HTML inside a single markdown call so they remain nested
    st.markdown(f"""
    <div class="custom-uploader-card">
        <div class="custom-uploader-visuals">
            <img src="data:image/png;base64,{b64_icon}" class="custom-uploader-img" />
            <h3>Upload Spreadsheet for Cleaning</h3>
            <p>Drag & drop Excel (.xlsx, .xls) or CSV files here.<br>Processing runs 100% in-browser.</p>
            <span class="custom-uploader-link">click to browse files</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Render the native file uploader widget directly after the card.
    # CSS absolute positioning and negative margins will pull this widget up to cover the card.
    uploaded_file = st.file_uploader(
        "Upload Excel Workbook", 
        type=["xlsx", "xls", "csv"], 
        key="actual_file_uploader",
        label_visibility="collapsed"
    )
    
    return uploaded_file
