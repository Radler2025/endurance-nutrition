import math
from datetime import time
import streamlit as st

# ---------- Helpers ----------
def mifflin_st_jeor(weight_kg, height_cm, age, sex):
    if sex == "m":
        return 10*weight_kg + 6.25*height_cm - 5*age + 5
    else:
        return 10*weight_kg + 6.25*height_cm - 5*age - 161

def kcal_from_macros(c, p, f):
    return 4*c + 4*p + 9*f

def plan_macros(total_kcal_target, weight_kg, training_hours, training_carbs_g):
    protein_g = round(2.0 * weight_kg)

    if training_hours < 1.5:
        carbs_g_target = round(5.0 * weight_kg)
    elif training_hours <= 3.0:
        carbs_g_target = round(6.5 * weight_kg)
    else:
        carbs_g_target = round(8.0 * weight_kg)

    carbs_outside_g = max(0, carbs_g_target - int(training_carbs_g))
    kcal_after_pc = total_kcal_target - (4*carbs_g_target + 4*protein_g)
    fat_g = max(round(kcal_after_pc / 9), round(0.8 * weight_kg))

    current_kcal = kcal_from_macros(carbs_g_target, protein_g, fat_g)
    if current_kcal > total_kcal_target:
        delta_kcal = current_kcal - total_kcal_target
        delta_c = math.ceil(delta_kcal / 4)
        carbs_g_target = max(0, carbs_g_target - delta_c)
        carbs_outside_g = max(0, carbs_g_target - int(training_carbs_g))
        current_kcal = kcal_from_macros(carbs_g_target, protein_g, fat_g)

    return {
        "carbs_total_g": carbs_g_target,
        "carbs_training_g": int(training_carbs_g),
        "carbs_outside_g": carbs_outside_g,
        "protein_g": protein_g,
        "fat_g": fat_g,
        "kcal_total_from_macros": current_kcal
    }

def split_meals(training_start, training_hours, carbs_outside_g, protein_g, fat_g, prefer_small_breakfast):
    total_c = carbs_outside_g
    total_p = protein_g
    total_f = fat_g

    long_day = training_hours > 2.5
    if long_day and not prefer_small_breakfast:
        weights = {"Frühstück": 22, "Recovery": 12, "Mittag": 24, "Snack": 14, "Abend": 18, "Spät-Snack": 10}
    else:
        weights = {"Frühstück": 12, "Recovery": 12, "Mittag": 28, "Snack": 16, "Abend": 22, "Spät-Snack": 10}

    sum_w = sum(weights.values())

    p_weights = {"Frühstück": 14, "Recovery": 18, "Mittag": 18, "Snack": 14, "Abend": 20, "Spät-Snack": 16}
    sum_wp = sum(p_weights.values())

    f_weights = {"Frühstück": 14, "Recovery": 8, "Mittag": 20, "Snack": 18, "Abend": 28, "Spät-Snack": 12}
    sum_wf = sum(f_weights.values())

    meals = []
    for name in ["Frühstück", "Recovery", "Mittag", "Snack", "Abend", "Spät-Snack"]:
        c = round(total_c * weights[name] / sum_w)
        p = round(total_p * p_weights[name] / sum_wp)
        f = round(total_f * f_weights[name] / sum_wf)
        meals.append({
            "name": name,
            "carbs_g": c,
            "protein_g": p,
            "fat_g": f,
            "kcal": kcal_from_macros(c, p, f)
        })

    start_h = training_start.hour + training_start.minute/60
    end_h = start_h + training_hours

    time_plan = {
        "Frühstück": max(5.5, start_h - 2.0),
        "Recovery": end_h + 0.25,
        "Mittag": end_h + 1.5,
        "Snack": end_h + 3.5,
        "Abend": max(end_h + 6.0, 19.0),
        "Spät-Snack": max(end_h + 8.0, 21.0)
    }

    for m in meals:
        h = time_plan[m["name"]]
        hh = int(h) % 24
        mm = int(round((h - int(h))*60)) % 60
        m["time"] = f"{hh:02d}:{mm:02d}"

    return meals

# ---------- UI ----------
st.set_page_config(page_title="Endurance Nutrition Planner", page_icon="🥤", layout="centered")
st.title("🥤 Endurance Nutrition Planner")
st.caption("Logik: niedriger Aktivitätsfaktor (Alltag) + Trainingskcal separat • Defizit wird berücksichtigt • Trainings-Carbs werden getrennt erfasst")

