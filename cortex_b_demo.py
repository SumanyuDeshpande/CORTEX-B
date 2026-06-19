import psutil
import requests
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

plt.rcParams.update({
    'figure.facecolor': '#0D1117',
    'axes.facecolor': '#161B22',
    'axes.edgecolor': '#30363D',
    'text.color': '#E6EDF3',
    'axes.labelcolor': '#E6EDF3',
    'xtick.color': '#8B949E',
    'ytick.color': '#8B949E',
    'grid.color': '#21262D',
    'grid.linewidth': 0.5,
    'font.family': 'DejaVu Sans',
})

def get_battery():
    battery = psutil.sensors_battery()
    if battery:
        return round(battery.percent), battery.power_plugged
    return 72, False

def get_location_and_weather():
    try:
        loc = requests.get("http://ip-api.com/json/", timeout=5).json()
        lat, lon = loc.get('lat', 19.076), loc.get('lon', 72.877)
        city = loc.get('city', 'Mumbai')
        weather = requests.get(
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m",
            timeout=5
        ).json()
        temp = weather['current']['temperature_2m']
        return city, round(temp, 1)
    except:
        return "Mumbai", 32.0

def calculate_target(distance_km, temp_c):
    base        = (distance_km / 10) * 10
    weather_hit = 5 if (temp_c > 35 or temp_c < 10) else 0
    buffer      = 15
    return int(min(100, max(20, base + weather_hit + buffer)))

def simulate_day(target):
    hours = np.linspace(0, 24, 480)

    # Standard BMS: charges to 100%, re-triggers at 85%
    normal, soc = [], 100.0
    for h in hours:
        drain = 3.0 if 8 <= h <= 22 else 0.4
        soc  -= drain / 20
        if soc <= 85:
            soc = min(100, soc + 6)
        normal.append(max(0, soc))

    # CORTEX-B: charges to target, re-triggers at target-20
    cortex, soc = [], float(target)
    for h in hours:
        drain = 3.0 if 8 <= h <= 22 else 0.4
        soc  -= drain / 20
        if soc <= target - 20:
            soc = min(target, soc + 6)
        cortex.append(max(0, soc))

    return hours, normal, cortex

def main():
    print("\n  CORTEX-B // Smart Battery Management System")
    print("  " + "─" * 44)

    current_soc, plugged = get_battery()
    city, temp = get_location_and_weather()

    print(f"\n  Battery : {current_soc}%  {'[charging]' if plugged else '[on battery]'}")
    print(f"  Location: {city}  |  Temp: {temp}°C")

    try:
        distance = float(input("\n  Destination distance in km [default 15]: ").strip() or "15")
    except Exception:
        distance = 15.0

    target = calculate_target(distance, temp)
    hours, normal, cortex = simulate_day(target)

    avg_n  = np.mean(normal)
    avg_c  = np.mean(cortex)
    saving = round((avg_n - avg_c) / avg_n * 100, 1)
    time_above_90_normal = np.sum(np.array(normal) > 90) / len(normal) * 100
    time_above_90_cortex = np.sum(np.array(cortex) > 90) / len(cortex) * 100

    # ── FIGURE ──────────────────────────────────────────────────────────────
    fig = plt.figure(figsize=(14, 8))
    fig.suptitle('CORTEX-B  ·  Smart Battery Management System',
                 fontsize=15, fontweight='bold', color='#58A6FF', y=0.98)

    gs = gridspec.GridSpec(2, 3, figure=fig, hspace=0.50, wspace=0.32)

    # ── STAT CARDS ──────────────────────────────────────────────────────────
    def stat_card(ax, big, big_color, small):
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values(): sp.set_edgecolor('#30363D')
        ax.text(0.5, 0.65, big, ha='center', va='center',
                fontsize=38, fontweight='bold', color=big_color, transform=ax.transAxes)
        ax.text(0.5, 0.25, small, ha='center', va='center',
                fontsize=9.5, color='#8B949E', transform=ax.transAxes,
                multialignment='center')

    ax1 = fig.add_subplot(gs[0, 0])
    stat_card(ax1, f'{current_soc}%', '#58A6FF', 'Current battery')

    target_color = '#3FB950' if target <= current_soc else '#E3B341'
    ax2 = fig.add_subplot(gs[0, 1])
    stat_card(ax2, f'{target}%', target_color,
              f'CORTEX-B target\n{distance} km · {temp}°C · {city}')

    ax3 = fig.add_subplot(gs[0, 2])
    stat_card(ax3, f'+{saving}%', '#3FB950',
              'Battery lifespan saved\nvs standard charging')

    # ── MAIN GRAPH ──────────────────────────────────────────────────────────
    ax = fig.add_subplot(gs[1, :])

    ax.fill_between(hours, normal, alpha=0.06, color='#F85149')
    ax.fill_between(hours, cortex, alpha=0.10, color='#3FB950')

    ax.plot(hours, normal, color='#F85149', linewidth=2.0,
            label='Standard BMS  (always → 100%)', alpha=0.9)
    ax.plot(hours, cortex, color='#3FB950', linewidth=2.5,
            label=f'CORTEX-B  (charges to {target}%)', alpha=1.0)

    # Danger zone
    ax.axhspan(90, 108, alpha=0.06, color='#F85149')
    ax.axhline(90, color='#F85149', linestyle='--', linewidth=0.8, alpha=0.45)
    ax.text(23.6, 91.5, '⚠ 90%', color='#F85149', fontsize=8, ha='right', alpha=0.65)

    # Time markers
    for xv, lbl in [(8, 'Wake'), (22, 'Sleep')]:
        ax.axvline(xv, color='#8B949E', linestyle=':', linewidth=0.7, alpha=0.4)
        ax.text(xv + 0.15, 3, lbl, color='#8B949E', fontsize=8)

    # Annotation arrow on cortex line
    mid = len(hours) // 2
    ax.annotate(
        f'Avg SoC: {avg_c:.0f}%\n(vs {avg_n:.0f}% standard)',
        xy=(hours[mid], cortex[mid]),
        xytext=(hours[mid] - 4, cortex[mid] - 22),
        fontsize=8.5, color='#3FB950',
        arrowprops=dict(arrowstyle='->', color='#3FB950', lw=1.2),
        bbox=dict(boxstyle='round,pad=0.4', facecolor='#161B22',
                  edgecolor='#3FB950', alpha=0.85)
    )

    ax.set_xlim(0, 24)
    ax.set_ylim(0, 108)
    ax.set_xlabel('Hour of day', fontsize=11, labelpad=8)
    ax.set_ylabel('Battery %', fontsize=11, labelpad=8)
    ax.set_title('24-hour simulation: Standard BMS vs CORTEX-B', fontsize=12, pad=10)
    ax.set_xticks(range(0, 25, 2))
    ax.set_xticklabels([f'{h:02d}:00' for h in range(0, 25, 2)], fontsize=8)
    ax.grid(True, alpha=0.25)
    ax.legend(loc='upper right', fontsize=10,
              facecolor='#21262D', edgecolor='#30363D', labelcolor='#E6EDF3')
    ax.set_ylim(0, 112)

    plt.tight_layout(rect=[0, 0, 1, 0.96])

    print(f"\n  CORTEX-B recommends  →  charge to {target}%")
    print(f"  Time spent above 90% : standard {time_above_90_normal:.0f}%  vs  CORTEX-B {time_above_90_cortex:.0f}% of the day")
    print(f"  Estimated lifespan gain : +{saving}%")
    print("\n  [opening graph...]\n")

    plt.show()

if __name__ == "__main__":
    main()
