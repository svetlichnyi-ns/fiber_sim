# main.py
# Точка входа: свип мощности, прогон всех методов, таблица + графики.
import numpy as np
import matplotlib.pyplot as plt
from config import *
from signal_gen import generate
from channel_ssfm import ssfm
from impairments import add_ase, rx_filter, downsample
from metrics import evm_db, ber
from plots import plot_constellation, plot_ber_vs_power, plot_evm_vs_power, table

from methods.eq_linear import eq_linear
from methods.eq_volterra import eq_volterra
from methods.eq_bp import eq_bp

METHODS = {
    "baseline":  lambda x, fs, p: x,
    "CDC":       eq_linear,
    "CDC+Volt":  eq_volterra,
    "DBP":       eq_bp,
}
SYMBOL_RATE_FUNCS = {eq_volterra}

EDGE     = 6      # края для SPS-методов (span RRC)
EDGE_SYM = 20     # прогрев LMS для symbol-rate методов
OSNR_DB  = 25     # OSNR ASE-шума, дБ

def run_one(method_fn, sym, tx, fs, p_dbm):
    """Прогон одного метода при заданной мощности (dBm)."""
    p_w = 10**((p_dbm - 30) / 10)          # dBm -> Вт
    y = ssfm(tx, fs, p_w)                  # канал (SSFM)
    y = add_ase(y, OSNR_DB)                # ASE-шум
    if method_fn in SYMBOL_RATE_FUNCS:     # symbol-rate методы
        y = eq_linear(y, fs, p_w)          # CDC перед Volterra
        y = rx_filter(y); y = downsample(y)
        y = method_fn(y, fs, p_w)
        e = EDGE_SYM
    else:                                  # методы на SPS-сетке
        y = method_fn(y, fs, p_w)
        y = rx_filter(y); y = downsample(y)
        e = EDGE
    y, ref = y[e:-e], sym[e:-e]
    y = y / np.sqrt(np.mean(np.abs(y)**2))   # AGC
    return y, ref, evm_db(y, ref), ber(y, ref)

def main():
    np.random.seed(SEED)                   # воспроизводимость ASE
    sym, tx = generate()
    fs = BAUD * SPS

    # --- свип мощности ---
    results = {m: [] for m in METHODS}
    snap = {}
    for p in P_DBM_LIST:
        for name, fn in METHODS.items():
            y, ref, e, b = run_one(fn, sym, tx, fs, p)
            results[name].append((p, b, e))
            snap[(name, p)] = (y, ref)

    # --- таблица ---
    table({n: v for n, v in results.items()})

    # --- BER и EVM vs мощность ---
    fig, axs = plt.subplots(1, 2, figsize=(12, 4))
    plot_ber_vs_power({n: ([r[0] for r in v], [r[1] for r in v]) for n, v in results.items()}, axs[0])
    plot_evm_vs_power({n: ([r[0] for r in v], [r[2] for r in v]) for n, v in results.items()}, axs[1])
    plt.tight_layout(); plt.savefig("ber_evm_vs_power.png", dpi=120)

    # --- созвездия в средней точке свипа ---
    p_mid = P_DBM_LIST[len(P_DBM_LIST)//2]
    fig2, axs2 = plt.subplots(1, len(METHODS), figsize=(5*len(METHODS), 5))
    for i, name in enumerate(METHODS):
        y, ref = snap[(name, p_mid)]
        plot_constellation(y, ref, f"{name} @ {p_mid} dBm", axs2[i])
    plt.tight_layout(); plt.savefig("constellations.png", dpi=120)

if __name__ == "__main__":
    main()
