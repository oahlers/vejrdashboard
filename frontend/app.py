"""VejrDashboard — Streamlit frontend.

Interaktivt vejrdata-analyse- og prognoseværktøj.
Brugeren søger på en by, vælger et tidsinterval og ser grafer
over historiske vejrdata samt en 7-dages prognose.
En AI-assistent svarer på natursproglige spørgsmål om dataene.
"""

import os
from datetime import date, timedelta

import matplotlib.pyplot as plt
import pandas as pd
import requests
import streamlit as st

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")


# ---------------------------------------------------------------------------
# Sideopsætning
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="VejrDashboard",
    page_icon="🌤️",
    layout="wide",
)

st.title("🌤️ VejrDashboard")
st.caption("Interaktivt vejrdata-analyse- og prognoseværktøj — data fra Open-Meteo")

# ---------------------------------------------------------------------------
# Sidebar — søgning og datovælger
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("🔍 Søg")
    city_input = st.text_input("By", value="København", placeholder="F.eks. Aarhus")

    st.subheader("📅 Historisk periode")
    default_end = date.today() - timedelta(days=6)
    default_start = default_end - timedelta(days=29)
    start_date = st.date_input("Fra", value=default_start, max_value=default_end)
    end_date = st.date_input("Til", value=default_end, max_value=date.today() - timedelta(days=5))

    search_btn = st.button("Hent vejrdata", type="primary", use_container_width=True)

# ---------------------------------------------------------------------------
# Session state
# ---------------------------------------------------------------------------
if "geo" not in st.session_state:
    st.session_state["geo"] = None
if "weather_df" not in st.session_state:
    st.session_state["weather_df"] = None
if "stats" not in st.session_state:
    st.session_state["stats"] = None
if "forecast_df" not in st.session_state:
    st.session_state["forecast_df"] = None
if "weather_summary" not in st.session_state:
    st.session_state["weather_summary"] = ""
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []


# ---------------------------------------------------------------------------
# Hjælpefunktioner
# ---------------------------------------------------------------------------
def geocode(city: str) -> dict | None:
    try:
        r = requests.get(f"{BACKEND_URL}/geocode", params={"city": city}, timeout=10)
        if r.status_code == 200:
            return r.json()
        st.error(f"Kunne ikke finde '{city}': {r.json().get('detail', 'Ukendt fejl')}")
    except requests.exceptions.ConnectionError:
        st.error("Kunne ikke forbinde til backend. Er Docker Compose kørende?")
    return None


def fetch_historical(geo: dict, start: str, end: str) -> tuple[pd.DataFrame, dict] | tuple[None, None]:
    params = {
        "city": geo["city"],
        "latitude": geo["latitude"],
        "longitude": geo["longitude"],
        "start_date": start,
        "end_date": end,
    }
    try:
        r = requests.get(f"{BACKEND_URL}/weather/historical", params=params, timeout=20)
        if r.status_code == 200:
            body = r.json()
            df = pd.DataFrame(body["data"])
            df["date"] = pd.to_datetime(df["date"])
            return df, body["stats"]
        st.error(f"Fejl fra backend: {r.json().get('detail', 'Ukendt')}")
    except requests.exceptions.ConnectionError:
        st.error("Ingen forbindelse til backend.")
    return None, None


def fetch_forecast(geo: dict) -> pd.DataFrame | None:
    params = {
        "city": geo["city"],
        "latitude": geo["latitude"],
        "longitude": geo["longitude"],
    }
    try:
        r = requests.get(f"{BACKEND_URL}/weather/forecast", params=params, timeout=15)
        if r.status_code == 200:
            body = r.json()
            df = pd.DataFrame(body["forecast"])
            df["date"] = pd.to_datetime(df["date"])
            return df
    except requests.exceptions.ConnectionError:
        pass
    return None


