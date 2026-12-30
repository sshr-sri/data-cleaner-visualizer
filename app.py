import streamlit as st
import pandas as pd
import io

st.set_page_config(
    page_title="Data Cleaner & Visualizer",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Instant Data Cleaner & Explorer")
st.write("Upload a raw **CSV or Excel** file to inspect missing values, clean data automatically, visualize distributions, and export the clean dataset.")

uploaded_file = st.file_uploader("Upload Dataset (CSV or XLSX)", type=["csv", "xlsx"])

if uploaded_file is not None:
    # Load dataset
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.subheader("1. Raw Dataset Overview")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Rows", df.shape[0])
    col2.metric("Total Columns", df.shape[1])
    col3.metric("Missing Cells", int(df.isna().sum().sum()))
    col4.metric("Duplicate Rows", int(df.duplicated().sum()))

    st.dataframe(df.head(10), use_container_width=True)

    # Data Cleaning Controls
    st.divider()
    st.subheader("2. Automated Data Cleaning")
    clean_col1, clean_col2 = st.columns(2)

    with clean_col1:
        remove_dupes = st.checkbox("Remove duplicate rows", value=True)
        drop_empty_cols = st.checkbox("Drop columns that are 100% empty", value=True)

    with clean_col2:
        missing_strategy = st.selectbox(
            "How to handle missing values?",
            [
                "Keep as is",
                "Drop rows with missing values",
                "Fill numeric with median & text with 'Unknown'"
            ]
        )

    cleaned_df = df.copy()

    if remove_dupes:
        cleaned_df = cleaned_df.drop_duplicates()

    if drop_empty_cols:
        cleaned_df = cleaned_df.dropna(axis=1, how="all")

    if missing_strategy == "Drop rows with missing values":
        cleaned_df = cleaned_df.dropna()
    elif missing_strategy == "Fill numeric with median & text with 'Unknown'":
        for col in cleaned_df.columns:
            if pd.api.types.is_numeric_dtype(cleaned_df[col]):
                cleaned_df[col] = cleaned_df[col].fillna(cleaned_df[col].median())
            else:
                cleaned_df[col] = cleaned_df[col].fillna("Unknown")

    st.success(f"Cleaned dataset ready: **{cleaned_df.shape[0]} rows** and **{cleaned_df.shape[1]} columns**.")

    # Quick Exploratory Charts
    st.divider()
    st.subheader("3. Quick Visual Explorer")
    numeric_cols = cleaned_df.select_dtypes(include="number").columns.tolist()

    if numeric_cols:
        selected_col = st.selectbox("Select a numeric column to plot", numeric_cols)
        chart_type = st.radio("Chart Type", ["Bar Chart", "Line Chart"], horizontal=True)

        if chart_type == "Bar Chart":
            st.bar_chart(cleaned_df[selected_col].head(50))
        else:
            st.line_chart(cleaned_df[selected_col].head(50))
    else:
        st.info("No numeric columns available to plot.")

    # Export Cleaned Data
    st.divider()
    st.subheader("4. Export Cleaned Dataset")
    csv_buffer = cleaned_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Cleaned CSV",
        data=csv_buffer,
        file_name="cleaned_dataset.csv",
        mime="text/csv",
        type="primary"
    )
