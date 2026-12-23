# methods/eq_volterra.py
# Volterra-3 (линейные + кубические члены) symbol-rate эквалайзер
# с decision-directed LMS. Компенсирует остаточную нелинейность Керра.
import numpy as np
from config import *

def _cand():
    """Таблица идеальных точек созвездия."""
    if MOD == "QPSK":
        lv = np.array([-1, 1]) / np.sqrt(2)
    else:
        lv = np.array([-3,-1,1,3]) / np.sqrt(10)
    return (lv[:,None] + 1j*lv[None,:]).ravel()

def _decide(z):
    """Решение по ближайшему символу."""
    c = _cand()
    return c[np.argmin(np.abs(z - c))]

def _feat(buf):
    """Признаки Вольтерра: линейные + кубические (self-phase) по буферу."""
    lin = buf                           # M линейных признаков
    cub = buf * np.abs(buf)**2          # M кубических (x·|x|²)
    return np.concatenate([lin, cub])   # всего 2M признаков

def eq_volterra(sym_rx, fs=None, p_launch_w=None, M=5, mu=0.0003):
    """Volterra-3 по символам, decision-directed LMS."""
    N = len(sym_rx)
    w = np.zeros(2*M, dtype=complex)
    w[0] = 1.0
    out = np.zeros(N, dtype=complex)
    for k in range(M, N):
        buf = sym_rx[k-M+1:k+1][::-1]    # [x[k], x[k-1], ..., x[k-M+1]]
        f = _feat(buf)                   # вектор признаков (2M)
        z = np.dot(w, f)                 # выход эквалайзера
        out[k] = z
        d = _decide(z)                   # решение
        e = d - z                        # ошибка
        w += mu * e * np.conj(f)         # LMS
    return out
