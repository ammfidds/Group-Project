import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import matplotlib.pyplot as plt
import folium
from streamlit_folium import st_folium
from sklearn.linear_model import LinearRegression
import os

# ================= Streamlit Config =================
st.set_page_config(page_title="Malaysia Forest Reserve Analysis", layout="wide")

# ================= Theme Variables =================
ACCENT = "#14B8A6"  # teal
ACCENT_BORDER = "rgba(20,184,166,0.30)"

# ================= Custom CSS (Enhanced UI + Dark Theme) =================
st.markdown(f"""
<style>

/* ✅ Hide Leaflet attribution (removes Leaflet / OSM / CARTO text) */
.leaflet-control-attribution {{
    display: none !important;
}}

/* App background */
.stApp {{
    background: radial-gradient(circle at top, #0b1a12 0%, #060c08 55%, #040705 100%);
    color: #eaffea;
}}

/* Sidebar background */
section[data-testid="stSidebar"] {{
    background-color: #08130d !important;
    border-right: 1px solid {ACCENT_BORDER};
}}
section[data-testid="stSidebar"] * {{
    color: #eaffea !important;
    font-size: 15px;
}}

/* Buttons */
.stButton>button {{
    border-radius: 12px !important;
    border: 1px solid {ACCENT_BORDER} !important;
    background: rgba(12, 28, 18, 0.55) !important;
    color: #d8ffe0 !important;
    padding: 0.55rem 1.0rem !important;
}}
.stButton>button:hover {{
    border: 1px solid rgba(34,211,238,0.75) !important;
    box-shadow: 0 0 10px rgba(34,211,238,0.18);
}}

/* Card style */
.card {{
    background: rgba(13, 33, 20, 0.62);
    border: 1px solid {ACCENT_BORDER};
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 0 30px rgba(20,184,166,0.06);
}}
.card h3 {{
    margin: 0px 0px 10px 0px;
    color: #eaffea;
}}
.card p, .card li {{
    color: rgba(232, 255, 232, 0.9);
    font-size: 15px;
    line-height: 1.6;
}}

/* SMALL CARD STYLE */
.small-card {{
    background: rgba(13, 33, 20, 0.62);
    border: 1px solid {ACCENT_BORDER};
    padding: 12px;
    border-radius: 14px;
    box-shadow: 0 0 20px rgba(20,184,166,0.05);
}}
.small-card h3 {{
    margin: 0px 0px 8px 0px;
    font-size: 26px;
    color: #eaffea;
}}
.small-card p {{
    margin: 0px 0px 10px 0px;
    font-size: 15px;
    line-height: 1.5;
    color: rgba(232, 255, 232, 0.9);
}}

/* Hero title */
.hero-title {{
    font-size: 48px;
    font-weight: 900;
    letter-spacing: 1px;
    margin-bottom: 4px;
}}
.hero-subtitle {{
    font-size: 30px;
    color: #a7f3d0;
    font-weight: 600;
    margin-bottom: 18px;
}}

/* Divider line */
.green-line {{
    height: 4px;
    width: 100%;
    background: linear-gradient(to right, {ACCENT}, rgba(20,184,166,0.05));
    border-radius: 6px;
    margin-bottom: 18px;
}}

/* Metric cards */
div[data-testid="stMetric"] {{
    background: rgba(13, 33, 20, 0.55);
    border: 1px solid {ACCENT_BORDER};
    padding: 12px;
    border-radius: 14px;
}}

/* Progress bar thin */
div[data-testid="stProgress"] > div > div > div {{
    background-color: {ACCENT} !important;
    height: 3px !important;
    border-radius: 20px !important;
}}
div[data-testid="stProgress"] > div {{
    height: 3px !important;
    border-radius: 20px !important;
}}

</style>
""", unsafe_allow_html=True)

# ================= Database Connection =================
@st.cache_resource
def get_conn():
    return sqlite3.connect("main.db", check_same_thread=False)

conn = get_conn()

