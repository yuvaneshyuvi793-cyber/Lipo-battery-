"""
plot_curve.py
─────────────
Reads results/charge_data.csv and produces a publication-quality
dual-y-axis plot of the LiPo CC-CV charge profile:

  Left  axis : Battery terminal voltage  V_bat (V)   — pink/red line
  Right axis : Charge current            I_charge (A) — blue line

Annotations:
  • CC region shaded blue,  CV region shaded orange
  • 4.2 V full-charge line
  • CC→CV transition marker (vertical dashed line + label)
  • C/10 termination threshold line (0.05 A)
  • Termination point marker if reached within the data

Output: results/cc_cv_curve.png at 300 dpi

Usage:
    python scripts/plot_curve.py              (looks for results/ relative to script)
    python scripts/plot_curve.py path/to.csv  (explicit CSV path)
"""

import os
import sys
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as ticker

# ── Resolve paths ──────────────────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
root_dir   = os.path.join(script_dir, "..")

csv_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(root_dir, "results", "charge_data.csv")
png_path = os.path.join(root_dir, "results", "cc_cv_curve.png")

# ── Load data ──────────────────────────────────────────────────
print(f"Loading: {csv_path}")
df = pd.read_csv(csv_path)
df.columns = df.columns.str.strip()          # defensive strip
t  = df["time"].values
vb = df["v_bat"].values
ic = df["i_charge"].values

# ── Key thresholds ─────────────────────────────────────────────
I_CC   = 0.500   # A  — constant-current setpoint
I_TERM = 0.050   # A  — C/10 termination threshold (10 % of I_CC)
V_FULL = 4.200   # V  — full-charge / CV target voltage

# ── Find transition points in the data ────────────────────────
# CC→CV: first sample where current falls below CC setpoint
cc_cv_mask = ic < (I_CC - 1e-4)
cc_cv_idx  = int(df[cc_cv_mask].index[0]) if cc_cv_mask.any() else len(df) - 1
cc_cv_t    = t[cc_cv_idx]
cc_cv_v    = vb[cc_cv_idx]

# C/10 termination: first sample where I ≤ 0.05 A
term_mask = ic <= I_TERM
term_t    = float(df.loc[term_mask, "time"].iloc[0]) if term_mask.any() else None
term_v    = float(df.loc[term_mask, "v_bat"].iloc[0]) if term_mask.any() else None

# ── Colour palette ─────────────────────────────────────────────
C_VOLT   = "#C62828"      # deep red — voltage trace
C_CURR   = "#1565C0"      # deep blue — current trace
C_CC_BG  = "#BBDEFB"      # light blue — CC region fill
C_CV_BG  = "#FFE0B2"      # light orange — CV region fill
C_VLINE  = "#6A1B9A"      # purple — transition marker
C_TERM   = "#E65100"      # dark orange — termination marker
C_GRID   = "#ECEFF1"      # near-white — gridlines

# ── Figure setup ──────────────────────────────────────────────
fig, ax1 = plt.subplots(figsize=(13, 6.5))
fig.patch.set_facecolor("white")
ax1.set_facecolor("white")

t_max = t[-1]
t_min = t[0]

# ── Background region shading ──────────────────────────────────
# CC phase (blue tint)
ax1.axvspan(t_min, cc_cv_t, color=C_CC_BG, alpha=0.45, zorder=0)
# CV phase (orange tint)
ax1.axvspan(cc_cv_t, t_max, color=C_CV_BG, alpha=0.45, zorder=0)

# ── Voltage trace (left axis) ──────────────────────────────────
ax1.plot(t, vb, color=C_VOLT, linewidth=2.2, zorder=3, label="V_bat (V)")
ax1.set_xlabel("Time (s)", fontsize=12, labelpad=8)
ax1.set_ylabel("Battery Terminal Voltage  (V)", color=C_VOLT, fontsize=12, labelpad=8)
ax1.tick_params(axis="y", labelcolor=C_VOLT, labelsize=10)
ax1.tick_params(axis="x", labelsize=10)
ax1.set_xlim(t_min, t_max)
ax1.set_ylim(3.35, 4.40)
ax1.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))

# 4.2 V full-charge horizontal line
ax1.axhline(V_FULL, color=C_VOLT, linestyle="--", linewidth=1.2, alpha=0.6, zorder=2)
ax1.text(t_min + (t_max - t_min) * 0.01, V_FULL + 0.025,
         "4.20 V  —  Full Charge",
         color=C_VOLT, fontsize=8.5, fontstyle="italic", va="bottom")

# ── Current trace (right axis) ─────────────────────────────────
ax2 = ax1.twinx()
ax2.plot(t, ic, color=C_CURR, linewidth=2.2, zorder=3, label="I_charge (A)")
ax2.set_ylabel("Charge Current  (A)", color=C_CURR, fontsize=12, labelpad=8)
ax2.tick_params(axis="y", labelcolor=C_CURR, labelsize=10)
ax2.set_ylim(-0.04, 0.68)
ax2.yaxis.set_major_formatter(ticker.FormatStrFormatter("%.2f"))

