# methods/eq_linear.py
# CDC — Chromatic Dispersion Compensation: линейная компенсация
# хроматической дисперсии (обратный GVD). Не компенсирует нелинейность.
import numpy as np
from config import *

def eq_linear(sig, fs, p_launch_w=None):
    """CDC: умножение в частотной области на обратную фазу дисперсии.
    sig — сигнал на сетке SPS отсч./символ (до rx_filter).
    p_launch_w не используется (метод линейный) — в сигнатуре для единого интерфейса.
    """
    dt = 1.0 / fs
    n  = len(sig)
    w  = 2 * np.pi * np.fft.fftfreq(n, dt)                # угловая частота, рад/с
    beta2 = -D_PS * 1e-6 * (LAMBDA**2) / (2*np.pi*3e8) * 1e3  # β2, с²/км
    L_total = N_SPANS * L_SPAN_KM                          # полная длина линии, км
    H = np.exp(1j * beta2 * w**2 * L_total)                # инверсия лин. фазы канала
    return np.fft.ifft(np.fft.fft(sig) * H)
