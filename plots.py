# plots.py
# Построение графиков и печать таблиц результатов.
import numpy as np
import matplotlib.pyplot as plt
from config import *

def plot_constellation(y, ref, title, ax=None):
    """Диаграмма созвездия: принятые (синие точки) vs опорные (красные +)."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(5,5))
    ax.plot(y.real, y.imag, '.', ms=1, alpha=0.3, label="rx")
    ax.plot(ref.real, ref.imag, 'r+', ms=4, label="ref")
    ax.set_aspect('equal'); ax.set_title(title); ax.legend()
    return ax

def plot_evm_vs_power(res, ax=None):
    """EVM (дБ) от мощности запуска для всех методов."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6,4))
    for name, (p, e) in res.items():
        ax.plot(p, e, '-o', label=name)
    ax.set_xlabel("P launch, dBm"); ax.set_ylabel("EVM, dB")
    ax.grid(True, alpha=0.3); ax.legend()
    return ax

def plot_ber_vs_power(res, ax=None):
    """BER от мощности запуска для всех методов (лог. шкала по Y)."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6,4))
    for name, (p, b) in res.items():
        ax.semilogy(p, np.maximum(b, 1e-6), '-o', label=name)
    ax.set_xlabel("P launch, dBm"); ax.set_ylabel("BER")
    ax.grid(True, which='both', alpha=0.3); ax.legend()
    return ax

def table(res):
    """Печать таблицы: method | P_dBm | BER | EVM_dB."""
    print(f"{'method':<14}{'P_dBm':>8}{'BER':>12}{'EVM_dB':>10}")
    for name, rows in res.items():
        for p, b, e in rows:
            print(f"{name:<14}{p:>8.1f}{b:>12.2e}{e:>10.2f}")
