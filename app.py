import streamlit as st
import xml.etree.ElementTree as ET
import pandas as pd
from io import BytesIO

# --- Streamlit Page Setup ---
st.set_page_config(page_title="XML Job & Load Extractor", layout="wide")
st.title("📦 XML Job & Load Extractor")

st.write("Upload your Jedox XML project file and choose to extract **Jobs** or **Loads**.")

# --- File Upload ---
uploaded_file = st.file_uploader("📁 Upload XML File", type=["xml"])

if uploaded_file is not None:
    try:
        # Parse XML
        tree = ET.parse(uploaded_file)
        root = tree.getroot()

        # --- Dropdown ---
        option = st.selectbox("Select what to view:", ["Loads", "Jobs"])

        # Initialize DataFrame
        df = pd.DataFrame()

        if option == "Loads":
            loads_data = []
            loads_section = root.find("loads")
            if loads_section is not None:
                for load in loads_section.findall("load"):
                    # Extract cube and check for <drillthrough/>
                    cube = load.find("cube")
                    drillthrough = "No"
                    if cube is not None and cube.find("drillthrough") is not None:
                        drillthrough = "Yes"

                    loads_data.append({
                        "Load Name": load.attrib.get("name", ""),
                        "Type": load.attrib.get("type", ""),
                        "Mode": load.findtext("mode", ""),
                        "Source": load.find("source").attrib.get("nameref", "") if load.find("source") is not None else "",
                        "Drillthrough": drillthrough
                    })

            df = pd.DataFrame(loads_data)
            st.subheader("📂 Load Details")

        elif option == "Jobs":
            jobs_data = []
            jobs_section = root.find("jobs")
            if jobs_section is not None:
                for job in jobs_section.findall("job"):
                    job_name = job.attrib.get("name", "")
                    executions = job.find("executions")
                    exec_list = []
                    if executions is not None:
                        for exe in executions.findall("execution"):
                            exec_list.append(exe.attrib.get("nameref", ""))
                    jobs_data.append({
                        "Job Name": job_name,
                        "Type": job.attrib.get("type", ""),
                        "Executions": ", ".join(exec_list)
                    })

            df = pd.DataFrame(jobs_data)
            st.subheader("⚙️ Job Details")

        # --- Display Table ---
        if not df.empty:
            st.dataframe(df, use_container_width=True)

            # --- Excel Export ---
            output = BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name=option)
            excel_data = output.getvalue()

            st.download_button(
                label=f"⬇️ Download {option} to Excel",
                data=excel_data,
                file_name=f"{option}_Extracted.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.warning(f"No {option.lower()} found in the XML file.")

    except Exception as e:
        st.error(f"Error processing XML: {e}")
else:
    st.info("👆 Please upload your XML file to begin.")
