import streamlit as st
import pandas as pd
import os
from weekly_diff_backend import process_weekly_difference  # import backend function

# -----------------------------
# Page config: wide layout + sidebar expanded
# -----------------------------
st.set_page_config(
    page_title="Weekly Difference",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# Sidebar Logo
# -----------------------------
st.sidebar.markdown(
    """
    <div style="text-align:center;">
        <img src="https://www.credable.io/assets/img/logo.png" 
             style="width:140px; margin-bottom:20px;">
    </div>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Custom CSS for grey background
# -----------------------------
st.markdown(
    """
    <style>
    /* Main page background */
    body {
        background-color: #d3d3d3;
    }
    /* Sidebar background */
    .css-1d391kg {
        background-color: #d3d3d3;
    }
    /* Text color */
    .css-1d391kg, body {
        color: #000000;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# -----------------------------
# Custom CSS (Sidebar Pink + White Text)
# -----------------------------
st.markdown(
    """
    <style>
    /* Pink sidebar background */
    [data-testid="stSidebar"] {
        background-color: #B788AD !important;
    }

    /* White sidebar text */
    [data-testid="stSidebar"] * {
        color: black !important;
    }

    /* Main page background */
    body {
        background-color: #d3d3d3;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# -----------------------------
# Streamlit UI
# -----------------------------
st.title("Weekly Change Tracker")
st.write(
    "Upload CSV files from the sidebar and click **Fetch Weekly Difference** to see the summary."
)

st.sidebar.header("Credable Weekly Insights")

# -----------------------------
# File Upload
# -----------------------------
previous_file = st.sidebar.file_uploader(
    "Upload Previous Week CSV File", type=["csv"]
)
current_file = st.sidebar.file_uploader(
    "Upload Current Week CSV File", type=["csv"]
)

# -----------------------------
# Run Button
# -----------------------------
run_btn = st.sidebar.button("Fetch Weekly Difference")

if run_btn:
    if previous_file is None or current_file is None:
        st.sidebar.error("Please upload both CSV files.")
    else:
        df_previous = pd.read_csv(previous_file)
        df_current = pd.read_csv(current_file)

        previous_file_name = os.path.splitext(previous_file.name)[0]
        save_dir = os.getcwd()

        output_excel, non_zero_rows, non_zero_count = process_weekly_difference(
            df_previous, df_current, previous_file_name, save_dir
        )

        # -----------------------------
        # Highlight Box (Grey)
        # -----------------------------
        st.markdown(
            f"""
            <div style="
                background-color: #a9a9a9;
                padding: 12px 20px;
                border-radius: 10px;
                text-align: center;
                color: black;
                box-shadow: 2px 2px 5px #888888;
                width: 220px;
                margin: 0 auto;
                font-size: 18px;
            ">
                <strong>No of Rows</strong><br>
                <span style='font-size:20px;'>{non_zero_count}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

        # -----------------------------
        # Sidebar Summary
        # -----------------------------
        st.sidebar.markdown("### Weekly Difference Summary")
        st.sidebar.write(f"Rows with Change_in_Amount: **{non_zero_count}**")
        st.sidebar.success(f"Saved to Excel: {output_excel}")

        # -----------------------------
        # Preview of Changed Data
        # -----------------------------
        st.markdown("### Preview of Changed Data")
        if non_zero_count > 0:
            st.dataframe(non_zero_rows.head(100))
        else:
            st.info("No non-zero rows found.")
