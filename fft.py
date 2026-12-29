import adi
import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# POŁĄCZENIE Z ADRV9009
# ==========================================

sdr = adi.adrv9009(uri="ip:169.254.59.68")

# Odbieramy próbki
data_rx = sdr.rx()

# Wybieramy RX0
rx0 = data_rx[0]

# Rozdzielenie I i Q
I = np.real(rx0)
Q = np.imag(rx0)

N = len(rx0)

print("Liczba próbek RX0:", N)


# ==========================================
# FFT
# ==========================================

X = np.fft.fft(rx0)

# Przesunięcie DC na środek
X = np.fft.fftshift(X)

# Oś częstotliwości znormalizowana
f = np.fft.fftshift(np.fft.fftfreq(N))

# Amplituda FFT w dB
X_dB = 20 * np.log10(np.abs(X) + 1e-12)


# ==========================================
# WYKRESY
# ==========================================

plt.figure(figsize=(12, 8))


# I
plt.subplot(2, 2, 1)
plt.plot(I)
plt.title("RX0 - I")
plt.xlabel("Numer próbki")
plt.ylabel("Amplituda")
plt.grid()


# Q
plt.subplot(2, 2, 2)
plt.plot(Q)
plt.title("RX0 - Q")
plt.xlabel("Numer próbki")
plt.ylabel("Amplituda")
plt.grid()


# IQ
plt.subplot(2, 2, 3)
plt.scatter(I, Q, s=10)
plt.title("RX0 - IQ")
plt.xlabel("I")
plt.ylabel("Q")
plt.grid()
plt.axis("equal")


# FFT
plt.subplot(2, 2, 4)
plt.plot(f, X_dB)
plt.title("RX0 - FFT")
plt.xlabel("Częstotliwość znormalizowana")
plt.ylabel("Amplituda [dB]")
plt.grid()


plt.tight_layout()
plt.show()
