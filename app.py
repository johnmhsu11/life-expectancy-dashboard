import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Life Expectancy by Nation", page_icon="🌍", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #111827; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    h1, h2, h3, p, label { color: #f9fafb !important; }
    [data-testid="metric-container"] {
        background: #1f2937;
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 1rem 1.25rem;
    }
    [data-testid="metric-container"] label { color: #9ca3af !important; font-size: 0.8rem; }
    [data-testid="metric-container"] [data-testid="stMetricValue"] { color: #f9fafb !important; }
    .stMultiSelect [data-baseweb="tag"] { background-color: #6366f1; }
    /* Expander dark theme */
    [data-testid="stExpander"] details {
        background-color: #1f2937;
        border: 1px solid #374151 !important;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    [data-testid="stExpander"] summary { color: #f9fafb !important; }
    [data-testid="stExpander"] summary:hover { background-color: #374151 !important; border-radius: 8px; }
    /* Mobile adjustments */
    @media (max-width: 640px) {
        .block-container { padding-left: 0.75rem !important; padding-right: 0.75rem !important; padding-top: 1rem !important; }
        h1 { font-size: 1.4rem !important; }
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 0.5rem !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="column"] { flex: 1 1 calc(50% - 0.5rem) !important; min-width: calc(50% - 0.5rem) !important; }
        [data-testid="metric-container"] [data-testid="stMetricValue"] { font-size: 0.8rem !important; word-break: break-word !important; }
        [data-testid="metric-container"] { padding: 0.75rem 1rem !important; }
    }
</style>
""", unsafe_allow_html=True)

TEMPLATE = dict(
    layout=dict(
        paper_bgcolor="#1f2937",
        plot_bgcolor="#1f2937",
        font=dict(color="#f9fafb", family="Inter, sans-serif"),
        xaxis=dict(gridcolor="#374151", linecolor="#374151", zerolinecolor="#374151"),
        yaxis=dict(gridcolor="#374151", linecolor="#374151", zerolinecolor="#374151"),
        margin=dict(t=40, b=40, l=40, r=40),
    )
)

@st.cache_data
def load_data():
    df = pd.read_csv("life_expectancy.csv").drop_duplicates(subset="Country")
    return df

df = load_data()

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("# 🌍 Life Expectancy by Nation")
st.markdown(
    "<p style='color:#9ca3af;margin-top:-0.5rem;margin-bottom:1rem'>"
    "Exploring how long people live across the globe — and what drives the differences.</p>",
    unsafe_allow_html=True,
)

# ── Filters ─────────────────────────────────────────────────────────────────────
with st.expander("⚙️ Filters", expanded=False):
    all_continents = sorted(df["Continent"].unique())

    b1, b2 = st.columns(2)
    if b1.button("Select All", use_container_width=True):
        st.session_state["continents"] = all_continents
    if b2.button("Clear All", use_container_width=True):
        st.session_state["continents"] = []

    selected_continents = st.multiselect(
        "Continents", all_continents,
        default=st.session_state.get("continents", all_continents),
        key="continents",
    )
    le_range = st.slider(
        "Life Expectancy Range",
        float(df["Life_Expectancy"].min()),
        float(df["Life_Expectancy"].max()),
        (float(df["Life_Expectancy"].min()), float(df["Life_Expectancy"].max())),
        step=0.5,
    )
    show_gender = st.checkbox("Show gender breakdown in table", value=True)
    st.markdown(
        "<small style='color:#9ca3af'>Data sourced from WHO & World Bank (2022–2023).</small>",
        unsafe_allow_html=True,
    )

filtered = df[
    df["Continent"].isin(selected_continents) &
    df["Life_Expectancy"].between(*le_range)
]

# ── KPIs ───────────────────────────────────────────────────────────────────────
if not filtered.empty:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Countries", len(filtered))
    m2.metric("Global Average", f"{filtered['Life_Expectancy'].mean():.1f} yrs")
    best = filtered.loc[filtered["Life_Expectancy"].idxmax()]
    worst = filtered.loc[filtered["Life_Expectancy"].idxmin()]
    m3.metric("Highest", f"{best['Country']} ({best['Life_Expectancy']} yrs)")
    m4.metric("Lowest", f"{worst['Country']} ({worst['Life_Expectancy']} yrs)")

st.markdown("---")

# ── Choropleth map ─────────────────────────────────────────────────────────────
st.markdown("### Life Expectancy World Map")
fig_map = px.choropleth(
    filtered,
    locations="ISO3",
    color="Life_Expectancy",
    hover_name="Country",
    hover_data={
        "ISO3": False,
        "Life_Expectancy": ":.1f",
        "Life_Expectancy_Male": ":.1f",
        "Life_Expectancy_Female": ":.1f",
        "GDP_Per_Capita": ":$,.0f",
    },
    color_continuous_scale=["#312e81", "#6366f1", "#a5b4fc", "#e0e7ff"],
    range_color=[filtered["Life_Expectancy"].min(), filtered["Life_Expectancy"].max()],
    labels={
        "Life_Expectancy": "Life Expectancy",
        "Life_Expectancy_Male": "Male",
        "Life_Expectancy_Female": "Female",
        "GDP_Per_Capita": "GDP/Capita",
    },
)
fig_map.update_layout(
    **TEMPLATE["layout"],
    height=460,
    geo=dict(
        bgcolor="#111827",
        framecolor="#374151",
        showframe=True,
        showcoastlines=True,
        coastlinecolor="#374151",
        showland=True,
        landcolor="#1f2937",
        showocean=True,
        oceancolor="#111827",
        showlakes=False,
        showcountries=True,
        countrycolor="#374151",
    ),
    coloraxis_colorbar=dict(title="Years", tickfont=dict(color="#9ca3af")),
)
st.plotly_chart(fig_map, use_container_width=True)

# ── GDP vs Life Expectancy scatter ─────────────────────────────────────────────
st.markdown("### GDP per Capita vs. Life Expectancy")
st.markdown(
    "<p style='color:#9ca3af;font-size:0.85rem;margin-top:-0.75rem'>"
    "Wealthier nations tend to live longer — but the relationship is not linear.</p>",
    unsafe_allow_html=True,
)
fig_scatter = px.scatter(
    filtered,
    x="GDP_Per_Capita",
    y="Life_Expectancy",
    color="Continent",
    hover_name="Country",
    hover_data={
        "GDP_Per_Capita": ":$,.0f",
        "Life_Expectancy": ":.1f",
        "Continent": False,
    },
    color_discrete_sequence=px.colors.qualitative.Bold,
    labels={
        "GDP_Per_Capita": "GDP per Capita (USD)",
        "Life_Expectancy": "Life Expectancy (years)",
    },
    size_max=14,
    log_x=True,
)
fig_scatter.update_traces(marker=dict(size=9, opacity=0.85))
fig_scatter.update_layout(
    **TEMPLATE["layout"],
    height=480,
    legend=dict(
        orientation="h",
        yanchor="top", y=-0.15,
        xanchor="left", x=0,
        bgcolor="rgba(31,41,55,0.8)",
        bordercolor="#374151", borderwidth=1,
        font=dict(size=9),
    ),
    xaxis_tickprefix="$",
    yaxis_title="Life Expectancy (years)",
)
st.plotly_chart(fig_scatter, use_container_width=True)

# ── Top / Bottom bar charts ────────────────────────────────────────────────────
col_top, col_bot = st.columns(2)

with col_top:
    st.markdown("### Top 15 Countries")
    top15 = filtered.nlargest(15, "Life_Expectancy").sort_values("Life_Expectancy")
    fig_top = px.bar(
        top15, x="Life_Expectancy", y="Country", orientation="h",
        color="Life_Expectancy",
        color_continuous_scale=["#6366f1", "#a5b4fc"],
        labels={"Life_Expectancy": "Life Expectancy (yrs)"},
        hover_data={"Life_Expectancy": ":.1f"},
    )
    fig_top.update_layout(**TEMPLATE["layout"], height=440, coloraxis_showscale=False,
                          xaxis_title="Years", yaxis_title=None)
    st.plotly_chart(fig_top, use_container_width=True)

with col_bot:
    st.markdown("### Bottom 15 Countries")
    bot15 = filtered.nsmallest(15, "Life_Expectancy").sort_values("Life_Expectancy", ascending=False)
    fig_bot = px.bar(
        bot15, x="Life_Expectancy", y="Country", orientation="h",
        color="Life_Expectancy",
        color_continuous_scale=["#7f1d1d", "#ef4444"],
        labels={"Life_Expectancy": "Life Expectancy (yrs)"},
        hover_data={"Life_Expectancy": ":.1f"},
    )
    fig_bot.update_layout(**TEMPLATE["layout"], height=440, coloraxis_showscale=False,
                          xaxis_title="Years", yaxis_title=None)
    st.plotly_chart(fig_bot, use_container_width=True)

# ── Data table ─────────────────────────────────────────────────────────────────
st.markdown("### Full Data Table")
cols = ["Country", "Continent", "Region", "Life_Expectancy", "GDP_Per_Capita"]
if show_gender:
    cols = ["Country", "Continent", "Region", "Life_Expectancy",
            "Life_Expectancy_Male", "Life_Expectancy_Female", "GDP_Per_Capita"]

table_df = (
    filtered[cols]
    .sort_values("Life_Expectancy", ascending=False)
    .rename(columns={
        "Life_Expectancy": "Life Exp.",
        "Life_Expectancy_Male": "Male",
        "Life_Expectancy_Female": "Female",
        "GDP_Per_Capita": "GDP/Capita",
    })
)
fmt = {"Life Exp.": "{:.1f}", "GDP/Capita": "${:,.0f}"}
if show_gender:
    fmt["Male"] = "{:.1f}"
    fmt["Female"] = "{:.1f}"

st.dataframe(table_df.style.format(fmt), use_container_width=True, hide_index=True)

# ── Data sources ───────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("### Data Sources")
st.markdown("""
| Source | Data Used | Link |
|---|---|---|
| **World Health Organization (WHO)** | Life expectancy by country and sex | [who.int/data](https://www.who.int/data/gho/data/themes/mortality-and-global-health-estimates) |
| **World Bank** | GDP per capita (current USD) | [data.worldbank.org](https://data.worldbank.org/indicator/NY.GDP.PCAP.CD) |

**Notes:**
- Life expectancy figures represent **life expectancy at birth** — the average number of years a newborn is expected to live under current mortality conditions.
- Data reflects estimates for **2022–2023**. Figures are approximate and may vary slightly across sources.
- GDP per capita is in **current USD** and used as a proxy for national wealth. The scatter plot uses a log scale to better display the wide range of values.
""")
