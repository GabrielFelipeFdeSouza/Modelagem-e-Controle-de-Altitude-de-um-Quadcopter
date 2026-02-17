#!/usr/bin/env python3
"""
Finite-frequency identification (implementation inspired by
"Identification of the Quadcopter Vertical Translation Dynamics" — Alexandrov et al.)

Usage:
    python ff_identification.py

Place 'saida_voo_z.csv' in the same folder. Requires: numpy, scipy, pandas, matplotlib.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import minimize
from scipy import signal
import sys, os

# ---------- USER CONFIG ----------
CSV_FILENAME = "saida_voo_z.csv"
# Test frequencies in rad/s (as in paper)
w_test = np.array([0.5, 1.0, 2.0, 4.0, 8.0, 15.0])
# Number of seconds integration window to use (None -> use all record)
USE_FULL_RECORD = True
# ----------------------------------

if not os.path.exists(CSV_FILENAME):
    print(f"File '{CSV_FILENAME}' not found. Put it in this folder and run again.")
    sys.exit(1)

# Load CSV (expected columns: t_ms, z_m, vz_cm_s, thrOut_cmd)
df = pd.read_csv(CSV_FILENAME)
print("Columns found:", list(df.columns))
if 't_ms' not in df.columns or 'vz_cm_s' not in df.columns or 'thrOut_cmd' not in df.columns:
    print("CSV must contain columns: t_ms, vz_cm_s, thrOut_cmd")
    sys.exit(1)

t_raw = df['t_ms'].values.astype(float) / 1000.0
y_raw = df['vz_cm_s'].values.astype(float) / 100.0   # cm/s -> m/s
u_raw = df['thrOut_cmd'].values.astype(float)

# keep finite samples
mask = np.isfinite(t_raw) & np.isfinite(y_raw) & np.isfinite(u_raw)
t_raw = t_raw[mask]; y_raw = y_raw[mask]; u_raw = u_raw[mask]

# Uniform resampling (lsim not used here but uniform t simplifies integration)
dt = np.median(np.diff(t_raw))
t = np.arange(t_raw[0], t_raw[-1], dt)
u = np.interp(t, t_raw, u_raw)
y = np.interp(t, t_raw, y_raw)
T_total = t[-1] - t[0]
print(f"Resampled to uniform dt={dt:.6f} s, total time {T_total:.2f}s, samples {len(t)}")

# Detrend around mean (working point)
u0 = np.mean(u)
y0 = np.mean(y)
u_dev = u - u0
y_dev = y - y0

# Function to compute complex component (demodulation) over chosen window
def complex_component(x, t, omega, window_length=None):
    """
    Compute component C = (2/Tw) * integral x(t) * exp(-j omega t) dt
    If window_length is None uses full record duration.
    """
    if window_length is None or window_length > (t[-1]-t[0]):
        t_use = t
        x_use = x
        Tw = t_use[-1] - t_use[0]
    else:
        Tw = window_length
        t0 = t[-1] - Tw
        idx = t >= t0
        t_use = t[idx]
        x_use = x[idx]
    expo = np.exp(-1j * omega * t_use)
    integral = np.sum(x_use * expo) * (t_use[1]-t_use[0])
    C = (2.0 / Tw) * integral
    return C, Tw

# Estimate H(jw) at the selected frequencies
H_meas = []
U_vals = []
Y_vals = []
for w in w_test:
    if USE_FULL_RECORD:
        Yc, Tw = complex_component(y_dev, t, w, window_length=None)
        Uc, _ = complex_component(u_dev, t, w, window_length=None)
    else:
        # example: use last 20 seconds (customize if you did special test)
        Yc, Tw = complex_component(y_dev, t, w, window_length=20.0)
        Uc, _ = complex_component(u_dev, t, w, window_length=20.0)
    H = Yc / (Uc + 1e-16)
    H_meas.append(H); U_vals.append(Uc); Y_vals.append(Yc)

H_meas = np.array(H_meas); U_vals = np.array(U_vals); Y_vals = np.array(Y_vals)

print("\nEstimated H(jw) points:")
print("omega (rad/s)    Re(H)           Im(H)         |U|       |Y|")
for i,w in enumerate(w_test):
    print(f"{w:7.3f}    {H_meas[i].real:12.6e}  {H_meas[i].imag:12.6e}  {np.abs(U_vals[i]):8.3e}  {np.abs(Y_vals[i]):8.3e}")

# Define model structure: G(s) = K * wn^2 / (s^2 + 2*zeta*wn*s + wn^2)
def H_model(w, params):
    K, wn, zeta = params
    s = 1j * w
    num = K * (wn**2)
    den = s**2 + 2.0*zeta*wn*s + wn**2
    return num / den

def freq_cost(params):
    pred = H_model(w_test, params)
    err = H_meas - pred
    return np.sum(np.abs(err)**2)

# initial guess: try values from time-domain identification if you have them
x0 = np.array([0.01, 3.0, 1.0])
bnds = [(1e-9, 10.0), (0.01, 50.0), (0.01, 10.0)]
res = minimize(freq_cost, x0, bounds=bnds, method='L-BFGS-B')
Kf, wnf, zetaf = res.x

print("\nFrequency-domain fitted parameters:")
print(f"K = {Kf:.8g}, wn = {wnf:.8g} rad/s, zeta = {zetaf:.8g}")
print("Optimization success:", res.success, res.message)

# Compute continuous model curve for Nyquist
w_cont = np.logspace(np.log10(0.2), np.log10(30), 800)
H_fit_cont = H_model(w_cont, (Kf, wnf, zetaf))

# Plot Nyquist (model curve) and measured points
plt.figure(figsize=(6,6))
plt.plot(H_fit_cont.real, H_fit_cont.imag, label='Model Nyquist (imag +)')
plt.plot(H_fit_cont.real, -H_fit_cont.imag, linestyle=':', label='Model Nyquist (imag -)')
plt.scatter(H_meas.real, H_meas.imag, marker='o', label='Measured H(jw) (+imag)')
plt.scatter(H_meas.real, -H_meas.imag, marker='x', label='Measured mirrored (-imag)')
plt.axhline(0, color='k', linewidth=0.6)
plt.axvline(0, color='k', linewidth=0.6)
plt.xlabel('Re(H)')
plt.ylabel('Im(H)')
plt.title('Nyquist: Measured points vs fitted model')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# Also plot Re and Im vs frequency
plt.figure(figsize=(10,4))
plt.subplot(1,2,1)
plt.semilogx(w_test, H_meas.real, 'o', label='Re measured')
plt.semilogx(w_cont, H_fit_cont.real, '--', label='Re model')
plt.xlabel('omega (rad/s)'); plt.ylabel('Re(H)'); plt.grid(True); plt.legend()
plt.subplot(1,2,2)
plt.semilogx(w_test, H_meas.imag, 'o', label='Im measured')
plt.semilogx(w_cont, H_fit_cont.imag, '--', label='Im model')
plt.xlabel('omega (rad/s)'); plt.ylabel('Im(H)'); plt.grid(True); plt.legend()
plt.tight_layout()
plt.show()

# Save results summary
out_file = "ff_identification_results.txt"
with open(out_file, "w") as f:
    f.write("Finite-frequency identification results\n")
    f.write(f"CSV: {CSV_FILENAME}\n")
    f.write(f"Resample dt: {dt:.6g} s, total time: {T_total:.3g} s\n")
    f.write("\nTest frequencies (rad/s), Re(H), Im(H), |U|, |Y|\n")
    for i,w in enumerate(w_test):
        f.write(f"{w:7.3f}, {H_meas[i].real:.6e}, {H_meas[i].imag:.6e}, {np.abs(U_vals[i]):.6e}, {np.abs(Y_vals[i]):.6e}\n")
    f.write("\nFitted continuous model (G(s) = K wn^2 / (s^2 + 2 zeta wn s + wn^2))\n")
    f.write(f"K = {Kf:.12g}\nwn = {wnf:.12g}\nzeta = {zetaf:.12g}\n")
print(f"Results written to {out_file}")

# Print final TF nicely
num = Kf * (wnf**2)
a1 = 2.0 * zetaf * wnf
a0 = wnf**2
print("\nIdentified transfer function (continuous):")
print(f"G(s) = {num:.6g} / (s^2 + {a1:.6g} s + {a0:.6g})")

# End