def build_summary(city: str, df: pd.DataFrame, stats: dict) -> str:
    return (
        f"By: {city}\n"
        f"Periode: {df['date'].min().date()} til {df['date'].max().date()} ({len(df)} dage)\n"
        f"Gennemsnitstemperatur: {stats['temp_mean']:.1f}°C (std: {stats['temp_std']:.1f}°C)\n"
        f"Maks temperatur: {stats['temp_max']:.1f}°C\n"
        f"Min temperatur: {stats['temp_min']:.1f}°C\n"
        f"Samlet nedbør: {stats['total_precipitation']:.1f} mm\n"
        f"Gns. maks vindhastighed: {stats['avg_windspeed']:.1f} km/t\n"
    )


# ---------------------------------------------------------------------------
# Dataindlæsning ved klik
# ---------------------------------------------------------------------------
if search_btn and city_input:
    if start_date >= end_date:
        st.sidebar.error("Startdato skal være før slutdato.")
    else:
        with st.spinner(f"Henter data for {city_input}..."):
            geo = geocode(city_input)
            if geo:
                st.session_state["geo"] = geo
                df, stats = fetch_historical(
                    geo,
                    start_date.strftime("%Y-%m-%d"),
                    end_date.strftime("%Y-%m-%d"),
                )
                if df is not None:
                    st.session_state["weather_df"] = df
                    st.session_state["stats"] = stats
                    st.session_state["weather_summary"] = build_summary(geo["city"], df, stats)
                    st.session_state["chat_history"] = []

                fdf = fetch_forecast(geo)
                st.session_state["forecast_df"] = fdf

# ---------------------------------------------------------------------------
# Visning
# ---------------------------------------------------------------------------
geo = st.session_state.get("geo")
df: pd.DataFrame | None = st.session_state.get("weather_df")
stats: dict | None = st.session_state.get("stats")
fdf: pd.DataFrame | None = st.session_state.get("forecast_df")

if df is None:
    st.info("👈 Søg på en by i menuen til venstre for at se vejrdata.")
    st.stop()

# Overskrift
st.subheader(f"📍 {geo['city']}, {geo['country']}")
st.caption(f"Koordinater: {geo['latitude']:.4f}°N, {geo['longitude']:.4f}°Ø")

# Nøgletal
col1, col2, col3, col4 = st.columns(4)
col1.metric("🌡️ Gns. temperatur", f"{stats['temp_mean']:.1f} °C", f"±{stats['temp_std']:.1f} °C")
col2.metric("🔺 Maks temperatur", f"{stats['temp_max']:.1f} °C")
col3.metric("🔻 Min temperatur", f"{stats['temp_min']:.1f} °C")
col4.metric("🌧️ Samlet nedbør", f"{stats['total_precipitation']:.1f} mm")

st.divider()

# ---------------------------------------------------------------------------
# Grafer — historiske data
# ---------------------------------------------------------------------------
st.subheader("📊 Historiske vejrdata")

tab1, tab2, tab3 = st.tabs(["🌡️ Temperatur", "🌧️ Nedbør", "💨 Vind"])

with tab1:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df["date"], df["temperature_max"], label="Maks", color="#e74c3c", linewidth=1.5)
    ax.plot(df["date"], df["temperature_mean"], label="Gns.", color="#3498db", linewidth=2)
    ax.plot(df["date"], df["temperature_min"], label="Min", color="#2ecc71", linewidth=1.5)
    ax.fill_between(df["date"], df["temperature_min"], df["temperature_max"], alpha=0.1, color="#3498db")
    ax.set_xlabel("Dato")
    ax.set_ylabel("Temperatur (°C)")
    ax.set_title(f"Temperaturer — {geo['city']}")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    st.pyplot(fig)
    plt.close(fig)

