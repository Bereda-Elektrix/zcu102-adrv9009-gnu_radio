"""
Embedded Python Blocks:

Each time this file is saved, GRC will instantiate the first class it finds
to get ports and parameters of your block. The arguments to __init__  will
be the parameters. All of them are required to have default values!
"""

import numpy as np
from gnuradio import gr


class blk(gr.sync_block):

    def __init__(self, fft_size=1024, samp_rate=245.76e6):

        gr.sync_block.__init__(
            self,
            name='OBW 99%',
            in_sig=[(np.float32, fft_size)],
            out_sig=[np.float32]
        )

        self.fft_size = int(fft_size)
        self.samp_rate = float(samp_rate)

    def work(self, input_items, output_items):

        # PSD z FFT
        psd = np.array(input_items[0][0], dtype=np.float64)

        # Estymacja noise floor
        noise_floor = np.median(psd)

        # Odejmowanie szumu
        psd = psd - noise_floor

        # Wycięcie wartości ujemnych
        psd[psd < 0] = 0

        # Usunięcie bardzo słabych składowych
        peak_power = np.max(psd)

        if peak_power <= 0:
            output_items[0][0] = 0.0
            return 1

        threshold = peak_power * 0.01
        psd[psd < threshold] = 0

        total_power = np.sum(psd)

        if total_power <= 0:
            output_items[0][0] = 0.0
            return 1

        # 99% energii
        target_power = total_power * 0.99

        peak_bin = np.argmax(psd)

        left = peak_bin
        right = peak_bin

        current_power = psd[peak_bin]

        while current_power < target_power:

            left_power = psd[left - 1] if left > 0 else 0
            right_power = psd[right + 1] if right < self.fft_size - 1 else 0

            if left_power >= right_power and left > 0:
                left -= 1
                current_power += left_power

            elif right < self.fft_size - 1:
                right += 1
                current_power += right_power

            else:
                break

        bin_width = self.samp_rate / self.fft_size

        obw_hz = (right - left) * bin_width

        output_items[0][0] = obw_hz / 1e6

        return 1