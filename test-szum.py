import adi
import numpy as np
import time


URI='ip:192.168.1.10'
sdr = adi.adrv9009(uri=URI)
sdr.tx_lo = int(2.437e9)
sdr.tx_rf_bandwidth = int(20e6)
sdr.tx-sample_rate = int(30.72e6)

num_samps = 2**14
noise_i = np.random.randn(num_samps).astype(np.complex64)
noise_q = 1j * np.random.randn(num_samps).astype(np.complex64)

tx_buffer = (noise_i + noise_q)*0.5
tx_buffer.astype(np.complex64)*(2**14)
sdr_tx_cyclic_buffer = True
sdr.tx(tx_buffer)
print("Nadawanie szumu... Naciśnij ctrl+c aby zatrzymać")
try:
    while True:
        time.sleep(1)
except keyboardInterrupt:
    sdr.tx_destroy_buffer()
    print("\ntransmisja zatrzymana.")