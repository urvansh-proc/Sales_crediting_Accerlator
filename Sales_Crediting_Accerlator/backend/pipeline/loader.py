"""
Pipeline Loader

Loads all uploaded files into Pandas DataFrames.
"""

import pandas as pd
import streamlit as st


def load_uploaded_files():
    """
    Load all uploaded files into pandas DataFrames.

    Returns
    -------
    dict
        {
            "plpd": DataFrame,
            "ztt": DataFrame,
            ...
        }
    """

    uploaded_files = st.session_state.get("uploaded_files", {})

    loaded_files = {}

    for file_id, info in uploaded_files.items():

        path = info["path"]

        if path.endswith(".csv"):

            df = pd.read_csv(path)

        else:

            df = pd.read_excel(path)

        loaded_files[file_id] = df

    return loaded_files