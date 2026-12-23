# methods/eq_bp.py
# DBP — Digital Back-Propagation: цифровой обратный SSFM,
# компенсирует и дисперсию (GVD), и нелинейность Керра.
import numpy as np
from config import *

def eq_bp(sig, fs, p_launch_w):
    """DBP: обратный SSFM (компенсация GVD + Керра)."""
    dt = 1.0 / fs
    n  = len(sig)
    w  = 2 * np.pi * np.fft.fftfreq(n, dt)
    beta2  = -D_PS * 1e-6 * (LAMBDA**2) / (2*np.pi*3e8) * 1e3   # с²/км
    alpha  = ALPHA_DB / 4.343                                    # 1/км
    alpha_a = alpha / 2.0

    # нормировка на среднюю мощность запуска
    u = sig / np.sqrt(np.mean(np.abs(sig)**2)) * np.sqrt(p_launch_w)
    p_peak = np.max(np.abs(u)**2)

    # шаг (тот же критерий, что в прямом SSFM)
    dz_lin = 0.1 / (abs(beta2) * w.max()**2 + 1e-30)
    dz_nl  = 0.2 / (GAMMA * p_peak + 1e-30)
    dz_max = min(dz_lin, dz_nl)
    L_span = L_SPAN_KM
    n_steps = min(200, max(1, int(np.ceil(L_span / dz_max))))
    dz = L_span / n_steps

    H_inv  = np.exp(1j * beta2 * w**2 * dz/2 + alpha_a * dz/2)
    nl_inv = -1j * GAMMA * dz      # -γ (обратная нелинейность)

    for span in range(N_SPANS):
        # обратный усилитель (undo amplifier на входе спана)
        u *= np.exp(-alpha_a * L_span)
        for _ in range(n_steps):
            u = np.fft.ifft(np.fft.fft(u) * H_inv)       # ½ лин. (инверсная)
            u *= np.exp(nl_inv * np.abs(u)**2)           # нелин. (инверсная)
            u = np.fft.ifft(np.fft.fft(u) * H_inv)       # ½ лин.

    # финальная нормировка к исходному масштабу
    return u * np.sqrt(np.mean(np.abs(sig)**2) / np.mean(np.abs(u)**2))
