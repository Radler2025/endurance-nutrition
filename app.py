import streamlit as st
import pandas as pd
import numpy as np
import datetime as dt

# ======================================
# 🔧 Seitenkonfiguration
# ======================================
st.set_page_config(
    page_title="Next Day Fueling",
    page_icon="🚴‍♂️",
    layout="wide"
)

st.title("🚀 Next Day Fueling – Analyse Dashboard")

# ======================================
# 📂 Datei laden
# ======================================
st.sidebar.header("📁 Datendatei auswählen")

uploaded_file = st.sidebar.file_uploader("Lade deine Excel- oder CSV-Datei hoch", type=["csv", "xlsx"])

if uploaded_file is not None:
    # CSV oder Excel erkennen
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    # ======================================
    # 🧹 Spaltennamen bereinigen
    # ======================================
    df.columns = (
        df.columns
          .astype(str)
          .str.replace('\n', ' ', regex=True)  # Zeilenumbrüche entfernen
          .str.strip()                         # Leerzeichen vorne/hinten weg
    )

    # 🔁 ggf. bekannte Schreibfehler korrigieren
    rename_map = {
        'Fküssigkeit in Liter': 'Flüssigkeit in Liter',
        'Fküssigkeitin Liter': 'Flüssigkeit in Liter',
        'Fküssigkeit': 'Flüssigkeit in Liter',
    }
    df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns}, inplace=True)

    # ======================================
    # 📊 Statistik berechnen
    # ======================================
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

    st.subheader("📈 Übersicht")

    col1, col2, col3 = st.columns(3)
    if "Gewicht" in df.columns:
        col1.metric("Ø Gewicht (kg)", f"{df['Gewicht'].mean():.1f}")
    if "Flüssigkeit in Liter" in df.columns:
        col2.metric("Ø Flüssigkeit (L)", f"{df['Flüssigkeit in Liter'].mean():.1f}")
    if "Training kcal IST" in df.columns:
        col3.metric("Ø Trainings-Kalorien", f"{df['Training kcal IST'].mean():.0f}")

    # ======================================
    # 📅 Zeitraumfilter
    # ======================================
    if "Datum" in df.columns:
        df["Datum"] = pd.to_datetime(df["Datum"], errors="coerce")
        min_date, max_date = df["Datum"].min(), df["Datum"].max()
        start, end = st.sidebar.date_input("Zeitraum", [min_date, max_date])
        mask = (df["Datum"] >= pd.to_datetime(start)) & (df["Datum"] <= pd.to_datetime(end))
        df = df.loc[mask]

    # ======================================
    # 📉 Grafiken
    # ======================================
    st.subheader("📉 Verlauf")

    if "Datum" in df.columns and "Gewicht" in df.columns:
        st.line_chart(df.set_index("Datum")["Gewicht"], use_container_width=True)

    if "Datum" in df.columns and "Flüssigkeit in Liter" in df.columns:
        st.line_chart(df.set_index("Datum")["Flüssigkeit in Liter"], use_container_width=True)

    # ======================================
    # 🧾 Tabellenansicht
    # ======================================
    with st.expander("📄 Datentabelle anzeigen"):
        st.dataframe(df, use_container_width=True)

else:
    st.info("⬆️ Bitte lade zuerst eine CSV- oder Excel-Datei hoch.")

# ======================================
# 🕒 Fußzeile
# ======================================
st.markdown("---")
st.caption("© 2025 Sebastian Mayr – Next Day Fueling")