# ================= Load Forest Data =================
def load_forest_data():
    df = pd.read_sql("SELECT * FROM 'Forest Reserve Area'", conn)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["year"] = df["date"].dt.year
    return df

# ======================================================
# ✅ PAGE SYSTEM (selectbox + next/previous buttons)
# ======================================================
pages = [
    "Home",
    "Focus 1",
    "Focus 2",
    "Focus 3",
    "Focus 4",
    "Focus 5"
]

if "page_index" not in st.session_state:
    st.session_state.page_index = 0

selected_page = st.sidebar.selectbox(" 🌳 Analysis of Malaysia’s Forest Reserve Area", pages, index=st.session_state.page_index)
st.session_state.page_index = pages.index(selected_page)
page = selected_page

# ======================================================
# NAVIGATION 
# ======================================================
progress = (st.session_state.page_index + 1) / len(pages)

# Page number + progress bar first
st.markdown(
    f"<div style='font-size:14px; opacity:0.85; margin-bottom:6px;'>Page {st.session_state.page_index+1} of {len(pages)}</div>",
    unsafe_allow_html=True
)
st.progress(progress)

# spacing
st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)

# Buttons below progress
top_left, top_mid, top_right = st.columns([1, 6, 1])

with top_left:
    if st.session_state.page_index > 0:
        if st.button("⬅ Previous", key="prev_btn"):
            st.session_state.page_index -= 1
            st.rerun()

with top_right:
    if st.session_state.page_index < len(pages) - 1:
        if st.button("Next ➡", key="next_btn"):
            st.session_state.page_index += 1
            st.rerun()

st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

# ======================================================
# HOME PAGE
# ======================================================
if page == "Home":
    st.markdown("<div class='hero-title'>🌲 PROTECTING OUR TREASURES</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-subtitle'>Malaysia Forest Reserve Dashboard</div>", unsafe_allow_html=True)
    st.markdown("<div class='green-line'></div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>📌 About This Dashboard</h3>
        <p>
        This dashboard integrates forest reserve trends with environmental indicators such as air pollution and GHG emissions.
        It helps explore forest coverage changes over time, compare state distribution, analyze relationships, and forecast future forest area.
        </p>
        <ul>
            <li>Forest Reserve Area Trend (2003–2021)</li>
            <li>State Forest Composition via Donut Maps</li>
            <li>Air Pollution vs Forest Area Regression</li>
            <li>GHG Emissions vs Forest Reserve Area Regression</li>
            <li>Forecasting Forest Area up to 2031</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)


