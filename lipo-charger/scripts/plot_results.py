"""
plot_results.py
───────────────
Reads the CSV log produced by the Arduino serial monitor and
plots Voltage, Current, and State vs. Time for the CC-CV charge cycle.

Usage:
    python scripts/plot_results.py results/charge_log.csv
"""

import sys
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Load data ────────────────────────────────────────────────
csv_path = sys.argv[1] if len(sys.argv) > 1 else "results/charge_log.csv"
df = pd.read_csv(csv_path, names=["time_ms", "vbatt", "ibatt", "state", "pwm"])
df["time_s"] = df["time_ms"] / 1000.0

# ── State colour map ─────────────────────────────────────────
state_colors = {"CC": "#2196F3", "CV": "#FF9800", "DONE": "#4CAF50", "FAULT": "#F44336"}
df["color"] = df["state"].map(state_colors).fillna("#9E9E9E")

# ── Plot ─────────────────────────────────────────────────────
fig, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
fig.suptitle("Single-Cell LiPo CC-CV Charge Profile", fontsize=14, fontweight="bold")

# Voltage
axes[0].plot(df["time_s"], df["vbatt"], color="#E91E63", linewidth=1.5)
axes[0].axhline(4.2, color="grey", linestyle="--", linewidth=0.8, label="V_max = 4.2 V")
axes[0].axhline(3.0, color="orange", linestyle="--", linewidth=0.8, label="V_cutoff = 3.0 V")
axes[0].set_ylabel("Voltage (V)")
axes[0].legend(fontsize=8)
axes[0].grid(True, alpha=0.3)

# Current
axes[1].plot(df["time_s"], df["ibatt"], color="#3F51B5", linewidth=1.5)
axes[1].axhline(0.05, color="grey", linestyle="--", linewidth=0.8, label="I_term = 50 mA")
axes[1].set_ylabel("Current (A)")
axes[1].legend(fontsize=8)
axes[1].grid(True, alpha=0.3)

# PWM duty
axes[2].plot(df["time_s"], df["pwm"], color="#607D8B", linewidth=1.0)
axes[2].set_ylabel("PWM (0-255)")
axes[2].set_xlabel("Time (s)")
axes[2].grid(True, alpha=0.3)

# State background shading
for ax in axes:
    for state, grp in df.groupby("state"):
        for _, row in grp.iterrows():
            ax.axvspan(row["time_s"], row["time_s"] + 1,
                       alpha=0.03, color=state_colors.get(state, "#9E9E9E"))

# Legend for states
patches = [mpatches.Patch(color=c, label=s, alpha=0.4)
           for s, c in state_colors.items()]
fig.legend(handles=patches, loc="upper right", fontsize=8, title="State")

plt.tight_layout()
out = "results/charge_profile.png"
plt.savefig(out, dpi=150)
print(f"Saved → {out}")
plt.show()
