import streamlit as st
import pandas as pd


import io
import json

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

MANIFEST_PATH = "/Volumes/ic_implementation/ic_sales_crediting/sales_crediting/config/upload_manifest.json"

from config.required_files import REQUIRED_FILES
from backend.upload_manager import (
    save_uploaded_file,
    get_file_metadata,
)

# =====================================================
# PAGE CONFIG
# =====================================================


st.set_page_config(
    page_title="Upload Files",
    page_icon="📂",
    layout="wide",
)


# =====================================================
# LOAD CSS
# =====================================================

try:
    with open("assets/upload.css", "r", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True,
        )
except FileNotFoundError:
    st.warning("upload.css not found.")

# =====================================================
# SESSION STATE
# =====================================================

if "uploaded_files" not in st.session_state:
    st.session_state["uploaded_files"] = {}
    
if "submitted" not in st.session_state:
    st.session_state["submitted"] = False

# Used to reset the file_uploader widget
if "upload_key_version" not in st.session_state:
    st.session_state["upload_key_version"] = {}

uploaded_files = st.session_state["uploaded_files"]

# =====================================================
# HEADER
# =====================================================

st.title("📂 Upload Files")
st.caption("Upload all required input files for the Sales Crediting pipeline.")

selected = len(uploaded_files)
total = len(REQUIRED_FILES)

progress =selected / total if total > 0 else 0

st.progress(progress)

st.write(f"### {selected} / {total} Files Selected")

st.divider()

# =====================================================
# FILE CARDS
# =====================================================

cols = st.columns(3)

for index, cfg in enumerate(REQUIRED_FILES):

    with cols[index % 3]:

        file_id = cfg["id"]

        st.markdown(
            f"""
            <div class="upload-card">
                <h4>📄 {cfg['display_name']}</h4>
                <p>{cfg['description']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        version = st.session_state["upload_key_version"].get(file_id, 0)
        uploaded_file = st.file_uploader(
            label="Browse File",
            type=cfg["extensions"],
            key=f"{file_id}_{version}",label_visibility="collapsed",)
        
        if uploaded_file is not None:
            uploaded_file.seek(0)
            meta = get_file_metadata(uploaded_file)
            uploaded_files[file_id] = {
                "display_name": cfg["display_name"],
                "uploaded_file": uploaded_file,
                "filename": uploaded_file.name,
                "rows": meta["rows"],
                "columns": meta["columns"],
                "column_names": meta["column_names"],
                "size": meta["file_size_mb"],}


# -----------------------------------------
# DISPLAY CURRENT STATUS
# -----------------------------------------

    if file_id in uploaded_files:

            info = uploaded_files[file_id]

            st.success("✅ Selected")

            st.write(f"**{info['filename']}**")

# SUMMARY
# =====================================================

st.divider()

left, right = st.columns([2, 1])

# -----------------------------------------------------
# UPLOADED FILES SUMMARY
# -----------------------------------------------------

with left:

    st.subheader("📋 Uploaded Files Summary")

    if len(uploaded_files) > 0:

        summary_data = []

        for info in uploaded_files.values():

            summary_data.append(
                {
                    "File": info["display_name"],
                    "Filename": info["filename"],
                    "Rows": f"{info['rows']:,}",
                    "Columns": info["columns"],
                    "Size (MB)": info["size"],
                }
            )

        summary_df = pd.DataFrame(summary_data)

        st.dataframe(
            summary_df,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info("No files uploaded yet.")

# -----------------------------------------------------
# ACTIONS
# -----------------------------------------------------

with right:

    st.subheader("⚡ Actions")

    if st.button(
        "📤 Submit Uploads",
        use_container_width=True,
    ):

        manifest = {}

        for file_id, info in uploaded_files.items():

            uploaded_file = info["uploaded_file"]

            uploaded_file.seek(0)

            path = save_uploaded_file(uploaded_file)

            info["path"] = path

            manifest[file_id] = {

                "display_name": info["display_name"],

                "filename": info["filename"],

                "path": path,

            }

        manifest_bytes = io.BytesIO(
            json.dumps(manifest, indent=4).encode("utf-8")
        )

        w.files.upload(
            MANIFEST_PATH,
            manifest_bytes,
            overwrite=True,
        )

        st.success("✅ All files uploaded successfully!")
        st.session_state["submitted"] = True
        
    continue_disabled = (
        len(uploaded_files) != len(REQUIRED_FILES)
        or not st.session_state["submitted"])
        
    st.button(
        "➡ Continue to Column Mapping",
        disabled=continue_disabled,
        use_container_width=True,)
    
    