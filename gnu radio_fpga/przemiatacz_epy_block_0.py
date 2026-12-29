"""
Embedded Python Blocks:

Each time this file is saved, GRC will instantiate the first class it finds
to get ports and parameters of your block. The arguments to __init__  will
be the parameters. All of them are required to have default values!
"""

import threading

import pmt
from gnuradio import gr


class blk(gr.basic_block):
    """
    Automatyczne przestrajanie TRX_LO w ADRV9009.

    Wejście wiadomościowe:
        tick

    Wyjście wiadomościowe:
        freq

    Gdy enable=False:
        tick jest ignorowany i LO pozostaje bez zmian.
    """

    def __init__(
        self,
        start_freq=1020000000,
        stop_freq=5980000000,
        step_freq=40000000,
        enable=True
    ):
        gr.basic_block.__init__(
            self,
            name="ADRV9009 LO Sweep",
            in_sig=None,
            out_sig=None
        )

        self.start_freq = int(start_freq)
        self.stop_freq = int(stop_freq)
        self.step_freq = int(step_freq)
        self.enable = bool(enable)

        if self.step_freq <= 0:
            raise ValueError(
                "step_freq musi byc wieksze od zera"
            )

        if self.start_freq > self.stop_freq:
            raise ValueError(
                "start_freq nie moze byc wieksze od stop_freq"
            )

        self.freq = self.start_freq

        # Chroni zmienne przed jednoczesnym dostępem
        # z przycisku GUI i obsługi wiadomości tick.
        self.lock = threading.Lock()

        # Port wejściowy wiadomości
        self.message_port_register_in(
            pmt.intern("tick")
        )

        self.set_msg_handler(
            pmt.intern("tick"),
            self.handle_tick
        )

        # Port wyjściowy wiadomości
        self.message_port_register_out(
            pmt.intern("freq")
        )

        print(
            "ADRV9009 LO Sweep uruchomiony: "
            "{:.3f} GHz -> {:.3f} GHz, krok {:.1f} MHz".format(
                self.start_freq / 1e9,
                self.stop_freq / 1e9,
                self.step_freq / 1e6
            ),
            flush=True
        )

    def set_enable(self, enable):
        """
        Setter wywoływany automatycznie po zmianie
        wartości QT GUI Toggle Button.
        """

        with self.lock:
            self.enable = bool(enable)

        print(
            "ADRV9009 LO Sweep: {}".format(
                "WLACZONY" if self.enable else "ZATRZYMANY"
            ),
            flush=True
        )

    def get_enable(self):
        return self.enable

    def set_start_freq(self, start_freq):
        """
        Opcjonalny setter umożliwiający zmianę początku
        sweepu podczas działania flowgraphu.
        """

        with self.lock:
            self.start_freq = int(start_freq)
            self.freq = self.start_freq

    def set_stop_freq(self, stop_freq):
        self.stop_freq = int(stop_freq)

    def set_step_freq(self, step_freq):
        step_freq = int(step_freq)

        if step_freq <= 0:
            raise ValueError(
                "step_freq musi byc wieksze od zera"
            )

        self.step_freq = step_freq

    def handle_tick(self, msg):
        """
        Wywoływane po każdym komunikacie Message Strobe.
        """

        with self.lock:
            # Jeśli przycisk Enable jest wyłączony,
            # nie wysyłamy częstotliwości i nie zwiększamy licznika.
            if not self.enable:
                return

            current_freq = self.freq

            # Następna częstotliwość.
            self.freq += self.step_freq

            # Po osiągnięciu końca wracamy na początek.
            if self.freq > self.stop_freq:
                self.freq = self.start_freq

        # Słownik wymagany przez IIO Attribute Sink:
        # frequency -> "1020000000"
        command = pmt.make_dict()

        command = pmt.dict_add(
            command,
            pmt.intern("frequency"),
            pmt.intern(str(current_freq))
        )

        # Jedna wiadomość trafia jednocześnie do:
        # 1. IIO Attribute Sink
        # 2. Swept Spectrum Stitcher
        # 3. opcjonalnie Message Debug
        self.message_port_pub(
            pmt.intern("freq"),
            command
        )

        print(
            "Ustawiam TRX_LO: {} Hz ({:.3f} GHz)".format(
                current_freq,
                current_freq / 1e9
            ),
            flush=True
        )