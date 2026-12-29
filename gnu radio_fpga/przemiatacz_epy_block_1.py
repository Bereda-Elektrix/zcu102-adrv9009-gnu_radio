import threading

import numpy as np
import pmt

from gnuradio import gr


class blk(gr.sync_block):
    """
    Realtime Spectrum Stitcher dla ADRV9009.

    Wejscie strumieniowe:
        float[fft_size]
        Jeden fragment FFT po przeliczeniu na dB.

    Wejscie wiadomosciowe:
        lo
        Slownik PMT:
        {"frequency": "1020000000"}

    Wyjscie 0:
        Sklejone widmo calego zakresu.

    Wyjscie 1:
        Znacznik aktualnej pozycji przestrajania.

    Stany:
        IDLE
            Oczekiwanie na pierwsza czestotliwosc LO.

        SETTLING
            LO zostalo zmienione.
            Ramki FFT sa odrzucane.

        COLLECTING
            LO jest stabilne.
            Ramki FFT sa zbierane i usredniane.

        HOLD
            Fragment zostal zapisany.
            Blok czeka na nastepne LO.
    """

    def __init__(
        self,
        fft_size=1024,
        start_lo=1020000000,
        stop_lo=5980000000,
        lo_step=40000000,
        discard_frames=10,
        average_frames=20,
        enable=True,
        initial_level=-140.0,
        cursor_level=10.0,
        cursor_width=8
    ):
        # =====================================================
        # PARAMETRY
        # =====================================================

        self.fft_size = int(fft_size)

        self.start_lo = int(start_lo)
        self.stop_lo = int(stop_lo)
        self.lo_step = int(lo_step)

        self.discard_frames = int(discard_frames)
        self.average_frames = int(average_frames)

        self.enable = bool(enable)

        self.initial_level = float(initial_level)
        self.cursor_level = float(cursor_level)
        self.cursor_width = int(cursor_width)

        # =====================================================
        # KONTROLA PARAMETROW
        # =====================================================

        if self.fft_size <= 0:
            raise ValueError(
                "fft_size musi byc wieksze od zera"
            )

        if self.lo_step <= 0:
            raise ValueError(
                "lo_step musi byc wieksze od zera"
            )

        if self.stop_lo < self.start_lo:
            raise ValueError(
                "stop_lo musi byc wieksze lub rowne start_lo"
            )

        if self.discard_frames < 0:
            raise ValueError(
                "discard_frames nie moze byc ujemne"
            )

        if self.average_frames <= 0:
            raise ValueError(
                "average_frames musi byc wieksze od zera"
            )

        if self.cursor_width < 1:
            self.cursor_width = 1

        # =====================================================
        # ROZMIAR PELNEGO WIDMA
        # =====================================================

        self.num_segments = (
            (self.stop_lo - self.start_lo)
            // self.lo_step
        ) + 1

        self.total_bins = (
            self.num_segments
            * self.fft_size
        )

        # =====================================================
        # INICJALIZACJA BLOKU GNU RADIO
        # =====================================================

        gr.sync_block.__init__(
            self,
            name="Realtime Spectrum Stitcher",
            in_sig=[
                (np.float32, self.fft_size)
            ],
            out_sig=[
                (np.float32, self.total_bins),
                (np.float32, self.total_bins)
            ]
        )

        # =====================================================
        # BUFORY WYJSCIOWE
        # =====================================================

        # Pelny wykres od 1 do 6 GHz.
        self.spectrum = np.full(
            self.total_bins,
            self.initial_level,
            dtype=np.float32
        )

        # Znacznik aktualnego przestrajania.
        self.cursor = np.full(
            self.total_bins,
            self.initial_level,
            dtype=np.float32
        )

        # Akumulator ramek FFT.
        self.accumulator = np.zeros(
            self.fft_size,
            dtype=np.float64
        )

        # Informacja, ktore segmenty zostaly juz zmierzone.
        self.segment_ready = np.zeros(
            self.num_segments,
            dtype=np.bool_
        )

        # =====================================================
        # STAN POMIARU
        # =====================================================

        self.current_lo = self.start_lo
        self.current_segment = 0
        self.previous_segment = -1

        self.state = "IDLE"

        self.settle_counter = 0
        self.collect_counter = 0

        self.completed_sweeps = 0

        # Blokada dostepu z work() i handle_lo().
        self.lock = threading.RLock()

        # =====================================================
        # PORT WIADOMOSCIOWY LO
        # =====================================================

        self.message_port_register_in(
            pmt.intern("lo")
        )

        self.set_msg_handler(
            pmt.intern("lo"),
            self.handle_lo
        )

        print(
            "Realtime Spectrum Stitcher uruchomiony",
            flush=True
        )

        print(
            "Segmenty: {}, FFT: {}, wyjscie: {} punktow".format(
                self.num_segments,
                self.fft_size,
                self.total_bins
            ),
            flush=True
        )

        print(
            "Zakres: {:.3f} GHz -> {:.3f} GHz, krok {:.1f} MHz".format(
                self.start_lo / 1e9,
                self.stop_lo / 1e9,
                self.lo_step / 1e6
            ),
            flush=True
        )

    # =========================================================
    # STEROWANIE ENABLE
    # =========================================================

    def set_enable(self, enable):
        """
        Sterowanie z QT GUI Toggle Button.
        """

        with self.lock:
            self.enable = bool(enable)

            if not self.enable:
                # Zatrzymanie zbierania bez kasowania wykresu.
                self.state = "IDLE"

                self.settle_counter = 0
                self.collect_counter = 0

                self.accumulator.fill(0.0)
                self.hide_cursor()

        print(
            "Realtime Spectrum Stitcher: {}".format(
                "WLACZONY"
                if self.enable
                else "ZATRZYMANY"
            ),
            flush=True
        )

    def get_enable(self):
        return self.enable

    # =========================================================
    # SETTERY OPCJONALNE
    # =========================================================

    def set_discard_frames(self, discard_frames):
        value = int(discard_frames)

        if value < 0:
            raise ValueError(
                "discard_frames nie moze byc ujemne"
            )

        with self.lock:
            self.discard_frames = value

    def set_average_frames(self, average_frames):
        value = int(average_frames)

        if value <= 0:
            raise ValueError(
                "average_frames musi byc wieksze od zera"
            )

        with self.lock:
            self.average_frames = value

    def set_cursor_level(self, cursor_level):
        with self.lock:
            self.cursor_level = float(cursor_level)

    def set_cursor_width(self, cursor_width):
        value = int(cursor_width)

        if value < 1:
            value = 1

        with self.lock:
            self.cursor_width = value

    # =========================================================
    # CZYSZCZENIE WIDMA
    # =========================================================

    def clear_spectrum(self):
        """
        Czysci pelny wykres i zatrzymuje biezacy pomiar.
        """

        with self.lock:
            self.spectrum.fill(self.initial_level)
            self.cursor.fill(self.initial_level)
            self.segment_ready.fill(False)

            self.accumulator.fill(0.0)

            self.current_segment = 0
            self.previous_segment = -1

            self.settle_counter = 0
            self.collect_counter = 0

            self.state = "IDLE"

        print(
            "Stitcher: wyczyszczono pelne widmo",
            flush=True
        )

    # =========================================================
    # ODCZYT CZESTOTLIWOSCI Z PMT
    # =========================================================

    def read_frequency(self, msg):
        """
        Odczytuje wartosc 'frequency' ze slownika PMT.
        """

        if not pmt.is_dict(msg):
            print(
                "Stitcher: wiadomosc LO nie jest slownikiem",
                flush=True
            )
            return None

        value = pmt.dict_ref(
            msg,
            pmt.intern("frequency"),
            pmt.PMT_NIL
        )

        if pmt.eq(value, pmt.PMT_NIL):
            print(
                "Stitcher: brak klucza frequency",
                flush=True
            )
            return None

        try:
            if pmt.is_symbol(value):
                return int(
                    pmt.symbol_to_string(value)
                )

            if pmt.is_integer(value):
                return int(
                    pmt.to_long(value)
                )

            if pmt.is_real(value):
                return int(
                    pmt.to_double(value)
                )

        except Exception as error:
            print(
                "Stitcher: blad frequency: {}".format(
                    error
                ),
                flush=True
            )

            return None

        print(
            "Stitcher: nieobslugiwany typ frequency",
            flush=True
        )

        return None

    # =========================================================
    # ZAMIANA CZESTOTLIWOSCI NA SEGMENT
    # =========================================================

    def frequency_to_segment(self, frequency):
        segment_float = (
            frequency - self.start_lo
        ) / float(self.lo_step)

        segment = int(
            round(segment_float)
        )

        if segment < 0:
            return None

        if segment >= self.num_segments:
            return None

        expected_frequency = (
            self.start_lo
            + segment * self.lo_step
        )

        difference = abs(
            frequency - expected_frequency
        )

        if difference > 1:
            print(
                "Stitcher: LO {} Hz nie pasuje do siatki. "
                "Oczekiwano {} Hz.".format(
                    frequency,
                    expected_frequency
                ),
                flush=True
            )

        return segment

    # =========================================================
    # ZNACZNIK PRZESTRAJANIA
    # =========================================================

    def show_cursor(self, segment):
        """
        Pokazuje pionowy znacznik podczas SETTLING.

        Gdy znacznik jest widoczny:
        - LO jest przestrajane,
        - ramki FFT sa odrzucane,
        - dane nie sa zapisywane.
        """

        self.cursor.fill(self.initial_level)

        center_bin = (
            segment * self.fft_size
            + self.fft_size // 2
        )

        half_width = (
            self.cursor_width // 2
        )

        start_bin = max(
            0,
            center_bin - half_width
        )

        stop_bin = min(
            self.total_bins,
            center_bin + half_width + 1
        )

        self.cursor[
            start_bin:stop_bin
        ] = self.cursor_level

    def hide_cursor(self):
        """
        Ukrywa znacznik podczas odbierania FFT.
        """

        self.cursor.fill(
            self.initial_level
        )

    # =========================================================
    # ROZPOCZECIE NOWEGO SWEEPU
    # =========================================================

    def start_new_sweep(self):
        """
        Nowy sweep zastępuje poprzedni od lewej do prawej.

        Stary wykres nie jest od razu kasowany.
        Dzięki temu nie pojawia się pusta prawa strona.
        """

        self.completed_sweeps += 1
        self.segment_ready.fill(False)

        print(
            "SWEEP {} UKONCZONY. "
            "ROZPOCZYNAM SWEEP {}.".format(
                self.completed_sweeps,
                self.completed_sweeps + 1
            ),
            flush=True
        )

    # =========================================================
    # OBSLUGA NOWEGO LO
    # =========================================================

    def handle_lo(self, msg):
        """
        Po otrzymaniu nowej częstotliwości:

        1. Kończy poprzednie zbieranie.
        2. Ustawia aktualny segment.
        3. Pokazuje znacznik.
        4. Przechodzi do SETTLING.
        5. Odrzuca kolejne ramki FFT.
        """

        if not self.enable:
            return

        frequency = self.read_frequency(msg)

        if frequency is None:
            return

        segment = self.frequency_to_segment(
            frequency
        )

        if segment is None:
            print(
                "Stitcher: LO poza zakresem: {} Hz".format(
                    frequency
                ),
                flush=True
            )
            return

        with self.lock:
            # Powrot z ostatniego segmentu do pierwszego
            # oznacza rozpoczecie nastepnego sweepu.
            if (
                segment == 0
                and self.previous_segment
                == self.num_segments - 1
            ):
                self.start_new_sweep()

            self.current_lo = frequency
            self.current_segment = segment
            self.previous_segment = segment

            # Podczas przestrajania pokazujemy znacznik.
            self.show_cursor(segment)

            # Przejscie do odrzucania ramek.
            self.state = "SETTLING"

            self.settle_counter = 0
            self.collect_counter = 0

            self.accumulator.fill(0.0)

        print(
            "TUNE: {:.3f} GHz, segment {}/{}. "
            "Nie zbieram danych.".format(
                frequency / 1e9,
                segment + 1,
                self.num_segments
            ),
            flush=True
        )

    # =========================================================
    # ZAPIS ZMIERZONEGO FRAGMENTU
    # =========================================================

    def finish_segment(self):
        """
        Oblicza srednia z zebranych ramek i zapisuje
        jeden fragment do pelnego wykresu.
        """

        if self.collect_counter <= 0:
            return

        averaged_fft = (
            self.accumulator
            / float(self.collect_counter)
        ).astype(np.float32)

        start_bin = (
            self.current_segment
            * self.fft_size
        )

        stop_bin = (
            start_bin
            + self.fft_size
        )

        # Zastapienie odpowiedniej czesci wykresu.
        self.spectrum[
            start_bin:stop_bin
        ] = averaged_fft

        self.segment_ready[
            self.current_segment
        ] = True

        ready_count = int(
            np.count_nonzero(
                self.segment_ready
            )
        )

        progress = (
            100.0
            * ready_count
            / float(self.num_segments)
        )

        print(
            "ZAPIS: {:.3f} GHz, segment {}/{}, "
            "postep {:.1f}%".format(
                self.current_lo / 1e9,
                self.current_segment + 1,
                self.num_segments,
                progress
            ),
            flush=True
        )

    # =========================================================
    # GLOWNA FUNKCJA PRZETWARZAJACA
    # =========================================================

    def work(self, input_items, output_items):
        input_vectors = input_items[0]

        # Wyjscie 0: szerokie widmo.
        spectrum_output = output_items[0]

        # Wyjscie 1: znacznik przestrajania.
        cursor_output = output_items[1]

        number_of_items = min(
            len(input_vectors),
            len(spectrum_output),
            len(cursor_output)
        )

        for item_index in range(number_of_items):

            with self.lock:

                if self.enable:

                    # ======================================
                    # SETTLING
                    # ======================================
                    # LO zostalo zmienione.
                    # Ramka FFT jest odrzucana.
                    if self.state == "SETTLING":
                        self.settle_counter += 1

                        if (
                            self.settle_counter
                            >= self.discard_frames
                        ):
                            # LO jest już stabilne.
                            self.state = "COLLECTING"

                            self.collect_counter = 0
                            self.accumulator.fill(0.0)

                            # Znacznik znika podczas odbierania.
                            self.hide_cursor()

                            print(
                                "ODBIERANIE: {:.3f} GHz. "
                                "Zbieram {} ramek FFT.".format(
                                    self.current_lo / 1e9,
                                    self.average_frames
                                ),
                                flush=True
                            )

                    # ======================================
                    # COLLECTING
                    # ======================================
                    # Trwa odbieranie i uśrednianie FFT.
                    elif self.state == "COLLECTING":
                        self.accumulator += (
                            input_vectors[item_index]
                        )

                        self.collect_counter += 1

                        if (
                            self.collect_counter
                            >= self.average_frames
                        ):
                            # Zapis zmierzonego fragmentu.
                            self.finish_segment()

                            # Upewniamy się, że znacznik
                            # pozostaje ukryty.
                            self.hide_cursor()

                            # Czekamy na następne LO.
                            self.state = "HOLD"

                            print(
                                "KONIEC ODBIERANIA: {:.3f} GHz. "
                                "Fragment zapisany.".format(
                                    self.current_lo / 1e9
                                ),
                                flush=True
                            )

                    # ======================================
                    # HOLD
                    # ======================================
                    # Brak zbierania do czasu kolejnego LO.
                    elif self.state == "HOLD":
                        pass

                    # ======================================
                    # IDLE
                    # ======================================
                    # Brak pierwszej częstotliwości lub
                    # pomiar został zatrzymany.
                    elif self.state == "IDLE":
                        pass

                # Wysyłanie aktualnego widma do GUI.
                spectrum_output[item_index][:] = (
                    self.spectrum
                )

                # Wysyłanie znacznika do GUI.
                cursor_output[item_index][:] = (
                    self.cursor
                )

        return number_of_items