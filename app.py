import io

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st


st.set_page_config(page_title="Data Analysis Web App", layout="wide")

st.title("📊 Data Analysis Web App")
st.write(
    "Upload a CSV or Excel file to explore, clean, analyze, and visualize your data. "
    "This app is beginner-friendly and includes short explanations along the way."
)


SAMPLE_DATA = pd.DataFrame(
    {
        "Region": [
            "North",
            "South",
            "East",
            "West",
            "North",
            "South",
            "East",
            "West",
        ],
        "Product": [
            "Widget",
            "Widget",
            "Widget",
            "Widget",
            "Gadget",
            "Gadget",
            "Gadget",
            "Gadget",
        ],
        "Sales": [1200, 850, 960, 700, 1500, 1100, 980, 760],
        "Profit": [300, 180, 220, 140, 360, 250, 210, 170],
        "Quantity": [30, 24, 28, 20, 35, 29, 26, 22],
    }
)


if "df" not in st.session_state:
    st.session_state.df = None
if "cleaned_df" not in st.session_state:
    st.session_state.cleaned_df = None


with st.sidebar:
    st.header("📁 Data Controls")
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel", type=["csv", "xlsx", "xls"]
    )
    use_sample = st.button("Use sample dataset")

    st.divider()
    st.subheader("📌 Chart Options")
    chart_type = st.selectbox(
        "Chart type",
        ["Line", "Bar", "Scatter", "Histogram", "Box", "Heatmap"],
    )

    st.divider()
    st.subheader("🔍 Analysis Options")
    agg_function = st.selectbox("Aggregation", ["mean", "sum", "median", "count"])


if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            st.session_state.df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.lower().endswith((".xlsx", ".xls")):
            st.session_state.df = pd.read_excel(uploaded_file)
        else:
            st.error("Please upload a CSV or Excel file.")
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not read the file: {exc}")

if use_sample and uploaded_file is None:
    st.session_state.df = SAMPLE_DATA.copy()

if st.session_state.df is None:
    st.info("Upload a file or click **Use sample dataset** to get started.")


if st.session_state.df is not None:
    if st.session_state.df.empty:
        st.error("The uploaded file appears to be empty. Please try another file.")
    else:
        if st.session_state.cleaned_df is None:
            st.session_state.cleaned_df = st.session_state.df.copy()


groupby_column = "(none)"
metric_column = "(none)"
if st.session_state.cleaned_df is not None:
    dataframe = st.session_state.cleaned_df
    columns = dataframe.columns.tolist()

    with st.sidebar:
        groupby_column = st.selectbox("Group by", options=["(none)"] + columns)
        metric_column = st.selectbox("Metric column", options=["(none)"] + columns)


home_tab, preview_tab, cleaning_tab, analysis_tab, viz_tab, export_tab = st.tabs(
    [
        "Home",
        "Data Preview",
        "Cleaning",
        "Analysis",
        "Visualizations",
        "Export",
    ]
)

with home_tab:
    st.subheader("Welcome 👋")
    st.write(
        "This web app helps you inspect your dataset, clean it, and create simple visual "
        "stories. Use the tabs above to move through each step."
    )
    st.markdown(
        "**Tip:** Start by previewing your data, then clean it before creating charts."
    )

with preview_tab:
    st.subheader("🔎 Data Preview")
    if st.session_state.cleaned_df is None:
        st.info("No data available yet. Upload a file to preview.")
    else:
        st.write("Here is a snapshot of your data:")
        st.dataframe(st.session_state.cleaned_df, use_container_width=True)

        st.write("**Shape (rows, columns):**", st.session_state.cleaned_df.shape)

        st.write("**Column types:**")
        st.dataframe(
            st.session_state.cleaned_df.dtypes.rename("data type"),
            use_container_width=True,
        )

        st.write("**Missing values per column:**")
        st.dataframe(
            st.session_state.cleaned_df.isna().sum().rename("missing values"),
            use_container_width=True,
        )

