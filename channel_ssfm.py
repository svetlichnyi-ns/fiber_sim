# channel_ssfm.py
# моделирование распространения сигнала по оптоволокну (метод: SSFM)
import numpy as np
from config import *

def ssfm(sig, fs, p_launch_w):
    """Распространение сигнала по N_SPANS волокна.
    sig — комплексный массив (сетка SPS отсч./символ),
    fs  — частота дискретизации, Гц,
    p_launch_w — средняя мощность на запуск, Вт.
    Возвращает сигнал после N_SPANS пролётов с усилением на выходе каждого.
    """
    # --- сетка частот ---
    dt   = 1.0 / fs
    n    = len(sig)
    w    = 2*np.pi*np.fft.fftfreq(n, dt)          # угловая частота, рад/с

    # --- параметры волокна в согласованных единицах ---
    beta2 = -D_PS * 1e-6 * (LAMBDA**2) / (2*np.pi*3e8) * 1e3  # β2, с^2/км
    alpha = ALPHA_DB / 4.343                       # затухание по мощности, 1/км
    alpha_a = alpha / 2.0                          # по амплитуде

    # --- нормировка на среднюю мощность ---
    u = sig / np.sqrt(np.mean(np.abs(sig)**2)) * np.sqrt(p_launch_w)
    p_peak = np.max(np.abs(u)**2)                  # пиковая мощность (для критерия)

    # --- выбор шага SSFM по двум критериям ---
    dz_lin = 0.1 / (abs(beta2) * w.max()**2 + 1e-30)
    dz_nl  = 0.2 / (GAMMA * p_peak + 1e-30)
    dz_max = min(dz_lin, dz_nl)
    L_span = L_SPAN_KM
    n_steps = min(200, max(1, int(np.ceil(L_span / dz_max))))     # шагов на пролёт
    dz = L_span / n_steps                               # фактический шаг

    # --- операторы (симметричная схема 2-го порядка) ---
    H  = np.exp(-1j * beta2 * w**2 * dz/2 - alpha_a * dz/2)  # полушаг лин. части
    nl = 1j * GAMMA * dz                                     # коэфф. нелин. оператора

    for span in range(N_SPANS):
        for _ in range(n_steps):
            # ½ линейного шага (дисперсия + затухание) в частотной области
            u = np.fft.ifft(np.fft.fft(u) * H)
            # полный нелинейный шаг (самофазовая модуляция) во временной области
            u *= np.exp(nl * np.abs(u)**2)
            # ½ линейного шага
            u = np.fft.ifft(np.fft.fft(u) * H)
        # усилитель на выходе пролёта (компенсация потерь)
        u *= np.exp(alpha_a * L_span)

    return u
