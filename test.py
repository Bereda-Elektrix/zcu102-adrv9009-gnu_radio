import adi
import numpy as np

sdr = adi.adrv9009(uri="ip:169.254.59.68")

# Jeden kanał TX
sdr.tx_enabled_channels = [0]

# Przykładowe próbki I i Q
N = 1024

I = np.arange(N)
Q = np.zeros(N)

# Sygnał zespolony IQ
data = I + 1j * Q

# Wyślij próbki
sdr.tx(data)

# Odbierz próbki
data_rx = sdr.rx()

print(data_rx)