with tab2:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(df["date"], df["precipitation"], color="#3498db", alpha=0.8, label="Nedbør (mm)")
    ax.set_xlabel("Dato")
    ax.set_ylabel("Nedbør (mm)")
    ax.set_title(f"Daglig nedbør — {geo['city']}")
    ax.legend()
    ax.grid(True, alpha=0.3, axis="y")
    fig.autofmt_xdate()
    st.pyplot(fig)
    plt.close(fig)

with tab3:
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df["date"], df["windspeed_max"], color="#9b59b6", linewidth=2, label="Maks vindhastighed")
    ax.fill_between(df["date"], 0, df["windspeed_max"], alpha=0.15, color="#9b59b6")
    ax.set_xlabel("Dato")
    ax.set_ylabel("Vindhastighed (km/t)")
    ax.set_title(f"Maks vindhastighed — {geo['city']}")
    ax.legend()
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    st.pyplot(fig)
    plt.close(fig)

# ---------------------------------------------------------------------------
# 7-dages prognose
# ---------------------------------------------------------------------------
st.divider()
st.subheader("🔮 7-dages prognose")

if fdf is not None and not fdf.empty:
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    # Temperatur
    axes[0].plot(fdf["date"], fdf["temperature_max"], "r-o", label="Maks", markersize=5)
    axes[0].plot(fdf["date"], fdf["temperature_mean"], "b-o", label="Gns.", markersize=5)
    axes[0].plot(fdf["date"], fdf["temperature_min"], "g-o", label="Min", markersize=5)
    axes[0].fill_between(fdf["date"], fdf["temperature_min"], fdf["temperature_max"], alpha=0.1)
    axes[0].set_title("Temperaturprognose (°C)")
    axes[0].legend()
    axes[0].grid(True, alpha=0.3)
    fig.autofmt_xdate()

    # Nedbør
    axes[1].bar(fdf["date"], fdf["precipitation"], color="#3498db", alpha=0.8)
    axes[1].set_title("Nedbørsprognose (mm)")
    axes[1].grid(True, alpha=0.3, axis="y")
    fig.autofmt_xdate()

    st.pyplot(fig)
    plt.close(fig)

    with st.expander("Se prognosedata som tabel"):
        display_fdf = fdf.copy()
        display_fdf["date"] = display_fdf["date"].dt.strftime("%d/%m/%Y")
        display_fdf.columns = ["Dato", "Maks °C", "Min °C", "Gns °C", "Nedbør mm", "Vind km/t"]
        st.dataframe(display_fdf, use_container_width=True, hide_index=True)
else:
    st.warning("Prognoser er ikke tilgængelige lige nu.")

# ---------------------------------------------------------------------------
# AI-assistent
# ---------------------------------------------------------------------------
st.divider()
st.subheader("🤖 Spørg AI-assistenten")
st.caption("Stil spørgsmål om vejrdataene på dansk — f.eks. 'Hvornår var det varmest?' eller 'Vil det regne i morgen?'")

# Vis chathistorik
for msg in st.session_state["chat_history"]:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Nyt spørgsmål
user_question = st.chat_input("Skriv dit spørgsmål her...")
if user_question:
    st.session_state["chat_history"].append({"role": "user", "content": user_question})
    with st.chat_message("user"):
        st.write(user_question)

    with st.chat_message("assistant"):
        with st.spinner("AI-assistenten tænker..."):
            try:
                payload = {
                    "question": user_question,
                    "city": geo["city"],
                    "weather_summary": st.session_state["weather_summary"],
                }
                r = requests.post(f"{BACKEND_URL}/ask", json=payload, timeout=60)
                if r.status_code == 200:
                    answer = r.json()["answer"]
                else:
                    answer = f"Beklager, der opstod en fejl: {r.json().get('detail', 'Ukendt')}"
            except requests.exceptions.ConnectionError:
                answer = "Kunne ikke forbinde til backend-serveren."
            except Exception as e:
                answer = f"Uventet fejl: {e}"

        st.write(answer)
        st.session_state["chat_history"].append({"role": "assistant", "content": answer})