with st.sidebar:
    st.subheader("🔧 Einstellungen (Standard für dich)")
    sex = st.selectbox("Geschlecht", ["m", "w"], index=0)
    weight_kg = st.number_input("Gewicht (kg)", min_value=40.0, max_value=140.0, value=90.0, step=0.5)
    height_cm = st.number_input("Größe (cm)", min_value=150.0, max_value=210.0, value=189.0, step=1.0)
    age = st.number_input("Alter", min_value=16, max_value=80, value=42, step=1)
    af = st.slider("Aktivitätsfaktor Alltag (niedrig)", min_value=1.2, max_value=1.4, value=1.3, step=0.01)
    deficit = st.number_input("Kaloriendefizit (kcal)", min_value=0, max_value=2000, value=500, step=50)

    st.markdown("---")
    st.subheader("🏁 Nächster Tag")
    training_start = st.time_input("Trainingsstart", value=time(9,0))
    training_hours = st.number_input("Trainingsdauer (h)", min_value=0.0, max_value=8.0, value=4.0, step=0.25)
    training_kcal = st.number_input("Kalorienverbrauch Training (kcal)", min_value=0, max_value=10000, value=3500, step=50)
    training_carbs_g = st.number_input("Kohlenhydrate während Training (g)", min_value=0, max_value=800, value=340, step=10)
    prefer_small_breakfast = st.checkbox("Kleines Frühstück bevorzugen (auch bei >2.5 h)", value=False)

st.subheader("📊 Tagesbilanz")
bmr = mifflin_st_jeor(weight_kg, height_cm, age, sex)
alltag_kcal = bmr * af
total_expenditure = alltag_kcal + training_kcal
target_intake = total_expenditure - deficit

c1, c2, c3, c4 = st.columns(4)
c1.metric("Grundumsatz (Mifflin)", f"{int(bmr)} kcal")
c2.metric("Alltag (AF x GU)", f"{int(alltag_kcal)} kcal")
c3.metric("Training", f"{int(training_kcal)} kcal")
c4.metric("Zielzufuhr", f"{int(target_intake)} kcal")

st.markdown("---")
mac = plan_macros(target_intake, weight_kg, training_hours, training_carbs_g)

colA, colB, colC, colD = st.columns(4)
colA.metric("Carbs gesamt", f'{mac["carbs_total_g"]} g', help="inkl. Trainingsverpflegung")
colB.metric("Protein", f'{mac["protein_g"]} g')
colC.metric("Fett", f'{mac["fat_g"]} g')
colD.metric("≈ Tages-kcal", f'{int(mac["kcal_total_from_macros"])} kcal')

st.caption(f'🧪 Davon **während Training**: {mac["carbs_training_g"]} g Carbs • **außerhalb**: {mac["carbs_outside_g"]} g Carbs')

st.markdown("### 🍽️ Mahlzeitenplan (außerhalb Training)")
meals = split_meals(training_start, training_hours, mac["carbs_outside_g"], mac["protein_g"], mac["fat_g"], prefer_small_breakfast)

total_kcal_outside = 0
for m in meals:
    total_kcal_outside += m["kcal"]
    with st.container(border=True):
        # Kopfzeile
        st.markdown(f"### {m['time']} – {m['name']}")
        # Prominente Kachel für kcal
        c1, c2 = st.columns([1, 2])
        with c1:
            st.metric(label="Gesamtkalorien", value=f"{m['kcal']} kcal")
        with c2:
            st.write(
                f"- **{m['carbs_g']} g** Kohlenhydrate  \n"
                f"- **{m['protein_g']} g** Protein  \n"
                f"- **{m['fat_g']} g** Fett"
            )

        # Beispiele (wie bisher)
        if m["name"] == "Frühstück":
            st.caption("Beispiel: Haferflocken + Banane + Whey + etwas Nussmus.")
        elif m["name"] == "Recovery":
            st.caption("Beispiel: Shake (Banane + Whey) + 50–70 g schnelle Carbs.")
        elif m["name"] == "Mittag":
            st.caption("Beispiel: Reis/Pasta + mageres Protein + Gemüse + 1 EL Öl.")
        elif m["name"] == "Snack":
            st.caption("Beispiel: Vollkornbrot + magerer Aufschnitt/Käse + Obst + Nüsse.")
        elif m["name"] == "Abend":
            st.caption("Beispiel: Pasta/Reis + Fleisch/Fisch/Tofu + Gemüse + 1 EL Öl.")
        elif m["name"] == "Spät-Snack":
            st.caption("Beispiel: Magerquark + Haferflocken + Honig + Nüsse.")

st.markdown(f"**Summe (außerhalb Training): ~{int(total_kcal_outside)} kcal**  •  "
            f"**Gesamt inkl. Training:** ~{int(total_kcal_outside + 4*mac['carbs_training_g'])} kcal")

st.markdown("---")
st.subheader("🧭 Regeln (kompakt)")
st.write(
    "- **Break-even Frühstück**: ab ~2.5 h → volles Frühstück; darunter reicht ein kleiner Snack.\n"
    "- **Protein**: ~2.0 g/kg an harten Tagen.\n"
    "- **Fett**: mind. 0.8 g/kg, Restkalorien gehen bevorzugt in Carbs.\n"
    "- **Trainings-Carbs** zählen zur Tagesbilanz, werden aber getrennt erfasst."
)

st.info("Tipp: Wenn du abends Heißhunger hast, erhöhe Fett leicht (+10–15 g) und reduziere Carbs minimal.")	