# ======================================================
# PAGE 1: FOREST AREA TREND
# ======================================================
elif page == "Focus 1":
    st.title("🌲 Forest Reserve Area Trend")
   # ✅ Custom subtitle (individual styling)
    st.markdown("""
    <p style="
        font-size:20px;
        font-weight:700;
        color:#bfffd3;
        margin-top:-10px;
        margin-bottom:18px;
    ">
    📌 Annual trend of total forest reserve area in Malaysia (2003–2021)
    </p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='green-line'></div>", unsafe_allow_html=True)

    df = load_forest_data()
    df = df[(df["year"] >= 2003) & (df["year"] <= 2021)]
    df["area"] = pd.to_numeric(df["area"], errors="coerce")
    df = df.dropna(subset=["area"])

    yearly_area = df.groupby("year", as_index=False)["area"].sum()

    max_row = yearly_area.loc[yearly_area["area"].idxmax()]
    min_row = yearly_area.loc[yearly_area["area"].idxmin()]

    kpi1, kpi2 = st.columns(2)
    with kpi1:
        st.metric("🌿 Highest Forest Area", f"{max_row['area']:,.0f} ha", f"Year: {int(max_row['year'])}")
    with kpi2:
        st.metric("🍂 Lowest Forest Area", f"{min_row['area']:,.0f} ha", f"Year: {int(min_row['year'])}")

    fig = px.line(yearly_area, x="year", y="area", markers=True,
                  title="Forest Reserve Area Trend (2003–2021)")
    fig.update_traces(
        line=dict(color="#3B82F6", width=4),
        marker=dict(size=5, color="#EF4444"),
        hovertemplate="<b>Year</b>: %{x}<br><b>Area</b>: %{y:,.0f} ha<extra></extra>"
    )
    fig.update_layout(xaxis_title="Year", yaxis_title="Forest Area (ha)", template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

    start_val = yearly_area.iloc[0]["area"]
    end_val = yearly_area.iloc[-1]["area"]

    if end_val > start_val:
        trend_text = "an <b>overall increasing trend</b>"
    elif end_val < start_val:
        trend_text = "an <b>overall decreasing trend</b>"
    else:
        trend_text = "a <b>stable trend</b>"

    st.markdown(f"""
    <div class="small-card">
        <h3>🧠 Interpretation</h3>
        <p>
        The forest reserve area reached its highest level in <b>{int(max_row['year'])}</b>
        with <b>{max_row['area']:,.0f} ha</b>, while the lowest was recorded in <b>{int(min_row['year'])}</b>
        with <b>{min_row['area']:,.0f} ha</b>.
        </p>
        <p>
        From 2003 to 2021, the data shows {trend_text}. This may reflect influences of land-use policies,
        conservation efforts, deforestation, or reforestation programs.
        </p>
    </div>
    """, unsafe_allow_html=True)



# ======================================================
# PAGE 2: Forest Reserve Hotspots
# ======================================================

elif page == "Focus 2":

    st.title("FOREST RESERVE HOTSPOTS")

    st.markdown("""
    <p style="
        font-size:20px;
        font-weight:700;
        color:#bfffd3;
        margin-top:-10px;
        margin-bottom:18px;
    ">
    📌 Where are Malaysia’s largest forest reserves located?
    </p>
    """, unsafe_allow_html=True)
   
    st.markdown("<div class='green-line'></div>", unsafe_allow_html=True)

    data = {
        "State": ["SARAWAK", "SABAH", "PAHANG", "PERAK", "JOHOR", "KELANTAN", "TERENGGANU", "KEDAH",
                  "SELANGOR", "NEGERI SEMBILAN", "MELAKA", "PULAU PINANG", "PERLIS", "KUALA LUMPUR",
                  "PUTRAJAYA", "LABUAN"],
        "Area_km2": [124450, 73631, 36137, 21035, 19210, 15099, 13035, 9500, 8104, 6686, 1664, 1048,
                     821, 243, 148, 92],
        "Forest_km2": [39648.80, 35744.68, 15882.98, 9868.48, 3345.02, 4392.61, 5060.19, 3445.3,
                       248.06, 1192.64, 50.79, 24.48, 56.99, 11.44, 1.48, 0.0],
        "Lat": [2.5, 5.2, 3.75, 4.75, 1.9, 5.5, 5.2, 6.1, 3.4, 2.8, 2.2, 5.3, 6.6, 3.13, 2.93, 5.28],
        "Lon": [113, 117, 102.25, 101, 103.5, 102, 103, 100.4, 101.1, 102.3, 102.4, 100.3, 100.25,
                101.7, 101.7, 115.25]
    }

    df = pd.DataFrame(data)

    # Compute forest / non forest
    df["Non_Forest_km2"] = df["Area_km2"] - df["Forest_km2"]
    df["Percent_Forest"] = (df["Forest_km2"] / df["Area_km2"]) * 100
    df["Percent_NonForest"] = 100 - df["Percent_Forest"]

    # Create donut folder
    os.makedirs("donuts", exist_ok=True)

    # Generate donut icons
    for _, row in df.iterrows():
        fig, ax = plt.subplots(figsize=(2, 2))
        ax.pie(
            [row["Forest_km2"], row["Non_Forest_km2"]],
            labels=["", ""],
            colors=[ACCENT, "#ef4444"],
            startangle=90,
            wedgeprops={'width': 0.4, 'edgecolor': 'white'}
        )
        ax.text(0, 0, f"{row['Percent_Forest']:.1f}%", ha="center", va="center",
                fontsize=10, color="white")
        plt.axis("equal")
        plt.savefig(f"donuts/{row['State']}.png", transparent=True)
        plt.close()

    # KPI Cards
    highest = df.loc[df["Forest_km2"].idxmax()]
    lowest = df.loc[df["Forest_km2"].idxmin()]

    c1, c2 = st.columns(2)
    c1.metric("🌲 Highest Forest Area", highest["State"], f"{highest['Forest_km2']:.0f} km²")
    c2.metric("🪾 Lowest Forest Area", lowest["State"], f"{lowest['Forest_km2']:.0f} km²")

    # Interpretation Box on LEFT (Above Map)
    st.markdown(f"""
    <div class="small-card" style="margin-bottom:18px;">
        <h3>📌 NOTE </h3>
        <p style="opacity:0.95; font-size:15px; line-height:1.7;">
            The donut markers illustrate forest reserve composition across Malaysian states.
            <b style="color:{ACCENT};">Turquoise</b> represents the <b>Forest Reserve Area</b>,
            while <b style="color:#ef4444;">red</b> represents the <b>Non-Forest Area</b>.
      
    """, unsafe_allow_html=True)

    # FULL SCREEN MAP
    m = folium.Map(
        location=[4.5, 109],
        zoom_start=6,
        tiles="CartoDB Voyager"
    )

    for _, row in df.iterrows():
        icon_path = f"donuts/{row['State']}.png"
        if os.path.exists(icon_path):
            icon = folium.features.CustomIcon(icon_path, icon_size=(45, 45))

            tooltip_html = f"""
            <div style="font-size:14px; line-height:1.4;">
                <b>{row['State']}</b><br>
                🌲 <b>Forest Reserve:</b> {row['Percent_Forest']:.1f}%<br>
                🚫 <b>Non-Forest:</b> {row['Percent_NonForest']:.1f}%<br>
                <hr style="margin:6px 0px;">
                <b>Forest Reserve Area:</b> {row['Forest_km2']:.0f} km²<br>
                <b>Area of Land:</b> {row['Non_Forest_km2']:.0f} km²
            </div>
            """

            folium.Marker(
                location=[row["Lat"], row["Lon"]],
                icon=icon,
                tooltip=folium.Tooltip(tooltip_html, sticky=True)
            ).add_to(m)

    # FULL WIDTH MAP
    st_folium(m, width=None, height=450)



# ======================================================
# ✅ PAGE 3: POLLUTION vs FOREST
# ======================================================
elif page == "Focus 3":

    st.title("AIR POLLUTION IMPACT ON FOREST RESERVE AREA")
    st.markdown("""
    <p style="
        font-size:20px;
        font-weight:700;
        color:#bfffd3;
        margin-top:-10px;
        margin-bottom:18px;
    ">
   📌 Does rising air pollution relate to forest reserve changes ?"
    </p>
    """, unsafe_allow_html=True)
   

    st.markdown("<div class='green-line'></div>", unsafe_allow_html=True)

    forest = load_forest_data()
    pollution = pd.read_sql("SELECT * FROM air_pollution", conn)

    pollution["date"] = pd.to_datetime(pollution["date"], errors="coerce")
    pollution.dropna(subset=["date"], inplace=True)
    pollution["year"] = pollution["date"].dt.year
    pollution["pollutant"] = pollution["pollutant"].str.upper().str.replace(" ", "")
    pollution["concentration"] = pd.to_numeric(pollution["concentration"], errors="coerce")
    pollution.dropna(subset=["concentration"], inplace=True)

    forest_yearly = forest.groupby("year", as_index=False)["area"].sum().rename(columns={"area": "forest_area"})

    YEAR_START, YEAR_END = 2017, 2021
    forest_yearly = forest_yearly.query("@YEAR_START <= year <= @YEAR_END")
    pollution = pollution.query("@YEAR_START <= year <= @YEAR_END")

    used_pollutants = sorted(pollution["pollutant"].unique().tolist())
    selected = st.sidebar.selectbox("Select Pollutant", used_pollutants)

    pollution_yearly = pollution.groupby(["year", "pollutant"])["concentration"].mean().reset_index()
    wide_pollution = pollution_yearly.pivot(index="year", columns="pollutant", values="concentration").reset_index()
    merged = pd.merge(forest_yearly, wide_pollution, on="year")

    df = merged[["year", "forest_area", selected]].dropna().rename(columns={selected: "concentration"})

    model = LinearRegression().fit(df[["concentration"]], df["forest_area"])
    r2 = model.score(df[["concentration"]], df["forest_area"])
    slope = model.coef_[0]
    relation = "Positive" if slope > 0 else "Negative"

    # KPI Card Style (better than default)
    st.markdown(f"""
    <div class="small-card" style="margin-top:10px; margin-bottom:18px;">
        <h3>Relationship</h3> <p style="font-size:25px; font-weight:900; margin:0; color:#eaffea;">
            {relation}
        </p>
        <p style="margin-top:6px; color:#bfffd3; font-weight:700;">
            R² = {r2:.3f}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Dynamic title above graph
    st.markdown(f"""
    <h2 style="
        font-size:20px;
        font-weight:900;
        letter-spacing:1px;
        text-transform:uppercase;
        margin-top:20px;
        margin-bottom:10px;
        color:#eaffea;
    ">
        {selected} IMPACT ON FOREST RESERVE AREA
    </h2>
    """, unsafe_allow_html=True)

    fig = px.scatter(df, x="concentration", y="forest_area", trendline="ols", title="")

    fig.update_layout(
        template="plotly_dark",
        xaxis_title=f"{selected} Concentration",
        yaxis_title="Forest Reserve Area (ha)" 
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown(f"""
    <div class="card">
        <h3>🧠 Interpretation</h3>
        <p>
        The regression shows a <b>{relation.lower()}</b> relationship between <b>{selected}</b> concentration and forest reserve area.
        The model explains approximately <b>{r2:.2f}</b> of variance (R²).
        </p>
    </div>
    """, unsafe_allow_html=True)


# ======================================================
#  PAGE 4: GHG vs FOREST 
# ======================================================
elif page == "Focus 4":

    st.title("EMISSIONS IMPACT ON FOREST RESERVES")
    st.markdown("""
    <p style="
        font-size:20px;
        font-weight:700;
        color:#bfffd3;
        margin-top:-10px;
        margin-bottom:18px;
    ">
   📌 Are rising greenhouse gas emissions linked to forest reserve decline ?
    </p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='green-line'></div>", unsafe_allow_html=True)

    forest = load_forest_data()
    ghg = pd.read_sql("SELECT * FROM Ghg_emissions", conn)

    ghg["date"] = pd.to_datetime(ghg["date"], errors="coerce")
    ghg.dropna(subset=["date"], inplace=True)
    ghg["year"] = ghg["date"].dt.year
    ghg["source"] = ghg["source"].str.upper()
    ghg["emissions"] = pd.to_numeric(ghg["emissions"], errors="coerce")
    ghg = ghg[~ghg["source"].isin(["TOTAL", "NET"])]

    forest_yearly = forest.groupby("year", as_index=False)["area"].sum().rename(columns={"area": "forest_area"})
    ghg_yearly = ghg.groupby(["year", "source"])["emissions"].sum().reset_index()
    wide_ghg = ghg_yearly.pivot(index="year", columns="source", values="emissions").reset_index()
    merged = pd.merge(forest_yearly, wide_ghg, on="year")

    sources = [col for col in merged.columns if col not in ["year", "forest_area"]]
    selected = st.sidebar.selectbox("Select GHG Source", sorted(sources))

    df = merged[["year", "forest_area", selected]].dropna().rename(columns={selected: "emissions"})

    model = LinearRegression().fit(df[["emissions"]], df["forest_area"])
    r2 = model.score(df[["emissions"]], df["forest_area"])
    slope = model.coef_[0]
    relation = "Positive" if slope > 0 else "Negative"

    # KPI Card Style
    st.markdown(f"""
    <div class="small-card" style="margin-top:10px; margin-bottom:18px;">
        <h3>Relationship</h3>
        <p style="font-size:25px; font-weight:900; margin:0; color:#eaffea;">
            {relation}
        </p>
        <p style="margin-top:6px; color:#bfffd3; font-weight:700;">
            R² = {r2:.3f}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Dynamic title above graph
    st.markdown(f"""
    <h2 style="
        font-size:20px;
        font-weight:900;
        letter-spacing:1px;
        text-transform:uppercase;
        margin-top:20px;
        margin-bottom:10px;
        color:#eaffea;
    ">
        {selected} IMPACT ON FOREST RESERVE AREA
    </h2>
    """, unsafe_allow_html=True)

    # Scatter plot
    fig = px.scatter(df, x="emissions", y="forest_area", trendline="ols", title="")

    fig.update_layout(
        template="plotly_dark",
        xaxis_title=f"{selected} Emissions",
        yaxis_title="Forest Reserve Area (ha)"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Interpretation Card
    st.markdown(f"""
    <div class="card">
        <h3>📝 Interpretation</h3>
        <p>
        The regression shows a <b>{relation.lower()}</b> relationship between <b>{selected}</b> emissions and forest reserve area.
        The model explains approximately <b>{r2:.2f}</b> of variance (R²).
        </p>
    </div>
    """, unsafe_allow_html=True)


# ======================================================
# PAGE 5: FOREST FORECAST
# ======================================================
elif page == "Focus 5":
    st.title("FUTURE FOREST RESERVE OUTLOOK")
    st.markdown("""
    <p style="
        font-size:20px;
        font-weight:700;
        color:#bfffd3;
        margin-top:-10px;
        margin-bottom:18px;
    ">
  📌 What will Malaysia’s forest reserve area look like in the next 6 years (2026–2031)
    </p>
    """, unsafe_allow_html=True)

    st.markdown("<div class='green-line'></div>", unsafe_allow_html=True)

    df = load_forest_data()
    yearly = df.groupby("year", as_index=False)["area"].sum().rename(columns={"area": "forest_area"})
    model = LinearRegression().fit(yearly[["year"]], yearly["forest_area"])

    future_years = pd.DataFrame({"year": np.arange(2026, 2032)})
    future_years["forest_area"] = model.predict(future_years[["year"]])

    # Chart
    fig = go.Figure()

    # Bars (Predicted Area)
    fig.add_trace(
        go.Bar(
            x=future_years["year"],
            y=future_years["forest_area"],
            name="Forecasted Area",
            hovertemplate="<b>Year</b>: %{x}<br><b>Prediction Forest Reserve Area</b>: %{y:,.0f} ha<extra></extra>"
        )
    )

    #  Line Trend
    fig.add_trace(
        go.Scatter(
            x=future_years["year"],
            y=future_years["forest_area"],
            name="Forecast Trend",
            mode="lines+markers",
            hovertemplate="<b>Year</b>: %{x}<br><b>Prediction Forest Reserve Area</b>: %{y:,.0f} ha<extra></extra>"
        )
    )

    fig.update_layout(
        title="Forecasted Forest Reserve Area (2026–2031)",
        xaxis_title="Year",
        yaxis_title="Forest Area (ha)",
        template="plotly_dark"
    )

    st.plotly_chart(fig, use_container_width=True)

    #  Discussion
    st.markdown("""
    <div class="card">
        <h3>📝 DISCUSSION</h3>
        <p>
        The forecast uses a linear regression model to extend the historical forest reserve trend.
        This projection helps policymakers estimate future reserve coverage under current patterns.
        </p>
    </div>
    """, unsafe_allow_html=True)
