import adi
import numpy as np
import matplotlib.pyplot as plt
from dodaj_kursor import dodaj_kursor
from histogram import histogram_gauss
sdr = adi.adrv9009(uri="ip:169.254.59.68")
#Liczba pobieranych próbek
sdr.rx_buffer_size = 2048
#Odbiór danych
data = sdr.rx()

rx0 = data[0]
rx1 = data[1]

print("odebrano dane")
print("Rx0:", len(rx0), "probek")
print("Rx1:", len(rx1), "probek")

#rozdzielenie i i q

I0 = np.real(rx0)
Q0 = np.imag(rx0)

I1 = np.real(rx1)
Q1 = np.imag(rx1)

#Numer próbki
n = np.arange(len(rx0))
#Wykresy

fig, ax = plt.subplots(2, 2, figsize=(12, 7))

# RX0 - I
ax[0, 0].plot(n,I0)
ax[0, 0].set_title("RX0 - I")
ax[0, 0].set_xlabel("Numer probki")
ax[0, 0].set_ylabel("Amplituda")
ax[0, 0].grid(True)

# RX0 - Q
ax[0, 1].plot(n,Q0)
ax[0, 1].set_title("RX0 - Q")
ax[0, 1].set_xlabel("Numer probki")
ax[0, 0].set_ylabel("Amplituda")
ax[0, 0].grid(True)

# RX1 - I

ax[1, 0].plot(n,I1)
ax[1, 0].set_title("RX1 - I")
ax[1, 0].set_xlabel("Numer probki")
ax[1, 0].set_ylabel("Amplituda")
ax[1, 0].grid(True)

# RX1 - Q

ax[1, 1].plot(n,Q0)
ax[1, 1].set_title("RX1 - Q")
ax[1, 1].set_xlabel("Numer probki")
ax[1, 0].set_ylabel("Amplituda")
ax[1, 0].grid(True)

plt.tight_layout()
dodaj_kursor(fig, list(ax.flat))
plt.show()

print("\nRX0 I")
print("Srednia:", np.mean(I0))
print("STD:", np.std(I0))
print("MIN:", np.min(I0))
print("MAX:", np.max(I0))

print("\nRX0 Q")
print("Srednia:", np.mean(Q0))
print("STD:", np.std(Q0))
print("MIN:", np.min(Q0))
print("MAX:", np.max(Q0))

print("\nRX1 I")
print("Srednia:", np.mean(I1))
print("STD:", np.std(I1))
print("MIN:", np.min(I1))
print("MAX:", np.max(I1))

print("\nRX1 Q")
print("Srednia:", np.mean(Q1))
print("STD:", np.std(Q1))
print("MIN:", np.min(Q1))
print("MAX:", np.max(Q1))

fig, ax = plt.subplots(2, 4, figsize =(16, 7))
