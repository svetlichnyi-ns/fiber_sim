# impairments.py
# Демодуляция, действия на приёмнике: добавление ASE-шума,
# согласованный RRC-фильтр, взятие отсчётов.
import numpy as np
from signal_gen import rrc
from config import *

def add_ase(sig, osnr_db):
    """Добавляем комплексный гауссов шум (ASE).
    OSNR = P_sig / P_noise в полосе дискретизации.
    """
    p_sig = np.mean(np.abs(sig)**2)
    p_noise = p_sig / (10**(osnr_db/10))
    sigma = np.sqrt(p_noise / 2)
    n = len(sig)
    return sig + sigma * (np.random.randn(n) + 1j*np.random.randn(n))

def rx_filter(sig):
    """Согласованный RRC-фильтр приёмника."""
    p = rrc(ROLLOFF, SPS)                      # тот же RRC, что на передаче
    return np.convolve(sig, p, mode="same")    # TX*RX = RC → нулевой ISI

def downsample(sig):
    """Взятие отсчётов в центрах символов (каждый SPS-й отсчёт)."""
    return sig[:N_SYM*SPS:SPS]                 # ровно N_SYM символов
