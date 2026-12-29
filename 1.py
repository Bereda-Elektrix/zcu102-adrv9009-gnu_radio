"""
ADRV9009 Micro-Doppler Live
RX1 = kanał referencyjny, RX2 = kanał obserwacyjny.
Aplikacja niczego nie zapisuje na dysku.

Wymagane jest stabilne, legalnie używane źródło RF. Program jest odbiorczy.
"""

import queue
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque

import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

try:
    import adi
except ImportError as exc:
    raise SystemExit("Brak pyadi-iio. Zainstaluj: python -m pip install pyadi-iio") from exc

C = 299_792_458.0
EPS = 1e-15


class MicroDopplerEngine:
    def __init__(self):
        self.sdr = None
        self.running = False
        self.worker = None
        self.results = queue.Queue(maxsize=2)

        self.uri = "ip:169.254.59.68"
        self.lo_hz = 2_400_000_000.0
        self.sample_rate_hz = 245_760_000.0
        self.buffer_size = 4096
        self.tone_offset_hz = 2_000_000.0
        self.search_width_hz = 1_000_000.0
        self.history_length = 512
        self.max_doppler_hz = 150.0
        self.clutter_alpha = 0.98

        self.window = None
        self.samples_n = None
        self.last_peak_hz = 0.0
        self.slow_time = deque(maxlen=self.history_length)
        self.timestamps = deque(maxlen=self.history_length)
        self.phase_unwrapped = deque(maxlen=self.history_length)

    @property
    def wavelength(self):
        return C / self.lo_hz

    def connect(self):
        self.sdr = adi.adrv9009(uri=self.uri)
        self.sdr.rx_enabled_channels = [0, 1]
        self.sdr.rx_buffer_size = int(self.buffer_size)

        for attr in ("rx_lo", "trx_lo"):
            if hasattr(self.sdr, attr):
                try:
                    setattr(self.sdr, attr, int(self.lo_hz))
                    break
                except Exception:
                    pass

        try:
            self.sdr.sample_rate = int(self.sample_rate_hz)
        except Exception:
            pass

        test = self.sdr.rx()
        if not isinstance(test, (list, tuple)) or len(test) < 2:
            self.sdr = None
            raise RuntimeError("ADRV9009 nie zwrócił dwóch kanałów RX.")

        actual_n = min(len(test[0]), len(test[1]))
        self.buffer_size = actual_n
        self.window = np.hanning(actual_n)
        self.samples_n = np.arange(actual_n)
        self.clear_history()
        return actual_n

    def clear_history(self):
        self.slow_time.clear()
        self.timestamps.clear()
        self.phase_unwrapped.clear()

    def start(self):
        if self.sdr is None:
            raise RuntimeError("Najpierw połącz z ADRV9009.")
        if self.running:
            return
        self.clear_history()
        self.running = True
        self.worker = threading.Thread(target=self._loop, daemon=True)
        self.worker.start()

    def stop(self):
        self.running = False

    def _receive(self):
        data = self.sdr.rx()
        if not isinstance(data, (list, tuple)) or len(data) < 2:
            raise RuntimeError("Brak danych RX1/RX2.")
        rx1 = np.asarray(data[0], dtype=np.complex128)
        rx2 = np.asarray(data[1], dtype=np.complex128)
        n = min(len(rx1), len(rx2), len(self.window))
        return rx1[:n], rx2[:n]

    def _find_tone_bin(self, rx1):
        n = len(rx1)
        spectrum = np.fft.fft(rx1 * self.window[:n])
        freqs = np.fft.fftfreq(n, d=1.0/self.sample_rate_hz)

        center = self.tone_offset_hz
        half = max(self.search_width_hz / 2.0, self.sample_rate_hz/n)
        mask = (freqs >= center-half) & (freqs <= center+half)
        indices = np.flatnonzero(mask)
        if len(indices) == 0:
            raise RuntimeError("Zakres wyszukiwania tonu nie zawiera żadnego binu FFT.")

        local = indices[np.argmax(np.abs(spectrum[indices]))]
        self.last_peak_hz = float(freqs[local])
        return local, spectrum

    def _extract_cross_channel(self, rx1, rx2):
        peak, x1_fft = self._find_tone_bin(rx1)
        x2_fft = np.fft.fft(rx2 * self.window[:len(rx2)])
        ref = x1_fft[peak]
        surv = x2_fft[peak]

        # Znormalizowany iloczyn krzyżowy usuwa wspólną fazę nadajnika.
        z = surv * np.conj(ref)
        z /= (abs(surv) * abs(ref) + EPS)

        ref_db = 20*np.log10(abs(ref)/len(rx1) + EPS)
        surv_db = 20*np.log10(abs(surv)/len(rx2) + EPS)
        coherence_proxy = abs(np.vdot(rx1, rx2)) / (
            np.linalg.norm(rx1)*np.linalg.norm(rx2) + EPS
        )
        return z, float(ref_db), float(surv_db), float(coherence_proxy)

    def _analyze_slow_time(self):
        z = np.asarray(self.slow_time, dtype=np.complex128)
        t = np.asarray(self.timestamps, dtype=float)
        if len(z) < 32:
            return None

        dt = np.diff(t)
        dt = dt[np.isfinite(dt) & (dt > 0)]
        if len(dt) == 0:
            return None
        slow_fs = 1.0 / np.median(dt)

        # Usunięcie statycznego clutteru przez odjęcie średniej zespolonej.
        z_clean = z - np.mean(z)
        window = np.hanning(len(z_clean))
        doppler = np.fft.fftshift(np.fft.fftfreq(len(z_clean), d=1.0/slow_fs))
        spectrum = np.fft.fftshift(np.fft.fft(z_clean * window))
        power_db = 20*np.log10(np.abs(spectrum) + EPS)
        power_db -= np.max(power_db)

        valid = np.abs(doppler) <= self.max_doppler_hz
        if not np.any(valid):
            return None
        d = doppler[valid]
        p = power_db[valid]

        # Odrzuć bardzo bliskie DC podczas wyboru ruchu.
        motion_mask = np.abs(d) >= max(0.5, slow_fs/len(z))
        if np.any(motion_mask):
            idx_local = np.argmax(p[motion_mask])
            dominant_hz = float(d[motion_mask][idx_local])
            peak_db = float(p[motion_mask][idx_local])
        else:
            dominant_hz = 0.0
            peak_db = -120.0

        # W układzie bistatycznym jest to prędkość równoważna, nie pełna prędkość celu.
        equivalent_velocity = dominant_hz * self.wavelength / 2.0
        energy = float(np.mean(np.abs(z_clean)**2))
        motion = peak_db > -18.0 and energy > 1e-5

        return {
            "doppler": d,
            "power_db": p,
            "dominant_hz": dominant_hz,
            "velocity": equivalent_velocity,
            "slow_fs": slow_fs,
            "motion": motion,
            "energy": energy,
            "z_clean": z_clean,
        }

    def _publish(self, item):
        try:
            self.results.get_nowait()
        except queue.Empty:
            pass
        try:
            self.results.put_nowait(item)
        except queue.Full:
            pass

    def _loop(self):
        while self.running:
            started = time.perf_counter()
            try:
                rx1, rx2 = self._receive()
                z, ref_db, surv_db, coherence = self._extract_cross_channel(rx1, rx2)
                now = time.perf_counter()
                self.slow_time.append(z)
                self.timestamps.append(now)

                phase = np.angle(np.asarray(self.slow_time))
                phase = np.unwrap(phase)
                analysis = self._analyze_slow_time()

                self._publish((
                    "data", analysis, phase, ref_db, surv_db,
                    coherence, self.last_peak_hz,
                    time.perf_counter()-started,
                    len(self.slow_time)
                ))
            except Exception as exc:
                self._publish(("error", str(exc)))
                self.running = False


class MicroDopplerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ADRV9009 Motion & Micro-Doppler")
        self.geometry("1180x820")
        self.minsize(920, 680)
        self.engine = MicroDopplerEngine()
        self.connected = False
        self.spectrogram_rows = 180
        self.spectrogram_cols = 301
        self.spectrogram = np.full((self.spectrogram_rows, self.spectrogram_cols), -60.0)
        self._build_ui()
        self.after(40, self._poll)
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _build_ui(self):
        controls = ttk.LabelFrame(self, text="Ustawienia", padding=8)
        controls.pack(fill="x", padx=8, pady=6)

        self.uri = tk.StringVar(value="ip:169.254.59.68")
        self.lo = tk.StringVar(value="2400")
        self.offset = tk.StringVar(value="2.0")
        self.search = tk.StringVar(value="1.0")
        self.buffer = tk.StringVar(value="4096")
        self.max_doppler = tk.StringVar(value="150")

        fields = [
            ("URI", self.uri, 19),
            ("LO [MHz]", self.lo, 9),
            ("Ton względem LO [MHz]", self.offset, 10),
            ("Zakres tonu [MHz]", self.search, 10),
            ("Bufor", self.buffer, 8),
            ("Max Doppler [Hz]", self.max_doppler, 9),
        ]
        for i, (label, var, width) in enumerate(fields):
            ttk.Label(controls, text=label).grid(row=0, column=i, padx=3, sticky="w")
            ttk.Entry(controls, textvariable=var, width=width).grid(row=1, column=i, padx=3)

        row = ttk.Frame(self, padding=(8, 0, 8, 5))
        row.pack(fill="x")
        self.connect_btn = ttk.Button(row, text="Połącz", command=self._connect)
        self.connect_btn.pack(side="left", padx=3)
        self.start_btn = ttk.Button(row, text="START", command=self._start, state="disabled")
        self.start_btn.pack(side="left", padx=3)
        self.stop_btn = ttk.Button(row, text="STOP", command=self._stop, state="disabled")
        self.stop_btn.pack(side="left", padx=3)
        self.clear_btn = ttk.Button(row, text="Wyczyść clutter", command=self._clear, state="disabled")
        self.clear_btn.pack(side="left", padx=3)

        self.motion_text = tk.StringVar(value="MOTION: --")
        self.metrics_text = tk.StringVar(value="Niepołączony")
        ttk.Label(row, textvariable=self.motion_text, font=("Segoe UI", 13, "bold")).pack(side="right", padx=8)
        ttk.Label(self, textvariable=self.metrics_text, padding=(10, 2)).pack(fill="x")

        self.fig = Figure(figsize=(11, 7), dpi=100, constrained_layout=True)
        grid = self.fig.add_gridspec(2, 2, height_ratios=[1.5, 1.0])
        self.ax_specgram = self.fig.add_subplot(grid[0, :])
        self.ax_doppler = self.fig.add_subplot(grid[1, 0])
        self.ax_phase = self.fig.add_subplot(grid[1, 1])

        self.spec_image = self.ax_specgram.imshow(
            self.spectrogram, aspect="auto", origin="lower",
            extent=[-150, 150, 0, self.spectrogram_rows],
            cmap="turbo", vmin=-50, vmax=0
        )
        self.ax_specgram.set_title("LIVE MICRO-DOPPLER")
        self.ax_specgram.set_xlabel("Doppler [Hz]")
        self.ax_specgram.set_ylabel("Historia")
        self.fig.colorbar(self.spec_image, ax=self.ax_specgram, label="Poziom względny [dB]")

        self.doppler_line, = self.ax_doppler.plot([], [], color="tab:blue")
        self.peak_line = self.ax_doppler.axvline(0, color="tab:red", linestyle="--")
        self.ax_doppler.set_title("Bieżące widmo Dopplera")
        self.ax_doppler.set_xlabel("Doppler [Hz]")
        self.ax_doppler.set_ylabel("Poziom [dB]")
        self.ax_doppler.set_ylim(-60, 3)
        self.ax_doppler.grid(True)

        self.phase_line, = self.ax_phase.plot([], [], color="tab:purple")
        self.ax_phase.set_title("Faza RX2 × conj(RX1)")
        self.ax_phase.set_xlabel("Próbka slow-time")
        self.ax_phase.set_ylabel("Faza [rad]")
        self.ax_phase.grid(True)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=4)

    def _settings(self):
        try:
            uri = self.uri.get().strip()
            lo = float(self.lo.get()) * 1e6
            offset = float(self.offset.get()) * 1e6
            search = float(self.search.get()) * 1e6
            buffer_size = int(self.buffer.get())
            max_doppler = float(self.max_doppler.get())
        except ValueError as exc:
            raise ValueError("Niepoprawne ustawienia liczbowe.") from exc
        if not uri or lo <= 0 or search <= 0 or buffer_size < 1024 or max_doppler <= 0:
            raise ValueError("Sprawdź URI, LO, zakres, bufor i Max Doppler.")
        return uri, lo, offset, search, min(buffer_size, 262144), max_doppler

    def _connect(self):
        try:
            uri, lo, offset, search, buffer_size, max_doppler = self._settings()
            e = self.engine
            e.uri, e.lo_hz = uri, lo
            e.tone_offset_hz, e.search_width_hz = offset, search
            e.buffer_size, e.max_doppler_hz = buffer_size, max_doppler
            self.metrics_text.set("Łączenie...")
            self.update_idletasks()
            n = e.connect()
            self.connected = True
            self.metrics_text.set(f"Połączono z {uri} | N={n} | RX1=reference, RX2=surveillance")
            self.start_btn.config(state="normal")
            self.clear_btn.config(state="normal")
        except Exception as exc:
            messagebox.showerror("Połączenie", str(exc))
            self.metrics_text.set("Błąd połączenia")

    def _start(self):
        try:
            self.engine.start()
            self.connect_btn.config(state="disabled")
            self.start_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
            self.motion_text.set("MOTION: ANALIZA...")
        except Exception as exc:
            messagebox.showerror("START", str(exc))

    def _stop(self):
        self.engine.stop()
        self.connect_btn.config(state="normal")
        self.start_btn.config(state="normal" if self.connected else "disabled")
        self.stop_btn.config(state="disabled")
        self.motion_text.set("MOTION: STOP")

    def _clear(self):
        self.engine.clear_history()
        self.spectrogram[:] = -60
        self.spec_image.set_data(self.spectrogram)
        self.canvas.draw_idle()
        self.motion_text.set("MOTION: CLUTTER WYCZYSZCZONY")

    def _poll(self):
        newest = None
        try:
            while True:
                newest = self.engine.results.get_nowait()
        except queue.Empty:
            pass

        if newest:
            if newest[0] == "error":
                self._stop()
                messagebox.showerror("Błąd pomiaru", newest[1])
            else:
                _, analysis, phase, ref_db, surv_db, coherence, peak_hz, elapsed, count = newest
                x_phase = np.arange(len(phase))
                self.phase_line.set_data(x_phase, phase)
                self.ax_phase.relim()
                self.ax_phase.autoscale_view()

                if analysis is not None:
                    d = analysis["doppler"]
                    p = analysis["power_db"]
                    dominant = analysis["dominant_hz"]
                    velocity = analysis["velocity"]

                    self.doppler_line.set_data(d, p)
                    self.peak_line.set_xdata([dominant, dominant])
                    self.ax_doppler.set_xlim(-self.engine.max_doppler_hz, self.engine.max_doppler_hz)

                    target_axis = np.linspace(
                        -self.engine.max_doppler_hz,
                        self.engine.max_doppler_hz,
                        self.spectrogram_cols
                    )
                    row = np.interp(target_axis, d, p, left=-60, right=-60)
                    self.spectrogram[:-1] = self.spectrogram[1:]
                    self.spectrogram[-1] = np.clip(row, -60, 0)
                    self.spec_image.set_data(self.spectrogram)
                    self.spec_image.set_extent([
                        -self.engine.max_doppler_hz,
                        self.engine.max_doppler_hz,
                        0, self.spectrogram_rows
                    ])

                    state = "WYKRYTY" if analysis["motion"] else "BRAK"
                    direction = "zbliżanie*" if dominant > 0 else "oddalanie*" if dominant < 0 else "statyczny"
                    self.motion_text.set(f"MOTION: {state}")
                    self.metrics_text.set(
                        f"Doppler {dominant:+.2f} Hz | v_eq {velocity:+.3f} m/s | {direction} | "
                        f"ton {peak_hz/1e6:+.4f} MHz | ref {ref_db:.1f} dB | surv {surv_db:.1f} dB | "
                        f"coherence {coherence:.2f} | slow Fs {analysis['slow_fs']:.1f} Hz | "
                        f"{elapsed*1000:.0f} ms/blok | Nslow={count}"
                    )
                else:
                    self.metrics_text.set(
                        f"Zbieranie slow-time {count}/32 | ton {peak_hz/1e6:+.4f} MHz | "
                        f"ref {ref_db:.1f} dB | surv {surv_db:.1f} dB"
                    )

                self.canvas.draw_idle()

        self.after(40, self._poll)

    def _close(self):
        self.engine.stop()
        self.destroy()


if __name__ == "__main__":
    MicroDopplerApp().mainloop()
