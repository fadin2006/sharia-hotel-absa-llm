"""From aspect sentiment to a budgeted improvement plan (0/1 knapsack).

Each candidate action targets one aspect, has a cost, and an expected gain =
  (share of negative mentions of that aspect) x (estimated rating impact) x (expected fix rate).
Choose the set of actions with the largest total gain within the budget.
All numbers below are ILLUSTRATIVE inputs, not results from the review corpus.
"""
import json
from pathlib import Path

ACTIONS = [  # name, aspect, cost (thousand SAR), negative share, rating impact, fix rate
    ("Halal certification and labelling at breakfast", "halal_food_assurance", 40, 0.18, 0.9, 0.8),
    ("Renovate prayer room and ablution area", "prayer_spaces_access", 120, 0.10, 0.7, 0.9),
    ("Prayer mats, qibla sign and Quran in every room", "prayer_equipment_direction", 25, 0.12, 0.5, 0.95),
    ("Soundproof windows on street side", "rooms", 150, 0.22, 0.6, 0.7),
    ("Front-desk training on prayer-time service", "prayer_times_assistance", 15, 0.06, 0.4, 0.8),
    ("Upgrade Wi-Fi", "facilities_services", 60, 0.15, 0.4, 0.9),
]

def knapsack(actions, budget):
    best = {0: (0.0, [])}                       # cost used -> (gain, chosen)
    for i, (name, aspect, cost, neg, impact, fix) in enumerate(actions):
        gain = neg * impact * fix
        for used, (g, chosen) in sorted(best.items(), reverse=True):
            c = used + cost
            if c <= budget and g + gain > best.get(c, (-1, None))[0]:
                best[c] = (g + gain, chosen + [i])
    used, (gain, chosen) = max(best.items(), key=lambda kv: kv[1][0])
    return used, gain, [actions[i] for i in chosen]

if __name__ == "__main__":
    used, gain, plan = knapsack(ACTIONS, budget=200)
    print(f"budget 200k SAR -> spend {used}k, expected gain {gain:.3f} (illustrative units)")
    for a in plan: print("  -", a[0], f"({a[2]}k)")
    out = Path(__file__).resolve().parents[1] / "outputs" / "demo_budget_plan_illustrative.json"
    out.write_text(json.dumps({"budget_k": 200, "spent_k": used, "gain": round(gain, 4),
                               "plan": [a[0] for a in plan]}, indent=2))
