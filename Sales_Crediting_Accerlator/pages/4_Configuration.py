import io
import json
import streamlit as st

from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

CONFIG_PATH = "/Volumes/ic_implementation/ic_sales_crediting/sales_crediting/config/configuration.json"
st.header("⚙️ Configuration")

year = st.selectbox(
    "Year",
    ["2024", "2025", "2026"]
)

quarter = st.selectbox(
    "Quarter",
    ["Q1", "Q2", "Q3", "Q4"]
)

territory_rule = st.selectbox(
    "Territory Rule",
    ["AND", "OR", "QTR_START", "QTR_END"]
)

speciality_check = st.checkbox("Enable Speciality Check")

speciality_rule = st.selectbox(
    "Speciality Rule",
    ["AND", "OR", "QTR_START", "QTR_END"]
)

customer_list = st.checkbox("Enable Customer List")

distribution = st.checkbox("Enable Distribution")

open_split = st.number_input(
    "Open Split %",
    0,
    100,
    50
)

closed_split = st.number_input(
    "Closed Split %",
    0,
    100,
    50
)

if st.button("💾 Save Configuration"):

    config = {

        "year": year,
        "quarter": quarter,

        "territory_rule": territory_rule,

        "speciality_check": speciality_check,
        "speciality_rule": speciality_rule,

        "customer_list": customer_list,

        "distribution": distribution,

        "open_split": open_split,
        "closed_split": closed_split

    }

    # Save in Session State
    st.session_state["config"] = config

    # Save to Unity Catalog Volume
    config_bytes = io.BytesIO(
        json.dumps(config, indent=4).encode("utf-8")
    )

    w.files.upload(
        CONFIG_PATH,
        config_bytes,
        overwrite=True,
    )

    st.success("✅ Configuration Saved Successfully!")
    