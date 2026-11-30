import time
import streamlit as st
from databricks.sdk import WorkspaceClient

import io
import pandas as pd

st.set_page_config(
    page_title="Run Pipeline",
    page_icon="🚀",
    layout="wide"
)


st.title("🚀 Run Sales Crediting Pipeline")

w = WorkspaceClient()



JOB_ID = 497461387437156

OUTPUT_PATH = "/Volumes/ic_implementation/ic_sales_crediting/sales_crediting/output/latest"

if st.button("🚀 Run Pipeline", use_container_width=True):

    run = w.jobs.run_now(job_id=JOB_ID)

    status_message = st.empty()
    pipeline_status = st.empty()
    timer = st.empty()
    progress = st.progress(0)

    status_message.info(f"🚀 Pipeline Started\n\nRun ID: {run.run_id}")

    terminal_states = [
        "TERMINATED",
        "SKIPPED",
        "INTERNAL_ERROR",
    ]

    start_time = time.time()

    while True:

        job = w.jobs.get_run(run.run_id)

        state = str(job.state.life_cycle_state)
        result =  str(job.state.result_state)

        elapsed = int(time.time() - start_time)
        mins = elapsed // 60
        secs = elapsed % 60

        timer.caption(f"⏱ Elapsed Time : {mins:02d}:{secs:02d}")

        if "PENDING" in state:

            progress.progress(10)
            pipeline_status.info("⏳ Waiting for compute...")

        elif "RUNNING" in state:

            progress.progress(60)
            pipeline_status.info("🚀 Pipeline Running...")

        elif "TERMINATING" in state:

            progress.progress(90)
            pipeline_status.info("⚙️ Finalizing Output...")

        elif "TERMINATED" in state or "SKIPPED" in state or "INTERNAL_ERROR" in state:

            progress.progress(100)

            if "SUCCESS" in result:

                status_message.success(
                    f"✅ Pipeline Completed Successfully!\n\nRun ID: {run.run_id}"
                )

                pipeline_status.success("🎉 Pipeline Finished Successfully!")

                st.divider()
                st.subheader("📊 Pipeline Output")
                
                try:
                    csv_path = None
                    for file in w.files.list_directory_contents(OUTPUT_PATH):
                        if file.name.endswith(".csv"):
                            csv_path = file.path
                            break
                    
                    if csv_path is None:
                        st.error("No CSV file found in the output folder.")
                    else:
                        response = w.files.download(csv_path)
                        pdf = pd.read_csv(
                            io.BytesIO(response.contents.read())
                            )
                        st.success(f"Loaded {len(pdf)} records")
                        st.dataframe(
                            pdf,
                            use_container_width=True,
                            hide_index=True
                            )
                        st.download_button(
                            "⬇ Download Output CSV",
                            pdf.to_csv(index=False),
                            file_name="sales_crediting_output.csv",
                            mime="text/csv",
                            use_container_width=True)
                except Exception as e:
                    st.error(f"Unable to load output:\n\n{e}")
            else:
                status_message.error(
                    f"❌ Pipeline Failed\n\nRun ID: {run.run_id}"
                )
                pipeline_status.error(f"Result : {result}")
            break
        time.sleep(3)