import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import decimate, firwin, lfilter

# =====================================================
# Parametry
# =====================================================

Fs = 2_000_000        # 2 MHz
N = 65536

f1 = 100_000          # 100 kHz
f2 = 700_000          # 700 kHz

decim = 4

# =====================================================
# Generacja sygnału
# =====================================================

t = np.arange(N) / Fs

x = (
    np.cos(2*np.pi*f1*t)
    + np.cos(2*np.pi*f2*t)
)

# =====================================================
# FFT pomocnicza
# =====================================================

def spectrum(sig, fs):
    X = np.fft.fftshift(np.fft.fft(sig))
    freq = np.fft.fftshift(np.fft.fftfreq(len(sig), 1/fs))
    mag = 20*np.log10(np.abs(X) + 1e-12)
    return freq, mag

# =====================================================
# Widmo przed decymacją
# =====================================================

f_before, s_before = spectrum(x, Fs)

# =====================================================
# Decymacja BEZ filtra
# =====================================================

x_no_filter = x[::decim]

Fs_dec = Fs / decim

f_no, s_no = spectrum(x_no_filter, Fs_dec)

# =====================================================
# Filtr antyaliasingowy
# =====================================================

cutoff = 200_000

taps = firwin(
    numtaps=257,
    cutoff=cutoff,
    fs=Fs
)

x_filtered = lfilter(taps, 1.0, x)

# =====================================================
# Decymacja Z filtrem
# =====================================================

x_with_filter = x_filtered[::decim]

f_yes, s_yes = spectrum(x_with_filter, Fs_dec)

# =====================================================
# Wykresy
# =====================================================

plt.figure(figsize=(14,10))

plt.subplot(3,1,1)
plt.plot(f_before/1e3, s_before)
plt.title("Before Decimation")
plt.xlabel("Frequency [kHz]")
plt.ylabel("Magnitude [dB]")
plt.grid(True)

plt.subplot(3,1,2)
plt.plot(f_no/1e3, s_no)
plt.title("After Decimation WITHOUT Anti-Alias Filter")
plt.xlabel("Frequency [kHz]")
plt.ylabel("Magnitude [dB]")
plt.grid(True)

plt.subplot(3,1,3)
plt.plot(f_yes/1e3, s_yes)
plt.title("After Decimation WITH Anti-Alias Filter")
plt.xlabel("Frequency [kHz]")
plt.ylabel("Magnitude [dB]")
plt.grid(True)

plt.tight_layout()
plt.show()