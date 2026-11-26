import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="World Happiness Dashboard",
    page_icon="🌍",
    layout="wide"
)

DATA_PATH = "data/WHR2023.csv"

@st.cache_data
def load_data():
    data = pd.read_csv(DATA_PATH)
    data["Country name"] = data["Country name"].astype(str)
    return data

df = load_data()

st.title("🌍 World Happiness Report 2023")
st.caption("Explore happiness scores and the factors associated with well-being across 137 countries.")

# Sidebar filters
st.sidebar.header("Dashboard filters")
min_score = float(df["Ladder score"].min())
max_score = float(df["Ladder score"].max())
score_range = st.sidebar.slider(
    "Happiness score range",
    min_value=float(round(min_score, 1)),
    max_value=float(round(max_score, 1)),
    value=(float(round(min_score, 1)), float(round(max_score, 1))),
    step=0.1
)

countries = sorted(df["Country name"].dropna().unique().tolist())
selected_countries = st.sidebar.multiselect(
    "Select countries",
    options=countries,
    default=[]
)

filtered = df[df["Ladder score"].between(score_range[0], score_range[1])]
if selected_countries:
    filtered = filtered[filtered["Country name"].isin(selected_countries)]

if filtered.empty:
    st.warning("No countries match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# KPI row
c1, c2, c3, c4 = st.columns(4)
c1.metric("Countries displayed", f"{len(filtered)}")
c2.metric("Average happiness score", f"{filtered['Ladder score'].mean():.2f}")
best = filtered.loc[filtered["Ladder score"].idxmax()]
c3.metric("Highest score", f"{best['Ladder score']:.2f}", best["Country name"])
worst = filtered.loc[filtered["Ladder score"].idxmin()]
c4.metric("Lowest score", f"{worst['Ladder score']:.2f}", worst["Country name"])

st.divider()

# Rankings
left, right = st.columns(2)
with left:
    st.subheader("Happiest countries")
    top_n = st.slider("Number of countries to display", 5, 20, 10, key="top_n")
    top = filtered.nlargest(top_n, "Ladder score").sort_values("Ladder score")
    fig_top = px.bar(
        top,
        x="Ladder score",
        y="Country name",
        orientation="h",
        color="Ladder score",
        color_continuous_scale="Viridis",
        labels={"Ladder score": "Happiness score", "Country name": "Country"},
        title=f"Top {min(top_n, len(top))} countries"
    )
    fig_top.update_layout(coloraxis_showscale=False, height=480, yaxis_title="")
    st.plotly_chart(fig_top, use_container_width=True)

with right:
    st.subheader("Least happy countries")
    bottom = filtered.nsmallest(top_n, "Ladder score").sort_values("Ladder score", ascending=False)
    fig_bottom = px.bar(
        bottom,
        x="Ladder score",
        y="Country name",
        orientation="h",
        color="Ladder score",
        color_continuous_scale="Plasma",
        labels={"Ladder score": "Happiness score", "Country name": "Country"},
        title=f"Bottom {min(top_n, len(bottom))} countries"
    )
    fig_bottom.update_layout(coloraxis_showscale=False, height=480, yaxis_title="")
    st.plotly_chart(fig_bottom, use_container_width=True)

st.divider()

# Factor exploration
st.subheader("What factors are associated with happiness?")
factor_options = {
    "Logged GDP per capita": "Logged GDP per capita",
    "Social support": "Social support",
    "Healthy life expectancy": "Healthy life expectancy",
    "Freedom to make life choices": "Freedom to make life choices",
    "Generosity": "Generosity",
    "Perceptions of corruption": "Perceptions of corruption"
}
factor = st.selectbox("Choose a factor", list(factor_options.keys()))
scatter = px.scatter(
    filtered,
    x=factor_options[factor],
    y="Ladder score",
    hover_name="Country name",
    trendline="ols",
    labels={
        factor_options[factor]: factor,
        "Ladder score": "Happiness score"
    },
    title=f"Happiness score vs. {factor}"
)
scatter.update_layout(height=520)
st.plotly_chart(scatter, use_container_width=True)

# Country profile
st.subheader("Country profile")
profile_country = st.selectbox(
    "Choose a country",
    options=sorted(filtered["Country name"].unique()),
    index=0
)
profile = filtered.loc[filtered["Country name"] == profile_country].iloc[0]
p1, p2, p3 = st.columns(3)
p1.metric("Happiness score", f"{profile['Ladder score']:.3f}")
p2.metric("GDP per capita (logged)", f"{profile['Logged GDP per capita']:.3f}")
p3.metric("Social support", f"{profile['Social support']:.3f}")

profile_factors = pd.DataFrame({
    "Factor": [
        "GDP per capita",
        "Social support",
        "Healthy life expectancy",
        "Freedom",
        "Generosity",
        "Perceptions of corruption"
    ],
    "Value": [
        profile["Logged GDP per capita"],
        profile["Social support"],
        profile["Healthy life expectancy"],
        profile["Freedom to make life choices"],
        profile["Generosity"],
        profile["Perceptions of corruption"]
    ]
})
fig_profile = px.bar(
    profile_factors.sort_values("Value"),
    x="Value",
    y="Factor",
    orientation="h",
    color="Value",
    color_continuous_scale="Teal",
    title=f"Selected indicators for {profile_country}"
)
fig_profile.update_layout(coloraxis_showscale=False, height=380, yaxis_title="")
st.plotly_chart(fig_profile, use_container_width=True)

# Data table
with st.expander("View filtered dataset"):
    st.dataframe(filtered, use_container_width=True, hide_index=True)

st.caption("Source: World Happiness Report 2023 dataset (WHR2023.csv). The charts show associations, not proof of causation.")
