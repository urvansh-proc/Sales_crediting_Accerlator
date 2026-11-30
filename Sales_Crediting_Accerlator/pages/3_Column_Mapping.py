import io
import json
import streamlit as st
import pandas as pd

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

MAPPING_PATH = "/Volumes/ic_implementation/ic_sales_crediting/sales_crediting/mapping/column_mapping.json"

from config.required_columns import REQUIRED_COLUMNS
from backend.mapping_manager import (
    initialize_mapping,
    get_mapping,
    save_mapping,
    mapping_completed,
)

st.set_page_config(
    page_title="Column Mapping",
    page_icon="🔗",
    layout="wide",
)


# -----------------------------------------------------
# LOAD CSS
# -----------------------------------------------------

try:
    with open("assets/mapping.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
except:
    pass

# -----------------------------------------------------
# INITIALIZE
# -----------------------------------------------------

initialize_mapping()

uploaded_files = st.session_state.get("uploaded_files", {})

st.title("🔗 Column Mapping")
st.caption("Map uploaded file columns to the required business columns.")

if len(uploaded_files) == 0:
    st.warning("Please upload files first.")
    st.stop()
    
 
 


# =====================================================
# CREATE TABS
# =====================================================


available_files = [
    file_id
    for file_id in REQUIRED_COLUMNS
    if file_id in uploaded_files
]

selected_file = st.selectbox(
    "Select File",
    available_files,
    format_func=lambda x: REQUIRED_COLUMNS[x]["display_name"],
)
# =====================================================
# FILE DETAILS
# =====================================================

file_id = selected_file

info = uploaded_files[file_id]

required_cols = REQUIRED_COLUMNS[file_id]["required_columns"]

st.markdown(
    f"""
    <div class="file-card">
        <h3>📄 {REQUIRED_COLUMNS[file_id]['display_name']}</h3>
        <hr>
        <b>Uploaded File:</b> {info['filename']}<br>
        <b>Rows:</b> {info['rows']} &nbsp;&nbsp;&nbsp;
        <b>Columns:</b> {info['columns']}
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("### Required Column Mapping")
uploaded_columns = info.get("column_names", [])
mapping = get_mapping(file_id)

new_mapping = mapping.copy()
# =====================================================
# COLUMN MAPPING
# =====================================================
for required_col in required_cols:

    col1, col2 = st.columns([1, 2])

    with col1:
        st.write(f"**{required_col}**")

    with col2:

        default = 0

        if required_col in mapping:
            try:
                default = uploaded_columns.index(mapping[required_col]) + 1
            except ValueError:
                default = 0

        selected = st.selectbox(
            "",
            ["-- Select Column --"] + uploaded_columns,
            index=default,
            key=f"{file_id}_{required_col}",
            label_visibility="collapsed",
        )

        if selected != "-- Select Column --":
            new_mapping[required_col] = selected
        else:
            new_mapping.pop(required_col, None)

st.divider()

left, right = st.columns([1, 1])

with left:

    st.info(f"Mapped {len(new_mapping)} of {len(required_cols)} required columns")

with right:
    if st.button(
    "💾 Save Mapping",
    key=f"save_{file_id}",
    use_container_width=True,):
        
        save_mapping(file_id, new_mapping)
    all_mappings = st.session_state.get("column_mapping", {})

    all_mappings[file_id] = new_mapping

    st.session_state["column_mapping"] = all_mappings

    mapping_bytes = io.BytesIO(
        json.dumps(all_mappings, indent=4).encode("utf-8")
    )
    
    try:
        w.files.upload(
        MAPPING_PATH,
        mapping_bytes,
        overwrite=True,)
        st.success("✅ Mapping saved successfully.")
    except Exception as e:
        st.error(f"Upload failed: {e}")