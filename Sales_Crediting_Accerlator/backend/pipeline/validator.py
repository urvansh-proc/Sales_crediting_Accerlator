"""
Pipeline Validator

Checks whether the pipeline is ready to run.
"""

import streamlit as st

from config.required_files import REQUIRED_FILES


def validate_pipeline():
    """
    Validate whether pipeline can be executed.

    Returns
    -------
    (bool, str)
        True, ""              -> Pipeline ready
        False, "Reason"       -> Pipeline cannot run
    """

    # --------------------------------------------------
    # 1. CHECK FILES
    # --------------------------------------------------

    uploaded_files = st.session_state.get("uploaded_files", {})

    required_count = len(REQUIRED_FILES)

    uploaded_count = len(uploaded_files)

    if uploaded_count != required_count:

        return (
            False,
            f"Only {uploaded_count} of {required_count} files uploaded."
        )

    # --------------------------------------------------
    # 2. CHECK COLUMN MAPPING
    # --------------------------------------------------

    column_mapping = st.session_state.get("column_mapping", {})

    for file in REQUIRED_FILES:

        file_id = file["id"]

        if file_id not in column_mapping:

            return (
                False,
                f"Column mapping missing for {file['display_name']}."
            )

    # --------------------------------------------------
    # 3. CHECK CONFIGURATION
    # --------------------------------------------------

    configuration = st.session_state.get("config", {})
    
    st.write(configuration)

    if not configuration:

        return (
            False,
            "Configuration not completed."
        )

    # --------------------------------------------------
    # SUCCESS
    # --------------------------------------------------

    return (
        True,
        "Pipeline validation successful."
    )
    
    
    
    
    