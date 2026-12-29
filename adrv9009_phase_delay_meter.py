"""
ADRV9009 Dual-RX Phase & Delay Meter

Pomiary czasu rzeczywistego:
- amplituda RX1/RX2 i różnica amplitudy,
- różnica fazy na dominującym sygnale,
- koherencja między kanałami,
- opóźnienie z nachylenia fazy cross-spectrum,
- SNR obu kanałów,
- stabilność i niepewność wyniku,
- przesterowanie,
- ocena jakości GOOD / WARNING / INVALID.

Program nie zapisuje próbek IQ na dysku.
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

EPS = 1e-15


def wrap_deg(value):
    return (value + 180.0) % 360.0 - 180.0


def circular_mean_deg(values):
    if not values:
        return float("nan")
    radians = np.deg2rad(values)
    return float(np.rad2deg(np.angle(np.mean(np.exp(1j*radians)))))


def circular_std_deg(values):
    if len(values) < 2:
        return float("nan")
    radians = np.deg2rad(values)
    resultant = np.abs(np.mean(np.exp(1j*radians)))
    resultant = np.clip(resultant, EPS, 1.0)
    return float(np.rad2deg(np.sqrt(-2.0*np.log(resultant))))


class PhaseDelayEngine:
    def __init__(self):
        self.sdr = None
        self.running = False
        self.thread = None
        self.results = queue.Queue(maxsize=2)

        self.uri = "ip:169.254.59.68"
        self.lo_hz = 2_400_000_000.0
        self.sample_rate_hz = 245_760_000.0
        self.buffer_size = 16_384
        self.search_center_hz = 0.0
        self.search_width_hz = 20_000_000.0
        self.history_size = 100

        self.window = None
        self.window_gain = None
        self.freq = None

        self.amp_cal_db = 0.0
        self.phase_cal_deg = 0.0
        self.delay_cal_s = 0.0

        self.phase_history = deque(maxlen=self.history_size)
        self.delay_history = deque(maxlen=self.history_size)
        self.amp_diff_history = deque(maxlen=self.history_size)
        self.coherence_history = deque(maxlen=self.history_size)

    def _prepare(self, n):
        self.buffer_size = int(n)
        self.window = np.hanning(n)
        self.window_gain = np.sum(self.window) + EPS
        self.freq = np.fft.fftshift(np.fft.fftfreq(n, d=1.0/self.sample_rate_hz))

    def connect(self):
        self.sdr = adi.adrv9009(uri=self.uri)
        self.sdr.rx_enabled_channels = [0, 1]
        self.sdr.rx_buffer_size = int(self.buffer_size)

        lo_set = False
        for attr in ("rx_lo", "trx_lo"):
            if hasattr(self.sdr, attr):
                try:
                    setattr(self.sdr, attr, int(self.lo_hz))
                    lo_set = True
                    break
                except Exception:
                    pass

        try:
            self.sdr.sample_rate = int(self.sample_rate_hz)
        except Exception:
            pass

        data = self.sdr.rx()
        if not isinstance(data, (list, tuple)) or len(data) < 2:
            self.sdr = None
            raise RuntimeError("Urządzenie nie zwróciło dwóch kanałów RX.")

        n = min(len(data[0]), len(data[1]))
        self._prepare(n)
        self.clear_history()
        return n, lo_set

    def clear_history(self):
        self.phase_history.clear()
        self.delay_history.clear()
        self.amp_diff_history.clear()
        self.coherence_history.clear()

    def start(self):
        if self.sdr is None:
            raise RuntimeError("Najpierw połącz z ADRV9009.")
        if self.running:
            return
        self.clear_history()
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def calibrate(self, blocks=20):
        if self.sdr is None:
            raise RuntimeError("Najpierw połącz z ADRV9009.")
        phase_values, delay_values, amp_values = [], [], []
        for _ in range(blocks):
            measurement = self._measure_once(apply_calibration=False)
            if measurement["valid_signal"]:
                phase_values.append(measurement["phase_deg_raw"])
                amp_values.append(measurement["amp_diff_db_raw"])
                if np.isfinite(measurement["delay_s_raw"]):
                    delay_values.append(measurement["delay_s_raw"])
        if len(phase_values) < max(5, blocks//3):
            raise RuntimeError("Za mało poprawnych bloków do kalibracji. Zwiększ poziom sygnału.")
        self.phase_cal_deg = circular_mean_deg(phase_values)
        self.amp_cal_db = float(np.mean(amp_values))
        self.delay_cal_s = float(np.mean(delay_values)) if delay_values else 0.0
        self.clear_history()
        return self.amp_cal_db, self.phase_cal_deg, self.delay_cal_s, len(phase_values)

    def reset_calibration(self):
        self.amp_cal_db = 0.0
        self.phase_cal_deg = 0.0
        self.delay_cal_s = 0.0
        self.clear_history()

    def _receive(self):
        data = self.sdr.rx()
        if not isinstance(data, (list, tuple)) or len(data) < 2:
            raise RuntimeError("Brak danych RX1/RX2.")
        rx1 = np.asarray(data[0], dtype=np.complex128)
        rx2 = np.asarray(data[1], dtype=np.complex128)
        n = min(len(rx1), len(rx2), self.buffer_size)
        if n != self.buffer_size:
            self._prepare(n)
        return rx1[:n], rx2[:n]

    def _full_scale(self, rx1, rx2):
        peak = max(float(np.max(np.abs(rx1))), float(np.max(np.abs(rx2))))
        return 1.0 if peak <= 2.0 else 32768.0

    def _fft(self, x):
        return np.fft.fftshift(np.fft.fft(x*self.window)) / self.window_gain

    def _search_mask(self):
        half = max(self.search_width_hz/2.0, self.sample_rate_hz/self.buffer_size)
        mask = (self.freq >= self.search_center_hz-half) & (self.freq <= self.search_center_hz+half)
        # Pomijamy mały obszar DC, jeśli zakres go zawiera.
        dc_guard = max(2, self.buffer_size//500)
        center = self.buffer_size//2
        mask[max(0, center-dc_guard):min(self.buffer_size, center+dc_guard+1)] = False
        return mask

    def _snr(self, power, peak_bin, signal_half_width=3, guard=10):
        n = len(power)
        sig_slice = slice(max(0, peak_bin-signal_half_width), min(n, peak_bin+signal_half_width+1))
        signal_power = float(np.sum(power[sig_slice]))

        noise_mask = self._search_mask()
        noise_mask[max(0, peak_bin-guard):min(n, peak_bin+guard+1)] = False
        noise_bins = power[noise_mask]
        if len(noise_bins) < 16:
            return float("nan"), float("nan")
        noise_per_bin = float(np.median(noise_bins))
        equivalent_noise = noise_per_bin * (2*signal_half_width+1)
        snr_db = 10*np.log10((signal_power+EPS)/(equivalent_noise+EPS))
        return float(snr_db), float(10*np.log10(noise_per_bin+EPS))

    def _coherence(self, rx1, rx2):
        # Uśredniona koherencja zespolona w segmentach czasowych.
        segments = 8
        length = len(rx1)//segments
        if length < 64:
            return float("nan")
        s11 = s22 = 0.0
        s12 = 0.0j
        for i in range(segments):
            a = rx1[i*length:(i+1)*length]
            b = rx2[i*length:(i+1)*length]
            a = a - np.mean(a)
            b = b - np.mean(b)
            s11 += np.vdot(a, a).real
            s22 += np.vdot(b, b).real
            s12 += np.vdot(a, b)
        return float(np.abs(s12)**2/(s11*s22+EPS))

    def _delay_from_phase_slope(self, X1, X2, peak_bin, noise1):
        cross = X2*np.conj(X1)
        cross_mag = np.abs(cross)
        p1 = np.abs(X1)**2
        p2 = np.abs(X2)**2

        # Używamy ciągłego obszaru wokół dominującego sygnału.
        threshold = max(float(noise1)*10.0, float(np.max(p1))*1e-4)
        valid = (p1 > threshold) & (p2 > threshold)
        valid &= self._search_mask()

        # Zostaw spójny obszar nie większy niż +/- N/8 wokół piku.
        radius = min(self.buffer_size//8, 2048)
        local = np.zeros_like(valid)
        local[max(0, peak_bin-radius):min(self.buffer_size, peak_bin+radius+1)] = True
        valid &= local
        idx = np.flatnonzero(valid)

        if len(idx) < 12:
            return float("nan"), float("nan"), 0

        f = self.freq[idx]
        phase = np.unwrap(np.angle(cross[idx]))
        weights = cross_mag[idx]
        weights = weights/(np.max(weights)+EPS)

        # Ważone dopasowanie: phase = 2*pi*f*tau + offset.
        A = np.column_stack((f, np.ones_like(f)))
        Aw = A*np.sqrt(weights)[:, None]
        yw = phase*np.sqrt(weights)
        coef, _, _, _ = np.linalg.lstsq(Aw, yw, rcond=None)
        fitted = A@coef
        residual = phase-fitted
        dof = max(1, len(f)-2)
        sigma2 = float(np.sum(weights*residual**2)/dof)
        covariance = sigma2*np.linalg.pinv(Aw.T@Aw)
        slope = float(coef[0])
        slope_std = float(np.sqrt(max(covariance[0, 0], 0.0)))
        delay_s = slope/(2*np.pi)
        delay_std_s = slope_std/(2*np.pi)
        return delay_s, delay_std_s, len(idx)

    def _quality(self, m):
        reasons = []
        if m["overload"]:
            reasons.append("ADC OVERLOAD")
        if not m["valid_signal"]:
            reasons.append("NO SIGNAL")
        if np.isfinite(m["snr1_db"]) and m["snr1_db"] < 15:
            reasons.append("LOW SNR RX1")
        if np.isfinite(m["snr2_db"]) and m["snr2_db"] < 15:
            reasons.append("LOW SNR RX2")
        if np.isfinite(m["coherence"]) and m["coherence"] < 0.80:
            reasons.append("LOW COHERENCE")
        if len(self.phase_history) >= 10 and m["phase_std_deg"] > 3.0:
            reasons.append("UNSTABLE PHASE")
        if m["delay_bins"] < 12:
            reasons.append("DELAY NEEDS WIDEBAND SIGNAL")

        fatal = any(x in reasons for x in ("ADC OVERLOAD", "NO SIGNAL"))
        if fatal:
            status = "INVALID"
        elif reasons:
            status = "WARNING"
        else:
            status = "GOOD"
        return status, reasons

    def _measure_once(self, apply_calibration=True):
        rx1, rx2 = self._receive()
        full_scale = self._full_scale(rx1, rx2)
        peak_adc1 = float(np.max(np.abs(rx1))/full_scale)
        peak_adc2 = float(np.max(np.abs(rx2))/full_scale)
        overload = max(peak_adc1, peak_adc2) >= 0.98

        X1 = self._fft(rx1)
        X2 = self._fft(rx2)
        p1 = np.abs(X1)**2
        p2 = np.abs(X2)**2
        mask = self._search_mask()
        candidates = np.flatnonzero(mask)
        if len(candidates) == 0:
            raise RuntimeError("Zakres wyszukiwania nie zawiera binów FFT.")
        peak_bin = int(candidates[np.argmax(p1[candidates])])

        span = 3
        sl = slice(max(0, peak_bin-span), min(self.buffer_size, peak_bin+span+1))
        amp1 = float(np.sqrt(np.sum(p1[sl])))
        amp2 = float(np.sqrt(np.sum(p2[sl])))
        amp1_dbfs = 20*np.log10(amp1/full_scale+EPS)
        amp2_dbfs = 20*np.log10(amp2/full_scale+EPS)
        amp_diff_raw = amp2_dbfs-amp1_dbfs

        cross_peak = np.sum(X2[sl]*np.conj(X1[sl]))
        phase_raw = float(np.rad2deg(np.angle(cross_peak)))

        snr1, noise1_db = self._snr(p1, peak_bin)
        snr2, noise2_db = self._snr(p2, peak_bin)
        noise1_linear = 10**(noise1_db/10) if np.isfinite(noise1_db) else 0.0
        delay_raw, delay_unc_raw, delay_bins = self._delay_from_phase_slope(X1, X2, peak_bin, noise1_linear)
        coherence = self._coherence(rx1, rx2)

        valid_signal = bool(np.isfinite(snr1) and snr1 >= 6 and np.isfinite(snr2) and snr2 >= 6)

        amp_diff = amp_diff_raw-self.amp_cal_db if apply_calibration else amp_diff_raw
        phase_deg = wrap_deg(phase_raw-self.phase_cal_deg) if apply_calibration else phase_raw
        delay_s = delay_raw-self.delay_cal_s if apply_calibration and np.isfinite(delay_raw) else delay_raw

        if apply_calibration:
            self.phase_history.append(phase_deg)
            self.amp_diff_history.append(amp_diff)
            self.coherence_history.append(coherence)
            if np.isfinite(delay_s):
                self.delay_history.append(delay_s)

        phase_std = circular_std_deg(list(self.phase_history))
        amp_std = float(np.std(self.amp_diff_history, ddof=1)) if len(self.amp_diff_history) > 1 else float("nan")
        delay_std = float(np.std(self.delay_history, ddof=1)) if len(self.delay_history) > 1 else float("nan")

        m = {
            "frequency_offset_hz": float(self.freq[peak_bin]),
            "rf_frequency_hz": float(self.lo_hz+self.freq[peak_bin]),
            "amp1_dbfs": float(amp1_dbfs),
            "amp2_dbfs": float(amp2_dbfs),
            "amp_diff_db_raw": float(amp_diff_raw),
            "amp_diff_db": float(amp_diff),
            "phase_deg_raw": float(phase_raw),
            "phase_deg": float(phase_deg),
            "coherence": float(coherence),
            "delay_s_raw": float(delay_raw),
            "delay_s": float(delay_s),
            "delay_fit_unc_s": float(delay_unc_raw),
            "delay_bins": int(delay_bins),
            "snr1_db": float(snr1),
            "snr2_db": float(snr2),
            "phase_std_deg": float(phase_std),
            "amp_std_db": float(amp_std),
            "delay_std_s": float(delay_std),
            "peak_adc1_pct": 100*peak_adc1,
            "peak_adc2_pct": 100*peak_adc2,
            "overload": bool(overload),
            "valid_signal": valid_signal,
            "freq_axis_hz": self.freq.copy(),
            "spec1_dbfs": 20*np.log10(np.abs(X1)/full_scale+EPS),
            "spec2_dbfs": 20*np.log10(np.abs(X2)/full_scale+EPS),
            "history_phase": np.asarray(self.phase_history, dtype=float),
            "history_amp": np.asarray(self.amp_diff_history, dtype=float),
        }
        if apply_calibration:
            m["quality"], m["quality_reasons"] = self._quality(m)
        return m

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
                m = self._measure_once(apply_calibration=True)
                m["elapsed_s"] = time.perf_counter()-started
                self._publish(("data", m))
            except Exception as exc:
                self._publish(("error", str(exc)))
                self.running = False


class MeterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ADRV9009 Dual-RX Phase & Delay Meter")
        self.geometry("1320x900")
        self.minsize(1050, 720)
        self.engine = PhaseDelayEngine()
        self.connected = False
        self.cards = {}
        self._build()
        self.after(40, self._poll)
        self.protocol("WM_DELETE_WINDOW", self._close)

    def _build(self):
        settings = ttk.LabelFrame(self, text="Konfiguracja", padding=8)
        settings.pack(fill="x", padx=8, pady=6)

        self.uri_var = tk.StringVar(value="ip:169.254.59.68")
        self.lo_var = tk.StringVar(value="2400")
        self.fs_var = tk.StringVar(value="245.76")
        self.buffer_var = tk.StringVar(value="16384")
        self.center_var = tk.StringVar(value="0")
        self.width_var = tk.StringVar(value="20")

        fields = [
            ("URI", self.uri_var, 19),
            ("LO [MHz]", self.lo_var, 9),
            ("Fs [MS/s]", self.fs_var, 9),
            ("Bufor", self.buffer_var, 8),
            ("Środek szukania [MHz]", self.center_var, 11),
            ("Szerokość szukania [MHz]", self.width_var, 11),
        ]
        for col, (label, var, width) in enumerate(fields):
            ttk.Label(settings, text=label).grid(row=0, column=col, padx=3, sticky="w")
            ttk.Entry(settings, textvariable=var, width=width).grid(row=1, column=col, padx=3)

        buttons = ttk.Frame(self, padding=(8, 0, 8, 5))
        buttons.pack(fill="x")
        self.connect_btn = ttk.Button(buttons, text="Połącz", command=self._connect)
        self.connect_btn.pack(side="left", padx=3)
        self.cal_btn = ttk.Button(buttons, text="Kalibruj RX1=RX2", command=self._calibrate, state="disabled")
        self.cal_btn.pack(side="left", padx=3)
        self.reset_btn = ttk.Button(buttons, text="Reset kalibracji", command=self._reset_calibration, state="disabled")
        self.reset_btn.pack(side="left", padx=3)
        self.start_btn = ttk.Button(buttons, text="START", command=self._start, state="disabled")
        self.start_btn.pack(side="left", padx=3)
        self.stop_btn = ttk.Button(buttons, text="STOP", command=self._stop, state="disabled")
        self.stop_btn.pack(side="left", padx=3)
        self.status_var = tk.StringVar(value="Niepołączony")
        ttk.Label(buttons, textvariable=self.status_var).pack(side="right", padx=8)

        cards_frame = ttk.Frame(self, padding=(8, 0))
        cards_frame.pack(fill="x")
        names = [
            "RX1", "RX2", "Δ amplitudy", "Δ fazy", "Koherencja",
            "Opóźnienie", "SNR RX1", "SNR RX2", "Stabilność", "ADC", "Jakość"
        ]
        for i, name in enumerate(names):
            frame = ttk.LabelFrame(cards_frame, text=name, padding=5)
            frame.grid(row=i//6, column=i%6, padx=3, pady=3, sticky="nsew")
            value = tk.StringVar(value="--")
            label = ttk.Label(frame, textvariable=value, font=("Segoe UI", 11, "bold"), width=18, anchor="center")
            label.pack()
            self.cards[name] = value
        for i in range(6):
            cards_frame.columnconfigure(i, weight=1)

        self.fig = Figure(figsize=(12, 6.5), dpi=100, constrained_layout=True)
        gs = self.fig.add_gridspec(2, 2)
        self.ax_spec = self.fig.add_subplot(gs[0, :])
        self.ax_phase = self.fig.add_subplot(gs[1, 0])
        self.ax_amp = self.fig.add_subplot(gs[1, 1])

        self.line1, = self.ax_spec.plot([], [], label="RX1", lw=0.9)
        self.line2, = self.ax_spec.plot([], [], label="RX2", lw=0.9)
        self.peak_line = self.ax_spec.axvline(0, color="tab:red", ls="--")
        self.ax_spec.set_title("Widmo RX1/RX2")
        self.ax_spec.set_xlabel("Offset od LO [MHz]")
        self.ax_spec.set_ylabel("Poziom [dBFS]")
        self.ax_spec.grid(True)
        self.ax_spec.legend()

        self.phase_line, = self.ax_phase.plot([], [], color="tab:purple")
        self.ax_phase.axhline(0, color="black", lw=0.8)
        self.ax_phase.set_title("Stabilność różnicy fazy")
        self.ax_phase.set_xlabel("Ostatnie pomiary")
        self.ax_phase.set_ylabel("Faza [°]")
        self.ax_phase.grid(True)

        self.amp_line, = self.ax_amp.plot([], [], color="tab:green")
        self.ax_amp.axhline(0, color="black", lw=0.8)
        self.ax_amp.set_title("Stabilność różnicy amplitudy")
        self.ax_amp.set_xlabel("Ostatnie pomiary")
        self.ax_amp.set_ylabel("RX2 - RX1 [dB]")
        self.ax_amp.grid(True)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=5)

    def _settings(self):
        try:
            uri = self.uri_var.get().strip()
            lo = float(self.lo_var.get())*1e6
            fs = float(self.fs_var.get())*1e6
            buffer_size = int(self.buffer_var.get())
            center = float(self.center_var.get())*1e6
            width = float(self.width_var.get())*1e6
        except ValueError as exc:
            raise ValueError("Sprawdź wartości liczbowe konfiguracji.") from exc
        if not uri or lo <= 0 or fs <= 0 or buffer_size < 1024 or width <= 0:
            raise ValueError("Niepoprawne URI, LO, Fs, bufor lub szerokość wyszukiwania.")
        if abs(center)+width/2 > fs/2:
            raise ValueError("Zakres szukania wychodzi poza pasmo Nyquista ±Fs/2.")
        return uri, lo, fs, min(buffer_size, 262144), center, width

    def _apply_settings(self):
        uri, lo, fs, buffer_size, center, width = self._settings()
        e = self.engine
        e.uri, e.lo_hz, e.sample_rate_hz = uri, lo, fs
        e.buffer_size, e.search_center_hz, e.search_width_hz = buffer_size, center, width

    def _connect(self):
        try:
            self._apply_settings()
            self.status_var.set("Łączenie...")
            self.update_idletasks()
            n, lo_set = self.engine.connect()
            self.connected = True
            self.status_var.set(f"Połączono | N={n}" + ("" if lo_set else " | LO z profilu"))
            for button in (self.cal_btn, self.reset_btn, self.start_btn):
                button.config(state="normal")
        except Exception as exc:
            self.status_var.set("Błąd połączenia")
            messagebox.showerror("Połączenie", str(exc))

    def _calibrate(self):
        if self.engine.running:
            messagebox.showwarning("Kalibracja", "Najpierw zatrzymaj pomiar.")
            return
        try:
            self.status_var.set("Kalibracja 20 bloków...")
            self.update_idletasks()
            amp, phase, delay, count = self.engine.calibrate(20)
            self.status_var.set(
                f"Kalibracja OK ({count}) | A={amp:+.3f} dB | φ={phase:+.2f}° | τ={delay*1e9:+.3f} ns"
            )
        except Exception as exc:
            messagebox.showerror("Kalibracja", str(exc))
            self.status_var.set("Kalibracja nieudana")

    def _reset_calibration(self):
        self.engine.reset_calibration()
        self.status_var.set("Kalibracja wyzerowana")

    def _start(self):
        try:
            self.engine.start()
            self.connect_btn.config(state="disabled")
            self.cal_btn.config(state="disabled")
            self.reset_btn.config(state="disabled")
            self.start_btn.config(state="disabled")
            self.stop_btn.config(state="normal")
            self.status_var.set("Pomiar w czasie rzeczywistym")
        except Exception as exc:
            messagebox.showerror("START", str(exc))

    def _stop(self):
        self.engine.stop()
        self.connect_btn.config(state="normal")
        self.cal_btn.config(state="normal" if self.connected else "disabled")
        self.reset_btn.config(state="normal" if self.connected else "disabled")
        self.start_btn.config(state="normal" if self.connected else "disabled")
        self.stop_btn.config(state="disabled")
        self.status_var.set("Zatrzymano")

    @staticmethod
    def _fmt(value, unit, digits=2, unavailable="N/A"):
        return f"{value:+.{digits}f} {unit}" if np.isfinite(value) else unavailable

    def _update_cards(self, m):
        self.cards["RX1"].set(f"{m['amp1_dbfs']:.2f} dBFS")
        self.cards["RX2"].set(f"{m['amp2_dbfs']:.2f} dBFS")
        self.cards["Δ amplitudy"].set(self._fmt(m['amp_diff_db'], "dB", 3))
        self.cards["Δ fazy"].set(self._fmt(m['phase_deg'], "°", 2))
        self.cards["Koherencja"].set(f"{m['coherence']:.4f}")

        if np.isfinite(m['delay_s']):
            self.cards["Opóźnienie"].set(f"{m['delay_s']*1e9:+.3f} ns")
        else:
            self.cards["Opóźnienie"].set("N/A: potrzebne pasmo")

        self.cards["SNR RX1"].set(self._fmt(m['snr1_db'], "dB", 1))
        self.cards["SNR RX2"].set(self._fmt(m['snr2_db'], "dB", 1))

        phase_std = m['phase_std_deg']
        amp_std = m['amp_std_db']
        self.cards["Stabilność"].set(
            f"σφ={phase_std:.2f}° | σA={amp_std:.3f} dB"
            if np.isfinite(phase_std) and np.isfinite(amp_std) else "zbieranie..."
        )
        overload_text = "OVERLOAD" if m['overload'] else f"{max(m['peak_adc1_pct'],m['peak_adc2_pct']):.1f}% FS"
        self.cards["ADC"].set(overload_text)
        reasons = ", ".join(m['quality_reasons'][:2]) if m['quality_reasons'] else "VALID"
        self.cards["Jakość"].set(f"{m['quality']} | {reasons}")

    def _update_plots(self, m):
        x = m['freq_axis_hz']/1e6
        self.line1.set_data(x, m['spec1_dbfs'])
        self.line2.set_data(x, m['spec2_dbfs'])
        self.peak_line.set_xdata([m['frequency_offset_hz']/1e6]*2)
        center = self.engine.search_center_hz/1e6
        half = self.engine.search_width_hz/2e6
        self.ax_spec.set_xlim(center-half, center+half)
        shown = (x >= center-half) & (x <= center+half)
        if np.any(shown):
            ymin = min(np.nanpercentile(m['spec1_dbfs'][shown], 2), np.nanpercentile(m['spec2_dbfs'][shown], 2))-5
            ymax = max(np.nanmax(m['spec1_dbfs'][shown]), np.nanmax(m['spec2_dbfs'][shown]))+5
            self.ax_spec.set_ylim(max(-180, ymin), min(20, ymax))
        self.ax_spec.set_title(
            f"RF {m['rf_frequency_hz']/1e6:.6f} MHz | offset {m['frequency_offset_hz']/1e6:+.6f} MHz"
        )

        hp = m['history_phase']
        ha = m['history_amp']
        self.phase_line.set_data(np.arange(len(hp)), hp)
        self.amp_line.set_data(np.arange(len(ha)), ha)
        for ax in (self.ax_phase, self.ax_amp):
            ax.relim()
            ax.autoscale_view()
        self.canvas.draw_idle()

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
                m = newest[1]
                self._update_cards(m)
                self._update_plots(m)
                self.status_var.set(
                    f"{m['quality']} | {m['elapsed_s']*1000:.0f} ms/blok | "
                    f"φ={m['phase_deg']:+.2f}° | A={m['amp_diff_db']:+.3f} dB | γ²={m['coherence']:.3f}"
                )
        self.after(40, self._poll)

    def _close(self):
        self.engine.stop()
        self.destroy()


if __name__ == "__main__":
    MeterApp().mainloop()
