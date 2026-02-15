import json
from pathlib import Path
import streamlit as st

DATA_FILE = Path("clubs.json")

LIE_MULTIPLIERS = {"fw": 1.00, "fc": 1.03, "r": 1.07, "s": 1.12}
WIND_FACTORS = {"n": 0.00, "c": 0.00, "wh": 0.04, "sh": 0.08, "wt": -0.03, "st": -0.06}

FRONT_HAZARD_CLEAR_YARDS = 5.0
BACK_HAZARD_CLEAR_YARDS = 5.0
SAFETY_YARDS = 0.0

def load_clubs():
    if not DATA_FILE.exists():
        return {}
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))

def save_clubs(clubs):
    DATA_FILE.write_text(json.dumps(clubs, indent=2, sort_keys=True), encoding="utf-8")

def played_distance(base_yards: float, wind: str, lie: str) -> float:
    wind_adjust = base_yards * WIND_FACTORS[wind]
    lie_mult = LIE_MULTIPLIERS[lie]
    return (base_yards + wind_adjust + SAFETY_YARDS) * lie_mult

st.set_page_config(page_title="Golf Club Selector", layout="centered")
st.title("🏌️ Golf Club Selector")

clubs = load_clubs()

tab1, tab2 = st.tabs(["Recommend", "Clubs"])

with tab2:
    st.subheader("Your clubs")
    if clubs:
        st.write({k: round(v, 1) for k, v in dict(sorted(clubs.items(), key=lambda x: x[1])).items()})
    else:
        st.info("No clubs saved yet.")

    st.divider()
    st.subheader("Add / update a club")
    club_name = st.text_input("Club (e.g., 7i, PW, 3W)")
    club_dist = st.number_input("Average carry (yards)", min_value=0.0, max_value=400.0, step=1.0)

    if st.button("Save club"):
        if club_name.strip():
            clubs[club_name.strip()] = float(club_dist)
            save_clubs(clubs)
            st.success(f"Saved {club_name.strip()} = {club_dist:.0f} yd")
            st.rerun()
        else:
            st.error("Club name can't be empty.")

with tab1:
    if not clubs:
        st.warning("Add clubs first in the Clubs tab.")
    else:
        base = st.number_input("Target distance (yards)", min_value=0.0, max_value=400.0, step=1.0)

        wind = st.selectbox("Wind", options=["n", "c", "wh", "sh", "wt", "st"],
                            format_func=lambda x: {
                                "n":"none", "c":"cross", "wh":"weak head", "sh":"strong head",
                                "wt":"weak tail", "st":"strong tail"
                            }[x])

        lie = st.selectbox("Lie", options=["fw", "fc", "r", "s"],
                           format_func=lambda x: {"fw":"fairway", "fc":"first cut", "r":"rough", "s":"sand"}[x])

        col1, col2 = st.columns(2)
        with col1:
            front_h = st.number_input("Front hazard (carry past) (optional)", min_value=0.0, max_value=400.0, step=1.0, value=0.0)
            use_front = st.checkbox("Use front hazard", value=False)
        with col2:
            back_h = st.number_input("Back hazard (stay short of) (optional)", min_value=0.0, max_value=500.0, step=1.0, value=0.0)
            use_back = st.checkbox("Use back hazard", value=False)

        played = played_distance(float(base), wind, lie)

        club_list = sorted(clubs.items(), key=lambda x: x[1])

        feasible = []
        for name, dist in club_list:
            ok = True
            if use_front:
                front_played = played_distance(float(front_h), wind, lie)
                if dist < front_played + FRONT_HAZARD_CLEAR_YARDS:
                    ok = False
            if use_back:
                back_played = played_distance(float(back_h), wind, lie)
                if dist > back_played - BACK_HAZARD_CLEAR_YARDS:
                    ok = False
            if ok:
                feasible.append((name, dist))

        pool = feasible if feasible else club_list
        best_name, best_dist = min(pool, key=lambda x: abs(x[1] - played))

        st.metric("Played distance (after wind/lie)", f"{played:.1f} yd")
        st.success(f"Recommended club: **{best_name}** (~{best_dist:.0f} yd)")

        if (use_front or use_back) and not feasible:
            st.warning("No club satisfied hazard constraints; showing closest overall match.")