with cleaning_tab:
    st.subheader("🧹 Cleaning Tools")
    if st.session_state.cleaned_df is None:
        st.info("Upload data to enable cleaning options.")
    else:
        st.write(
            "Select the cleaning steps you want to apply. Then click **Apply cleaning** "
            "to update the dataset."
        )

        drop_duplicates = st.checkbox("Drop duplicate rows", value=True)

        fill_method = st.selectbox(
            "Fill missing values",
            ["None", "Mean (numeric)", "Median (numeric)", "Mode (most frequent)"],
        )

        drop_columns = st.multiselect("Drop columns", options=columns)

        st.write("**Rename a column**")
        rename_column = st.selectbox("Column to rename", options=["(none)"] + columns)
        new_column_name = st.text_input("New name", placeholder="Enter new column name")

        if st.button("Apply cleaning"):
            cleaned = st.session_state.cleaned_df.copy()

            if drop_duplicates:
                cleaned = cleaned.drop_duplicates()

            if fill_method != "None":
                if fill_method == "Mean (numeric)":
                    numeric_cols = cleaned.select_dtypes(include="number").columns
                    if numeric_cols.empty:
                        st.warning("No numeric columns found for mean fill.")
                    else:
                        cleaned[numeric_cols] = cleaned[numeric_cols].fillna(
                            cleaned[numeric_cols].mean()
                        )
                elif fill_method == "Median (numeric)":
                    numeric_cols = cleaned.select_dtypes(include="number").columns
                    if numeric_cols.empty:
                        st.warning("No numeric columns found for median fill.")
                    else:
                        cleaned[numeric_cols] = cleaned[numeric_cols].fillna(
                            cleaned[numeric_cols].median()
                        )
                else:
                    cleaned = cleaned.fillna(cleaned.mode().iloc[0])

            if drop_columns:
                cleaned = cleaned.drop(columns=drop_columns, errors="ignore")

            if rename_column != "(none)" and new_column_name:
                cleaned = cleaned.rename(columns={rename_column: new_column_name})

            st.session_state.cleaned_df = cleaned
            st.success("Cleaning applied! Preview the updated data in the Data Preview tab.")

with analysis_tab:
    st.subheader("📈 Summary & Grouped Analysis")
    if st.session_state.cleaned_df is None:
        st.info("Upload data to view analysis.")
    else:
        st.write("**Summary statistics:**")
        st.dataframe(
            st.session_state.cleaned_df.describe(include="all", datetime_is_numeric=True),
            use_container_width=True,
        )

        if groupby_column != "(none)" and metric_column != "(none)":
            try:
                grouped = (
                    st.session_state.cleaned_df.groupby(groupby_column)[metric_column]
                    .agg(agg_function)
                    .reset_index()
                )
                st.write(
                    f"**Grouped by {groupby_column} ({agg_function} of {metric_column}):**"
                )
                st.dataframe(grouped, use_container_width=True)
            except Exception as exc:  # noqa: BLE001
                st.warning(f"Could not perform groupby: {exc}")
        else:
            st.info("Select groupby and metric columns from the sidebar to see aggregation.")

with viz_tab:
    st.subheader("📊 Visualizations")
    if st.session_state.cleaned_df is None:
        st.info("Upload data to create charts.")
    else:
        st.write(
            "Choose a chart type from the sidebar. Then pick columns below to build the "
            "visualization."
        )

        x_column = st.selectbox("X-axis column", options=["(none)"] + columns)
        y_column = st.selectbox("Y-axis column", options=["(none)"] + columns)

        fig, ax = plt.subplots()
        try:
            if chart_type == "Heatmap":
                numeric_df = dataframe.select_dtypes(include="number")
                if numeric_df.empty:
                    st.warning("Heatmaps need numeric columns. Please select another chart.")
                else:
                    sns.heatmap(numeric_df.corr(), annot=True, cmap="Blues", ax=ax)
                    st.pyplot(fig)
            elif x_column == "(none)":
                st.info("Select at least an X-axis column to build a chart.")
            else:
                if chart_type in {"Line", "Bar", "Scatter", "Box"} and y_column == "(none)":
                    st.warning("Select a Y-axis column for this chart type.")
                elif chart_type == "Line":
                    sns.lineplot(data=dataframe, x=x_column, y=y_column, ax=ax)
                elif chart_type == "Bar":
                    sns.barplot(data=dataframe, x=x_column, y=y_column, ax=ax)
                elif chart_type == "Scatter":
                    sns.scatterplot(data=dataframe, x=x_column, y=y_column, ax=ax)
                elif chart_type == "Histogram":
                    if pd.api.types.is_numeric_dtype(dataframe[x_column]):
                        sns.histplot(data=dataframe, x=x_column, ax=ax, kde=True)
                    else:
                        st.warning("Histograms require a numeric column.")
                elif chart_type == "Box":
                    sns.boxplot(data=dataframe, x=x_column, y=y_column, ax=ax)
                if ax.has_data():
                    st.pyplot(fig)
        except Exception as exc:  # noqa: BLE001
            st.error(f"Could not build chart: {exc}")

with export_tab:
    st.subheader("⬇️ Export Cleaned Data")
    if st.session_state.cleaned_df is None:
        st.info("No data to export yet.")
    else:
        st.write("Download your cleaned dataset as a CSV file.")
        csv_buffer = io.StringIO()
        st.session_state.cleaned_df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="Download cleaned CSV",
            data=csv_buffer.getvalue(),
            file_name="cleaned_data.csv",
            mime="text/csv",
        )
