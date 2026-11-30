import io
import os
import pandas as pd

from databricks.sdk import WorkspaceClient


# ==========================================================
# Unity Catalog Volume Paths
# ==========================================================

VOLUME_ROOT = "/Volumes/ic_implementation/ic_sales_crediting/sales_crediting"

UPLOAD_FOLDER = f"{VOLUME_ROOT}/uploads"


# ==========================================================
# Databricks Client
# ==========================================================

w = WorkspaceClient()


# ==========================================================
# Upload File to Volume
# ==========================================================
def save_uploaded_file(uploaded_file):

    import io
    import os
    import pandas as pd

    extension = uploaded_file.name.split(".")[-1].lower()

    filename = os.path.splitext(uploaded_file.name)[0]

    volume_file_path = f"{UPLOAD_FOLDER}/{filename}.csv"

    uploaded_file.seek(0)

    if extension == "csv":

        df = pd.read_csv(uploaded_file)

    elif extension in ["xlsx", "xls"]:

        df = pd.read_excel(
            uploaded_file,
            engine="openpyxl"
        )

    else:

        raise ValueError(
            f"Unsupported file type: {extension}"
        )

    csv_buffer = io.StringIO()

    df.to_csv(
        csv_buffer,
        index=False
    )

    binary_buffer = io.BytesIO(
        csv_buffer.getvalue().encode("utf-8")
    )

    w.files.upload(
        volume_file_path,
        binary_buffer,
        overwrite=True,
    )

    return volume_file_path


# ==========================================================
# Read Metadata
# ==========================================================

def get_file_metadata(uploaded_file):

    extension = uploaded_file.name.split(".")[-1].lower()

    uploaded_file.seek(0)

    if extension == "csv":

        df = pd.read_csv(uploaded_file)

    elif extension in ["xlsx", "xls"]:

        df = pd.read_excel(uploaded_file, engine="openpyxl")

    else:

        raise ValueError(f"Unsupported file type: {extension}")

    uploaded_file.seek(0)

    return {

        "rows": len(df),

        "columns": len(df.columns),

        "column_names": list(df.columns),

        "file_size_mb": round(len(uploaded_file.getvalue()) / (1024 * 1024), 2),

    }
    
    