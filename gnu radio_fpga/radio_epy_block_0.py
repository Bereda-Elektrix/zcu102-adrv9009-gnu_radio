"""
Embedded Python Blocks:

Each time this file is saved, GRC will instantiate the first class it finds
to get ports and parameters of your block. The arguments to __init__  will
be the parameters. All of them are required to have default values!
"""

import numpy as np
import adi
from gnuradio import gr


class blk(gr.sync_block):

    def __init__(
            self,
            fft_size=8192,
            samp_rate=245.76e6,
            lo_freq=113e6,
            snr_threshold=10):

        gr.sync_block.__init__(
            self,
            name="FM Scanner",
            in_sig=[(np.float32, fft_size)],
            out_sig=[np.float32]
        )

        self.fft_size = int(fft_size)
        self.samp_rate = float(samp_rate)
        self.lo_freq = float(lo_freq)
        self.snr_threshold = float(snr_threshold)

        self.sdr = None

        try:
            print("Laczenie z ADRV9009...")

            self.sdr = adi.adrv9009(
                uri="ip:169.254.59.68"
            )

            self.sdr.trx_lo = int(self.lo_freq)

            print(
                f"RX LO ustawione na {self.lo_freq/1e6:.3f} MHz"
            )

        except Exception as e:
            print("BLAD INICJALIZACJI SDR:")
            print(e)

    def set_lo_freq(self, lo_freq):

        self.lo_freq = float(lo_freq)

        if self.sdr is not None:
            try:
                self.sdr.trx_lo = int(self.lo_freq)

                print(
                    f"NOWE RX LO = {self.lo_freq/1e6:.3f} MHz"
                )

            except Exception as e:
                print("BLAD ZMIANY LO:")
                print(e)

    def work(self, input_items, output_items):

        psd = np.array(
            input_items[0][0],
            dtype=np.float64
        )

        bin_width = self.samp_rate / self.fft_size

        freq_axis = (
            self.lo_freq
            + (np.arange(self.fft_size)
               - self.fft_size / 2)
            * bin_width
        )

        fm_mask = np.logical_and(
            freq_axis >= 88e6,
            freq_axis <= 108e6
        )

        if not np.any(fm_mask):
            output_items[0][0] = 0
            return 1

        fm_psd = psd.copy()
        fm_psd[~fm_mask] = 0

        valid = fm_psd[fm_psd > 0]

        if len(valid) == 0:
            output_items[0][0] = 0
            return 1

        noise_power = np.median(valid)

        peak_bin = np.argmax(fm_psd)
        rf_freq = freq_axis[peak_bin]

        output_items[0][0] = rf_freq / 1e6

        return 1
