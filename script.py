import adi
import numpy as np

sdr = adi.adrv9009(uri="ip:169.254.59.68")

data = sdr.rx()

rx0 = data[0]
rx1 = data[1]

print("=== ADRV9009 ===")
print("Liczba kanałów:", len(data))

print("\nRX0")
print("Liczba próbek:", len(rx0))
print("Pierwsze 10 próbek:")
print(rx0[:10])

print("\nRX1")
print("Liczba próbek:", len(rx1))
print("Pierwsze 10 próbek:")
print(rx1[:10])

print("\nPierwsza próbka RX0:")
print("I =", rx0[0].real)
print("Q =", rx0[0].imag)

print("\nPierwsza próbka RX1:")
print("I =", rx1[0].real)
print("Q =", rx1[0].imag)