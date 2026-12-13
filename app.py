from datetime import date, time
import json
import streamlit as st
import pandas as pd

from engine.pyjhora_adapter import run_engine_audit, inspect_engine
from engine.input_data import DEFAULT_BIRTH, validate_uploaded_audit

st.set_page_config(page_title="Vedic Bala Audit", page_icon="🪷", layout="wide")
st.title("Vedic Bala Audit")
st.caption("Parāśari strength audit • PyJHora integration • transparent calculation status")

with st.sidebar:
    st.header("Birth data")
    dob = st.date_input("Date", value=date(1993, 7, 12))
    tob = st.time_input("Local birth time", value=time(12, 26, 1), step=1)
    place = st.text_input("Place", value=DEFAULT_BIRTH["place"])
    lat = st.number_input("Latitude", value=13.32, format="%.6f")
    lon = st.number_input("Longitude", value=75.77, format="%.6f")
    tz = st.number_input("UTC offset (hours)", value=5.5, format="%.2f")
    ayanamsa = st.selectbox("Ayanāṃśa", ["LAHIRI"], index=0)
    node = st.selectbox("Rahu/Ketu", ["Mean node", "True node"], index=0)
    bhava_method = st.selectbox("Bhāva method", ["Sripati (PVR)", "Sripati (Astrodienst)", "Whole Sign"], index=0)
    run = st.button("Calculate audit", type="primary", use_container_width=True)

st.info(
    "Birth-time default is 12:26:01 IST. The previously uploaded JSON used 12:26:00; "
    "that one-second discrepancy is shown as an input warning when the file is loaded."
)

uploaded = st.file_uploader("Optional: load a previous audit JSON", type=["json"])
if uploaded:
    try:
        old = json.load(uploaded)
        warnings = validate_uploaded_audit(old)
        st.subheader("Imported audit validation")
        for w in warnings:
            st.warning(w)
        st.json(old.get("calculation_status", old.get("status", {})))
    except Exception as exc:
        st.error(f"Could not read JSON: {exc}")

with st.expander("Engine/API diagnostic", expanded=False):
    diagnostic = inspect_engine()
    st.json(diagnostic)

if run:
    birth = {
        "date": dob.isoformat(), "time": tob.strftime("%H:%M:%S"),
        "place": place, "latitude": float(lat), "longitude": float(lon),
        "timezone_hours": float(tz), "ayanamsa": ayanamsa,
        "node": node, "bhava_method": bhava_method,
    }
    with st.spinner("Computing astronomy and attempting PyJHora strength routines…"):
        result = run_engine_audit(birth)

    st.subheader("Calculation status")
    status = result["calculation_status"]
    c1, c2, c3 = st.columns(3)
    c1.metric("Astronomy", status["astronomy"])
    c2.metric("Ṣaḍbala", status["shadbala"])
    c3.metric("Bhāva Bala", status["bhava_bala"])
    if status.get("notes"):
        for note in status["notes"]:
            st.warning(note)

    if result.get("planetary_positions"):
        st.subheader("Planetary positions")
        st.dataframe(pd.DataFrame(result["planetary_positions"]), use_container_width=True, hide_index=True)

    if result.get("shadbala"):
        st.subheader("Ṣaḍbala")
        st.dataframe(pd.DataFrame(result["shadbala"]), use_container_width=True, hide_index=True)
    else:
        st.warning("No Ṣaḍbala totals returned by the installed engine/API. Missing values are intentionally not replaced with estimates.")

    if result.get("bhava_bala"):
        st.subheader("Bhāva Bala")
        st.dataframe(pd.DataFrame(result["bhava_bala"]), use_container_width=True, hide_index=True)
    else:
        st.warning("No 12-house Bhāva Bala values returned by the installed engine/API.")

    st.subheader("Engine calls")
    st.json(result.get("engine_calls", []))
    st.download_button("Download audit JSON", json.dumps(result, indent=2, ensure_ascii=False),
                       file_name="vedic_bala_audit.json", mime="application/json")
    if result.get("shadbala"):
        st.download_button("Download Ṣaḍbala CSV", pd.DataFrame(result["shadbala"]).to_csv(index=False),
                           file_name="shadbala.csv", mime="text/csv")
    if result.get("bhava_bala"):
        st.download_button("Download Bhāva Bala CSV", pd.DataFrame(result["bhava_bala"]).to_csv(index=False),
                           file_name="bhava_bala.csv", mime="text/csv")

st.divider()
st.caption("This app reports only values actually returned by the selected engine. PyJHora conventions may differ from Jagannatha Hora; compare like-for-like settings and record package versions.")
