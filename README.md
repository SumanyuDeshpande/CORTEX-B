# CORTEX-B — Demo Prototype

Smart Battery Management System · Student Prototype · v0.1

---

## What this does

Runs a live demo that shows two things:
1. **Charge prediction** — reads your actual battery, your location, live weather, and tells you exactly how much charge you need
2. **Simulation graph** — shows a full 24hr battery curve comparing standard charging vs CORTEX-B side by side

---

## Setup (one time only)

Make sure you have Python 3 installed. Then run:

```bash
pip install -r requirements.txt
```

That installs 4 libraries: `psutil`, `requests`, `matplotlib`, `numpy`

---

## Run it

```bash
python cortex_b_demo.py
```

It will:
- Auto-detect your city and temperature (needs internet)
- Ask you to type a destination distance in km
- Open a graph window with the results

---

## What the output looks like

```
CORTEX-B // Smart Battery Management System

  Battery : 67%  [on battery]
  Location: Pune  |  Temp: 31.2°C

  Destination distance in km [default 15]: 12

  CORTEX-B recommends  →  charge to 37%
  Time spent above 90% : standard 59%  vs  CORTEX-B 0% of the day
  Estimated lifespan gain : +61.3%
```

Then a dark-themed graph opens showing the comparison.

---

## If something breaks

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| Location shows wrong city | That's fine, it's using your IP — doesn't affect the demo |
| Graph doesn't open | Try `pip install matplotlib --upgrade` |
| Battery shows 72% even on full charge | No battery sensor detected (desktop PC) — the demo still works |

---

## Files

```
cortex_b_demo.py     ← main script, run this
requirements.txt     ← dependencies
README.md            ← this file
```

---

## For the demo / pitch

When showing to investors or judges:
- Type `20` as the distance for a short commute scenario
- Type `60` for a long trip — watch the target % jump and the graph change
- Point out: the green line never goes above 90% → that's the degradation zone we avoid

---

*Built by [Your Name] & [Co-founder Name] · CORTEX-B · 2025*
