# ZCU102 + ADRV9009: GNU Radio and Python receivers

GNU Radio flowgraphs, Python tools and Jupyter notebooks for the Analog Devices ADRV9009 transceiver on a Xilinx ZCU102 board. The board samples at 245.76 MS/s. The PC reads blocks of I/Q samples over Ethernet through libiio and does the analysis.

The project covers a two-channel spectrum and measurement dashboard, a 1–6 GHz sweeping receiver, an FM radio receiver, and phase, delay and Doppler measurements between RX1 and RX2.

## How it works

```mermaid
flowchart LR
  A[Antenna or<br/>signal source] --> R[ADRV9009<br/>RX1, RX2]
  R --> Z[ZCU102<br/>Linux + IIO]
  Z -->|Ethernet, libiio| G[GNU Radio<br/>flowgraphs]
  Z -->|Ethernet, pyadi-iio| P[Python scripts<br/>and notebooks]
```

## Flowgraphs

All flowgraphs are in [`gnu radio_fpga/`](gnu%20radio_fpga) and were made in GNU Radio 3.10.12.

| Flowgraph | Generated script | What it does |
|---|---|---|
| `adrrv9009_source.grc` | `project.py` | Measurement dashboard for RX1 and RX2 |
| `przemiatacz.grc` | `przemiatacz.py` | Sweeping receiver: retunes the LO and joins the spectra into one plot |
| `radio.grc` | `radio.py` | FM receiver with audio output and a display of the strongest station |
| `nadajiodbierz.grc` | `untitled.py` | Transmits a test tone and shows the received spectrum |
| `project.grc` | `project.py` | Early minimal version of the dashboard. Generating it overwrites `project.py` |

### Measurement dashboard

- Spectrum, waterfall, time, amplitude and phase views, and RX1 against RX2
- Side-by-side comparison of FFT sizes (1024, 4096, 8192) and window functions
- Peak frequency, frequency offset, signal and channel power, noise floor and SNR
- Phase difference between RX1 and RX2
- 99% occupied bandwidth, calculated in an embedded Python block after subtracting the noise floor

SNR compares a 1 MHz channel at `signal_freq` (LO + 10 MHz) with one at `noise_freq` (LO + 15 MHz). Set both to match your signal.

### Sweeping receiver

The LO moves from 1.02 to 5.98 GHz in 40 MHz steps, one step every 200 ms, so a full pass takes about 25 seconds. After each step, an embedded Python block discards the first 10 FFT frames while the LO settles, averages the next 20 and adds the result to the full-range spectrum.

## Python tools and notebooks

These need no GNU Radio.

| File | What it does |
|---|---|
| `adrv9009_phase_delay_meter.py` | Live window with amplitude, phase and delay differences between RX1 and RX2, coherence, SNR and a quality rating. Includes calibration |
| `1.py` | Live micro-Doppler display: RX1 is the reference channel, RX2 the observation channel |
| `notebooki/01_ADRV9009_analizator_RX1_RX2_python.ipynb` | RX1/RX2 analyser: spectrum, waterfall, constellation, phase and a table of results |
| `02_ADRV9009_odbiornik_FM_python.ipynb` | FM receiver: channel selection, demodulation, audio playback and WAV export |
| `03_ADRV9009_przemiatacz_python.ipynb` | Frequency sweep with a joined spectrum, peak list and export to NPZ and CSV |
| `ADRV9009_DOA_Live_Tracker.ipynb` | Direction of arrival from the phase difference between two antennas 6 cm apart |

The remaining scripts are short examples: reading samples, plotting an FFT, configuring the DDS and showing the effect of decimation without a filter.

## Running it

**You need**

- A ZCU102 with an ADRV9009 board, running Linux with the IIO drivers and connected over Ethernet
- For the flowgraphs: GNU Radio 3.10 with gr-iio and gr-fosphor, for example from [radioconda](https://github.com/ryanvolz/radioconda)
- For the Python tools:

```
pip install pyadi-iio numpy scipy matplotlib pandas jupyter
```

`radio.grc` also needs `pyadi-iio` in the Python environment that GNU Radio uses.

**Steps**

1. Set the board address. Most files use `ip:169.254.59.68`; the direction-of-arrival notebook uses `ip:192.168.1.10`.
2. Set the LO before starting the dashboard:

   ```python
   import adi
   sdr = adi.adrv9009(uri="ip:169.254.59.68")
   sdr.trx_lo = 2_400_000_000
   ```

   The dashboard does not tune the radio. Its `lo_freq_mhz` variable is used only to calculate the displayed frequency, so it must match the real LO. The sweeping receiver, the FM receiver and the direction-of-arrival notebook tune the LO themselves.
3. Open a flowgraph in GNU Radio Companion and run it, or start the generated script with Python.

Run one program at a time, because they share the same receive buffers. The interface and comments are mostly in Polish.

> **Transmitting:** `nadajiodbierz.grc`, `test.py`, `dds.py` and parts of `zagłuszanie.ipynb` turn on the transmitter. Connect TX to RX with a cable and a suitable attenuator, or work in a shielded enclosure. Do not transmit over the air without a licence for that band. The transmit tests in this repository were carried out inside a Faraday cage.

## Limitations

- Power levels are relative, not in dBm. Absolute values need a calibrated signal path
- Phase and delay results include the difference between the two cables and receivers until you calibrate it out
- In the FM flowgraph, the listening channel is fixed at 13 MHz below the LO. The strongest-station display does not retune it
- `test-szum.py` and `pomiaryy.m` are unfinished and do not run
- `gnu radio_fpga/adrrv9009_source.py` is a flowgraph saved with the wrong extension. Use the `.grc` file instead
