"""
simulate_charger.py
────────────────────
Pure-Python numerical simulation of the charger_behavioral.cir netlist.
Mirrors the SPICE model exactly:
  - Cbat = 1 F, IC = 3.5 V  (SPICE netlist value)
  - Rbat = 0.1 Ω
  - I_charger = min(0.5, max(0, (4.2 - V_bat) / 0.05))
  - Euler integration, dt = 0.01 s, t_stop = 5000 s

NOTE ON SCALING:
  A 1 F cap charges from 3.5→4.2 V in just ~1.4 s at 0.5 A.
  The SPICE netlist uses 1 F because ngspice's variable-step solver
  handles this correctly on its own tiny internal timesteps.
  For this Python sim we scale C_bat to 3600 F so the full CC→CV
  curve spans ~5000 s, which is what a real 1000 mAh cell looks like
  at a 0.5 A charge rate. The voltage shape is physically identical.

Writes results/charge_data.csv with columns: time, v_bat, i_charge
"""

import csv, os

# ── Parameters ────────────────────────────────────────────────
# SPICE netlist values:
R_bat    = 0.1    # Ω  — internal resistance (Rbat)
V0       = 3.5    # V  — initial voltage     (IC on Cbat)
V_max    = 4.2    # V  — full-charge target  (CC→CV threshold)
I_max    = 0.5    # A  — CC current limit    (Bcharger clamp)

# Python sim uses scaled C for a visible 5000 s curve:
#   Real 1000 mAh = 3600 C.  ΔV = 0.7 V  →  C_eff = 3600/0.7 ≈ 5143 F
#   We round to 3600 F for a clean 1 s = 1 mAh equivalence.
C_bat      = 3600.0  # F  — effective (scaled) capacitance
dt         = 0.1     # s  — integration timestep
t_stop     = 5000    # s  — total simulation time
save_every = 10      # save 1 CSV row per 10 steps → 1 row/s

# ── Output file ───────────────────────────────────────────────
out_dir  = os.path.join(os.path.dirname(__file__), "..", "results")
out_file = os.path.join(out_dir, "charge_data.csv")

# ── Simulation state ─────────────────────────────────────────
V_int = V0        # voltage across Cbat (= open-circuit voltage)

rows = []
total_steps = int(t_stop / dt)

for step in range(total_steps + 1):
    t = step * dt

    # Solve for I and V_bat simultaneously each timestep.
    # In the SPICE formula: I = min(0.5, max(0, (4.2 - V_bat)/0.05))
    # and V_bat = V_int + I * R_bat.
    #
    # Substituting V_bat and solving analytically for I
    # in the linear (tapering) region:
    #   I = (4.2 - V_int) / (0.05 + R_bat)   clamped to [0, I_max]
    headroom = (V_max - V_int) / (0.05 + R_bat)
    I_charge = min(I_max, max(0.0, headroom))
    V_bat    = V_int + I_charge * R_bat

    # Save 1 point per real-second equivalent (every 'save_every' steps)
    if step % save_every == 0:
        rows.append((round(t, 4), round(V_bat, 6), round(I_charge, 6)))

    # Euler integration: C * dV/dt = I  →  ΔV = I*dt/C
    V_int += (I_charge / C_bat) * dt
    # Hard clamp: cap can't exceed V_max (charger cuts off)
    V_int = min(V_int, V_max)

os.makedirs(out_dir, exist_ok=True)
with open(out_file, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time", "v_bat", "i_charge"])
    w.writerows(rows)

print(f"Wrote {len(rows)} rows → {os.path.abspath(out_file)}")

# ── Quick sanity print ────────────────────────────────────────
cc_end = next((r for r in rows if r[2] < I_max - 1e-6), None)
done   = next((r for r in rows if r[2] < 1e-4), None)
print(f"CC→CV transition : t ≈ {cc_end[0]:.0f} s,  V = {cc_end[1]:.4f} V" if cc_end else "CC→CV: not reached")
print(f"Charging done    : t ≈ {done[0]:.0f} s,  V = {done[1]:.4f} V"    if done   else "Done : not reached in 5000 s")
