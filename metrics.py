# metrics.py
# Метрики качества приёма: EVM и оценка BER.
import numpy as np
from config import *

# размер созвездия (число точек)
_M = {"QPSK": 4, "16QAM": 16}

def evm_db(y, ref):
    """EVM в дБ: sqrt(mean|y-ref|^2 / mean|ref|^2)."""
    err   = np.mean(np.abs(y - ref)**2)      # средняя мощность ошибки
    ref_p = np.mean(np.abs(ref)**2)          # средняя мощность опорного сигнала
    return 10 * np.log10(err / ref_p + 1e-30)  # +1e-30 — защита от log10(0)

def ber(y, ref):
    """Оценка BER: решение по ближайшему символу → SER → BER ≈ SER/log2(M)."""
    # --- таблица идеальных точек созвездия ---
    mod = MOD
    if mod == "QPSK":
        lv = np.array([-1, 1]) / np.sqrt(2)
        cand = (lv[:,None] + 1j*lv[None,:]).ravel()
    elif mod == "16QAM":
        lv = np.array([-3,-1,1,3]) / np.sqrt(10)
        cand = (lv[:,None] + 1j*lv[None,:]).ravel()
    else:
        raise ValueError(mod)

    # --- решение по минимуму евклидова расстояния до точки созвездия ---
    d   = np.abs(y[:,None] - cand[None,:])   # матрица расстояний (N x M)
    dec = cand[np.argmin(d, axis=1)]         # ближайший идеальный символ

    ser = np.mean(dec != ref)                # доля ошибочных символов
    return ser / np.log2(_M[mod])            # грубая оценка BER из SER