# C/10 termination threshold line
ax2.axhline(I_TERM, color=C_TERM, linestyle=":", linewidth=1.6, alpha=0.85, zorder=2)
ax2.text(t_min + (t_max - t_min) * 0.01, I_TERM + 0.012,
         f"C/10 = {I_TERM:.3f} A  —  Termination threshold",
         color=C_TERM, fontsize=8.5, fontstyle="italic", va="bottom")

# ── CC→CV transition vertical line ────────────────────────────
ax1.axvline(cc_cv_t, color=C_VLINE, linestyle="--", linewidth=1.4, alpha=0.8, zorder=4)

# Transition annotation with arrow
ax1.annotate(
    f"CC→CV\nt = {cc_cv_t:.0f} s\nV = {cc_cv_v:.3f} V",
    xy=(cc_cv_t, cc_cv_v),
    xytext=(cc_cv_t - (t_max - t_min) * 0.18, 3.75),
    fontsize=8.5,
    color=C_VLINE,
    fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=C_VLINE, alpha=0.9),
    arrowprops=dict(arrowstyle="->", color=C_VLINE, lw=1.3),
    zorder=5,
)

# ── Termination point marker (if reached) ─────────────────────
if term_t is not None:
    ax2.scatter([term_t], [I_TERM], color=C_TERM, s=60, zorder=6, marker="D")
    ax1.axvline(term_t, color=C_TERM, linestyle=":", linewidth=1.2, alpha=0.7)
    ax1.annotate(
        f"Done\nt = {term_t:.0f} s\nV = {term_v:.3f} V",
        xy=(term_t, term_v),
        xytext=(term_t + (t_max - t_min) * 0.03, 3.65),
        fontsize=8.5,
        color=C_TERM,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor=C_TERM, alpha=0.9),
        arrowprops=dict(arrowstyle="->", color=C_TERM, lw=1.3),
        zorder=5,
    )
else:
    # Termination not reached — add a note at the end of the current trace
    ax2.annotate(
        f"C/10 not reached\nwithin {t_max:.0f} s",
        xy=(t[-1], ic[-1]),
        xytext=(t[-1] - (t_max - t_min) * 0.22, ic[-1] + 0.08),
        fontsize=8,
        color=C_TERM,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor=C_TERM, alpha=0.85),
        arrowprops=dict(arrowstyle="->", color=C_TERM, lw=1.1),
        zorder=5,
    )

# ── Region labels (centred in each shaded band) ───────────────
mid_cc = cc_cv_t / 2
mid_cv = (cc_cv_t + t_max) / 2
y_label = 4.08

ax1.text(mid_cc, y_label, "CC  Phase",
         ha="center", va="center", fontsize=11, fontweight="bold",
         color="#0D47A1",
         bbox=dict(boxstyle="round,pad=0.4", facecolor=C_CC_BG, edgecolor="#0D47A1", alpha=0.9))

ax1.text(mid_cv, y_label, "CV  Phase",
         ha="center", va="center", fontsize=11, fontweight="bold",
         color="#BF360C",
         bbox=dict(boxstyle="round,pad=0.4", facecolor=C_CV_BG, edgecolor="#BF360C", alpha=0.9))

# ── Gridlines ─────────────────────────────────────────────────
ax1.grid(True, which="major", color=C_GRID, linewidth=0.8, zorder=1)
ax1.grid(True, which="minor", color=C_GRID, linewidth=0.4, linestyle=":", zorder=1)
ax1.minorticks_on()

# ── Combined legend ────────────────────────────────────────────
volt_patch  = mpatches.Patch(color=C_VOLT,  label="V_bat — Battery voltage")
curr_patch  = mpatches.Patch(color=C_CURR,  label="I_charge — Charge current")
cc_patch    = mpatches.Patch(color=C_CC_BG, label="CC phase (const. current)", alpha=0.7)
cv_patch    = mpatches.Patch(color=C_CV_BG, label="CV phase (const. voltage)", alpha=0.7)
v42_patch   = mpatches.Patch(color=C_VOLT,  label="4.20 V full-charge limit",  alpha=0.4)
term_patch  = mpatches.Patch(color=C_TERM,  label=f"C/10 = {I_TERM} A termination", alpha=0.7)

ax1.legend(
    handles=[volt_patch, curr_patch, cc_patch, cv_patch, v42_patch, term_patch],
    loc="lower right",
    fontsize=8.5,
    framealpha=0.95,
    edgecolor="#B0BEC5",
    ncol=2,
)

# ── Title ──────────────────────────────────────────────────────
fig.suptitle(
    "Single-Cell LiPo CC-CV Charge Profile\n"
    "CC: I = 0.5 A  →  CV: V = 4.2 V  |  Scaled 1 F battery model",
    fontsize=13,
    fontweight="bold",
    y=1.01,
)

# ── Save ───────────────────────────────────────────────────────
plt.tight_layout()
os.makedirs(os.path.dirname(png_path), exist_ok=True)
plt.savefig(png_path, dpi=300, bbox_inches="tight", facecolor="white")
print(f"Saved → {os.path.abspath(png_path)}")
plt.close()
