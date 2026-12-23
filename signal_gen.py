# signal_gen.py
# генерация сигнала: RRC-фильтр, выбор случайных QAM-символов, формирование сигнала
import numpy as np
from config import *

def rrc(beta, sps, span=6):
    """Импульс root-raised-cosine (RRC).
    beta — roll-off (0..1), sps — отсчётов на символ, span — полудлина в символах.
    Возвращает нормированный на единичную энергию импульс (нечётной длины).
    """
    t = np.arange(-span*sps, span*sps+1) / sps        # время в символьных периодах
    h = np.empty_like(t, dtype=float)
    for i, ti in enumerate(t):
        if abs(ti) < 1e-12:                           # особая точка t=0
            h[i] = 1.0 - beta + 4*beta/np.pi
        elif abs(abs(ti) - 1/(4*beta)) < 1e-9:        # особая точка t=±1/(4β)
            h[i] = (beta/np.sqrt(2)) * (
                (1 + 2/np.pi)*np.sin(np.pi/(4*beta))
                - (1 - 2/np.pi)*np.cos(np.pi/(4*beta)))
        else:                                          # общая формула RRC
            h[i] = ((np.sin(np.pi*(1-beta)*ti) + 4*beta*ti*np.cos(np.pi*(1+beta)*ti))
                    / (np.pi*ti*(1 - (4*beta*ti)**2)))
    return h / np.sqrt(np.sum(h**2))                  # нормировка на единичную энергию

def qam_symbols(mod, n, rng):
    """Случайные QAM-символы, нормированные к единичной средней мощности."""
    if mod == "QPSK":
        s = (rng.integers(0,2,n)*2-1) + 1j*(rng.integers(0,2,n)*2-1)
        return s / np.sqrt(2)                         # |s|^2 = 1
    if mod == "16QAM":
        lv = np.array([-3,-1,1,3])
        s = rng.choice(lv,n) + 1j*rng.choice(lv,n)
        return s / np.sqrt(10)                        # |s|^2 = 1
    raise ValueError(mod)

def generate():
    """Формируем символы и TX-сигнал на сетке SPS отсчётов/символ."""
    rng = np.random.default_rng(SEED)                 # воспроизводимый генератор случайных чисел
    sym = qam_symbols(MOD, N_SYM, rng)                # информационные символы
    p   = rrc(ROLLOFF, SPS)                           # RRC-импульс TX
    up  = np.zeros(N_SYM * SPS, dtype=complex)
    up[::SPS] = sym                                   # zero-insertion (вставка нулей)
    tx  = np.convolve(up, p, mode="same")             # формирование, центрировано
    return sym, tx                                    # sym нужен для метрик (EVM/BER)
