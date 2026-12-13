import json
from datetime import date, time
from io import StringIO

import pandas as pd
import streamlit as st

from engine.audit import build_audit
from engine.export import audit_to_csv

st.set_page_config(page_title="Vedic Bala Audit", page_icon="🪐", layout="wide")
st.title("Vedic Bala & Bhāva Audit")
st.caption("Parāśari Jyotiṣa · Lahiri sidereal framework · transparent calculation record")

with st.sidebar:
    st.header("Birth details")
    dob = st.date_input("Date of birth", value=date(1993, 7, 12))
    tob = st.time_input("Local birth time", value=time(12, 26, 1))
    place = st.text_input("Birthplace", "Chikkamagaluru, Karnataka, India")
    lat = st.number_input("Latitude", value=13.32, format="%.6f")
    lon = st.number_input("Longitude", value=75.77, format="%.6f")
    tz = st.number_input("UTC offset (hours)", value=5.5, step=0.25)
    ayan = st.selectbox("Ayanāṃśa", ["LAHIRI"], index=0)
    house_system = st.selectbox("House system for Bhāva analysis", ["Sripati (if supported)", "Whole Sign"], index=0)
    run = st.button("Calculate audit", type="primary", use_container_width=True)

st.info(
    "This application separates reproducible astronomy and fixed classical values "
    "from numerical Bala calculations that require a validated engine adapter. "
    "It never fills unavailable calculations with invented scores."
)

if run:
    birth = {
        "date": dob.isoformat(), "time": tob.isoformat(),
        "place": place, "latitude": float(lat), "longitude": float(lon),
        "timezone_hours": float(tz), "ayanamsa": ayan,
        "house_system": house_system,
    }
    with st.spinner("Calculating astronomical inputs and assembling audit…"):
        audit = build_audit(birth)
    st.session_state["audit"] = audit
    st.session_state["birth"] = birth

if "audit" in st.session_state:
    audit = st.session_state["audit"]
    st.subheader("Audit status")
    c1, c2, c3 = st.columns(3)
    c1.metric("Astronomy", audit["status"]["astronomy"])
    c2.metric("Complete Ṣaḍbala", audit["status"]["shadbala"])
    c3.metric("Bhāva Bala", audit["status"]["bhava_bala"])

    st.subheader("Birth chart inputs")
    st.json(audit["birth_chart"])

    st.subheader("Planetary positions")
    planets = pd.DataFrame(audit["planetary_positions"])
    st.dataframe(planets, use_container_width=True, hide_index=True)

    st.subheader("Naisargika Bala")
    nais = pd.DataFrame(audit["naisargika_bala"])
    st.dataframe(nais, use_container_width=True, hide_index=True)

    st.subheader("Ṣaḍbala component audit")
    components = pd.DataFrame(audit["shadbala_components"])
    st.dataframe(components, use_container_width=True, hide_index=True)

    st.subheader("Bhāva Bala audit")
    houses = pd.DataFrame(audit["bhava_bala"])
    st.dataframe(houses, use_container_width=True, hide_index=True)

    st.subheader("Iṣṭa / Kāṣṭa Phala")
    st.dataframe(pd.DataFrame(audit["ishta_kashta"]), use_container_width=True, hide_index=True)

    st.subheader("Calculation notes")
    for note in audit["notes"]:
        st.write(f"• {note}")

    csv = audit_to_csv(audit)
    st.download_button("Download audit CSV", csv, "vedic_bala_audit.csv", "text/csv")
    st.download_button(
        "Download audit JSON",
        json.dumps(audit, indent=2, ensure_ascii=False),
        "vedic_bala_audit.json",
        "application/json",
    )
else:
    st.subheader("Default birth profile")
    st.write("The sidebar is prefilled with the birth details used in the previous audit.")
    st.write("Select **Calculate audit** to generate the report.")
