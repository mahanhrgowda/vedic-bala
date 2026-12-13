# Vedic Bala Audit — Streamlit

A transparent birth-chart astronomy and Bala-audit dashboard.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and upload all files in this folder.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the main file path to `app.py`.
4. Deploy.

## Local installation

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## What this version calculates

- UTC conversion from local birth time and UTC offset
- Julian Day UT
- Lahiri sidereal planetary longitudes using Swiss Ephemeris
- Mean lunar node and opposite Ketu
- Sidereal Ascendant and Midheaven
- Whole-sign house labels
- Classical fixed Naisargika Bala values
- CSV and JSON audit exports

## What it deliberately does NOT claim

This release does not implement or certify the complete Parāśari Shadbala,
Bhava Bala, Ishta Phala or Kashta Phala mathematics. Those outputs remain
explicitly marked pending. A complete implementation requires a validated
version-specific adapter to a classical Jyotisha engine and test fixtures
against published worked examples. Do not treat empty fields as zero.

## Birth data defaults

- 1993-07-12, 12:26:01
- Chikkamagaluru, Karnataka, India
- 13.32 N, 75.77 E
- UTC offset +05:30
- Lahiri sidereal zodiac

## Important

This is an auditable astronomy and report scaffold, not a certified
astrological strength calculator. Record package versions and calculation
conventions whenever you compare results with other software.
