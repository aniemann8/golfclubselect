import json
from pathlib import Path

DATA_FILE = Path("clubs.json")

# --- Tuning knobs (simple + editable) ---
LIE_MULTIPLIERS = {
    "fairway": 1.00,
    "first_cut": 1.03,
    "rough": 1.07,
    "sand": 1.12,
}

# Wind adjustment: positive headwind makes it play longer; tailwind shorter.
# Rule-of-thumb: ~1 yard per mph for a mid-iron-ish shot (adjust to taste).
YARDS_PER_MPH_WIND = 1.0

# If you want a "safer" recommendation (more club), set to e.g. 2-5 yards.
SAFETY_YARDS = 0.0


def load_clubs() -> dict[str, float]:
    if not DATA_FILE.exists():
        return {}
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_clubs(clubs: dict[str, float]) -> None:
    DATA_FILE.write_text(json.dumps(clubs, indent=2, sort_keys=True), encoding="utf-8")


def prompt_float(prompt: str) -> float:
    while True:
        s = input(prompt).strip()
        try:
            return float(s)
        except ValueError:
            print("Please enter a number (e.g., 165 or 7.5).")


def prompt_choice(prompt: str, choices: list[str]) -> str:
    choices_lower = [c.lower() for c in choices]
    while True:
        s = input(prompt).strip().lower()
        if s in choices_lower:
            return s
        print(f"Choose one of: {', '.join(choices)}")


def add_or_update_club(clubs: dict[str, float]) -> None:
    name = input("Club name (e.g., 7i, PW, 3W, Driver): ").strip()
    if not name:
        print("Club name can't be empty.")
        return
    dist = prompt_float(f"Average carry distance for {name} (yards): ")
    clubs[name] = dist
    save_clubs(clubs)
    print(f"Saved: {name} = {dist:.0f} yd")


def list_clubs(clubs: dict[str, float]) -> None:
    if not clubs:
        print("No clubs saved yet. Add some first.")
        return
    print("\nYour clubs:")
    for name, dist in sorted(clubs.items(), key=lambda x: x[1]):
        print(f"  {name:>8} : {dist:.0f} yd")
    print("")


def effective_distance(base_yards: float, wind_mph: float, wind_type: str, lie: str) -> float:
    # Wind
    wind_sign = 0.0
    if wind_type == "head":
        wind_sign = +1.0
    elif wind_type == "tail":
        wind_sign = -1.0
    # crosswind -> 0 distance adjustment (v1)
    wind_adjust = wind_sign * wind_mph * YARDS_PER_MPH_WIND

    # Lie multiplier
    lie_mult = LIE_MULTIPLIERS[lie]

    # Safety bias
    played = (base_yards + wind_adjust + SAFETY_YARDS) * lie_mult
    return played


def recommend_club(clubs: dict[str, float]) -> None:
    if not clubs:
        print("No clubs saved yet. Add some first.")
        return

    base = prompt_float("Target distance (yards): ")

    wind_type = prompt_choice("Wind (head/tail/cross/none): ", ["head", "tail", "cross", "none"])
    wind_mph = 0.0
    if wind_type != "none":
        wind_mph = prompt_float("Wind speed (mph): ")

    lie = prompt_choice("Lie (fairway/first_cut/rough/sand): ", ["fairway", "first_cut", "rough", "sand"])

    played = effective_distance(base, wind_mph, wind_type, lie)

    # Choose club with closest distance to played yards
    club_list = sorted(clubs.items(), key=lambda x: x[1])
    best_name, best_dist = min(club_list, key=lambda x: abs(x[1] - played))

    print("\n--- Recommendation ---")
    print(f"Base distance:      {base:.1f} yd")
    print(f"Played distance:    {played:.1f} yd  (after wind/lie/safety)")
    print(f"Recommended club:   {best_name}  (~{best_dist:.0f} yd avg)")
    print("----------------------\n")


def main():
    clubs = load_clubs()

    while True:
        print("Golf Club Selector")
        print("1) Add/update club")
        print("2) List clubs")
        print("3) Recommend club")
        print("4) Quit")

        choice = input("Choose an option: ").strip()
        if choice == "1":
            add_or_update_club(clubs)
            clubs = load_clubs()  # reload to be safe
        elif choice == "2":
            list_clubs(clubs)
        elif choice == "3":
            recommend_club(clubs)
        elif choice == "4":
            print("Later.")
            break
        else:
            print("Enter 1, 2, 3, or 4.\n")


if __name__ == "__main__":
    main()
