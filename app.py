import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Cloud Kitchen PNL Dashboard",
    layout="wide"
)

st.markdown(
    "<h1 style='text-align:center;color:#FF4B4B;'>Cloud Kitchen PNL Dashboard</h1>",
    unsafe_allow_html=True
)

@st.cache_data
def load_data():

    df = pd.read_excel(
        r"C:\Users\prasa\OneDrive\Desktop\Kitchen_PNL_Project\Kittchen PNL Data.Xlsx",
        header=1
    )

    df.columns = df.columns.str.strip()
    df.columns = df.columns.str.upper()
    df.columns = df.columns.str.replace(" ", "_")

    return df

df = load_data()

st.sidebar.header("Dashboard Filters")

store = st.sidebar.multiselect(
    "Select Store",
    options=df["STORE"].dropna().unique(),
    default=df["STORE"].dropna().unique()
)

month = st.sidebar.multiselect(
    "Select Month",
    options=df["MONTH"].dropna().unique(),
    default=df["MONTH"].dropna().unique()
)

revenue_cohort = st.sidebar.multiselect(
    "Revenue Cohort",
    options=df["REVENUE_COHORT"].dropna().unique(),
    default=df["REVENUE_COHORT"].dropna().unique()
)

ebitda_category = st.sidebar.multiselect(
    "EBITDA Category",
    options=df["EBITDA_CATEGORY"].dropna().unique(),
    default=df["EBITDA_CATEGORY"].dropna().unique()
)

revenue_range = st.sidebar.slider(
    "Revenue Range",
    float(df["NET_REVENUE"].min()),
    float(df["NET_REVENUE"].max()),
    (
        float(df["NET_REVENUE"].min()),
        float(df["NET_REVENUE"].max())
    )
)

filtered_df = df[
    (df["STORE"].isin(store)) &
    (df["MONTH"].isin(month)) &
    (df["REVENUE_COHORT"].isin(revenue_cohort)) &
    (df["EBITDA_CATEGORY"].isin(ebitda_category)) &
    (df["NET_REVENUE"] >= revenue_range[0]) &
    (df["NET_REVENUE"] <= revenue_range[1])
].copy()

tab1, tab2 = st.tabs([
    "Kitchen Level PNL",
    "Variance Dashboard"
])

with tab1:

    st.subheader("Kitchen Level PNL Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"{filtered_df['NET_REVENUE'].sum():,.2f}"
    )

    col2.metric(
        "Total EBITDA",
        f"{filtered_df['KITCHEN_EBITDA'].sum():,.2f}"
    )

    col3.metric(
        "Total Gross Margin",
        f"{filtered_df['GROSS_MARGIN'].sum():,.2f}"
    )

    col4.metric(
        "Total Stores",
        filtered_df["STORE"].nunique()
    )

    fig = px.bar(
        filtered_df,
        x="STORE",
        y="NET_REVENUE",
        color="MONTH",
        title="Revenue by Store",
        barmode="group"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig_ebitda = px.line(
        filtered_df,
        x="MONTH",
        y="KITCHEN_EBITDA",
        color="STORE",
        markers=True,
        title="Monthly EBITDA Trend"
    )

    st.plotly_chart(fig_ebitda, use_container_width=True)

    fig_pie = px.pie(
        filtered_df,
        names="MONTH",
        values="NET_REVENUE",
        title="Revenue Share by Month"
    )

    st.plotly_chart(fig_pie, use_container_width=True)

    top10 = filtered_df.groupby("STORE")[
        "NET_REVENUE"
    ].sum().sort_values(ascending=False).head(10)

    st.subheader("Top 10 Stores by Revenue")

    st.dataframe(top10)

    pivot = filtered_df.pivot_table(
        values="NET_REVENUE",
        index="STORE",
        columns="MONTH",
        aggfunc="sum"
    )

    fig_heat = px.imshow(
        pivot,
        title="Revenue Heatmap"
    )

    st.plotly_chart(fig_heat, use_container_width=True)

    st.subheader("Filtered Dataset")

    st.dataframe(filtered_df)

    csv = filtered_df.to_csv(index=False)

    st.download_button(
        "Download Filtered Data",
        csv,
        "filtered_data.csv",
        "text/csv"
    )

with tab2:

    st.header("Variance Dashboard")

    filtered_df["VARIANCE_BUCKET"] = pd.cut(
        filtered_df["VARIANCE"],
        bins=[0, 5, 10, 15, 20, 100],
        labels=["0-5%", "5-10%", "10-15%", "15-20%", "20%+"]
    )

    st.subheader("Average Variance %")

    variance_summary = filtered_df.groupby(
        "VARIANCE_BUCKET"
    )["VARIANCE"].mean().reset_index()

    fig2 = px.bar(
        variance_summary,
        x="VARIANCE_BUCKET",
        y="VARIANCE",
        title="Average Variance % by Bucket",
        text_auto=True
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Store Count by Month")

    store_count = filtered_df.groupby(
        ["MONTH", "VARIANCE_BUCKET"]
    )["STORE"].nunique().reset_index()

    fig3 = px.bar(
        store_count,
        x="MONTH",
        y="STORE",
        color="VARIANCE_BUCKET",
        barmode="group",
        title="Store Count by Variance Bucket"
    )

    st.plotly_chart(fig3, use_container_width=True)

st.header("Business Insights")

top_store = filtered_df.groupby(
    "STORE"
)["NET_REVENUE"].sum().idxmax()

top_revenue = filtered_df.groupby(
    "STORE"
)["NET_REVENUE"].sum().max()

worst_store = filtered_df.groupby(
    "STORE"
)["KITCHEN_EBITDA"].sum().idxmin()

st.success(
    f"Top Performing Store: {top_store} "
    f"with Revenue of {top_revenue:,.2f}"
)

st.warning(
    f"Lowest EBITDA Performing Store: {worst_store}"
)