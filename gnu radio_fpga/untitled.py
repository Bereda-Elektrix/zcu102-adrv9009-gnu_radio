#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: Not titled yet
# GNU Radio version: 3.10.12.0

from PyQt5 import Qt
from gnuradio import qtgui
from PyQt5 import Qt
import sip
from gnuradio import fosphor
from gnuradio.fft import window
from PyQt5 import QtCore
from PyQt5.QtCore import QObject, pyqtSlot
from gnuradio import analog
from gnuradio import blocks
from gnuradio import gr
from gnuradio.filter import firdes
import sys
import signal
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
from gnuradio import iio
import threading



class untitled(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "Not titled yet", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("Not titled yet")
        qtgui.util.check_set_qss()
        try:
            self.setWindowIcon(Qt.QIcon.fromTheme('gnuradio-grc'))
        except BaseException as exc:
            print(f"Qt GUI: Could not set Icon: {str(exc)}", file=sys.stderr)
        self.top_scroll_layout = Qt.QVBoxLayout()
        self.setLayout(self.top_scroll_layout)
        self.top_scroll = Qt.QScrollArea()
        self.top_scroll.setFrameStyle(Qt.QFrame.NoFrame)
        self.top_scroll_layout.addWidget(self.top_scroll)
        self.top_scroll.setWidgetResizable(True)
        self.top_widget = Qt.QWidget()
        self.top_scroll.setWidget(self.top_widget)
        self.top_layout = Qt.QVBoxLayout(self.top_widget)
        self.top_grid_layout = Qt.QGridLayout()
        self.top_layout.addLayout(self.top_grid_layout)

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "untitled")

        try:
            geometry = self.settings.value("geometry")
            if geometry:
                self.restoreGeometry(geometry)
        except BaseException as exc:
            print(f"Qt GUI: Could not restore geometry: {str(exc)}", file=sys.stderr)
        self.flowgraph_started = threading.Event()

        ##################################################
        # Variables
        ##################################################
        self.variable_0 = variable_0 = 0
        self.tx_amp = tx_amp = 0
        self.tone_freq = tone_freq = 3e6
        self.samp_rate = samp_rate = 245.76e6

        ##################################################
        # Blocks
        ##################################################

        # Create the options list
        self._tx_amp_options = [0, 1]
        # Create the labels list
        self._tx_amp_labels = ['OFF', 'ON']
        # Create the combo box
        # Create the radio buttons
        self._tx_amp_group_box = Qt.QGroupBox("Nadajnik TX" + ": ")
        self._tx_amp_box = Qt.QVBoxLayout()
        class variable_chooser_button_group(Qt.QButtonGroup):
            def __init__(self, parent=None):
                Qt.QButtonGroup.__init__(self, parent)
            @pyqtSlot(int)
            def updateButtonChecked(self, button_id):
                self.button(button_id).setChecked(True)
        self._tx_amp_button_group = variable_chooser_button_group()
        self._tx_amp_group_box.setLayout(self._tx_amp_box)
        for i, _label in enumerate(self._tx_amp_labels):
            radio_button = Qt.QRadioButton(_label)
            self._tx_amp_box.addWidget(radio_button)
            self._tx_amp_button_group.addButton(radio_button, i)
        self._tx_amp_callback = lambda i: Qt.QMetaObject.invokeMethod(self._tx_amp_button_group, "updateButtonChecked", Qt.Q_ARG("int", self._tx_amp_options.index(i)))
        self._tx_amp_callback(self.tx_amp)
        self._tx_amp_button_group.buttonClicked[int].connect(
            lambda i: self.set_tx_amp(self._tx_amp_options[i]))
        self.top_layout.addWidget(self._tx_amp_group_box)
        self._tone_freq_range = qtgui.Range(1e6, 10e6, 1e6, 3e6, 200)
        self._tone_freq_win = qtgui.RangeWidget(self._tone_freq_range, self.set_tone_freq, "Częstotliwość tonu TX", "counter_slider", float, QtCore.Qt.Horizontal)
        self.top_layout.addWidget(self._tone_freq_win)
        self.qtgui_sink_x_0 = qtgui.sink_c(
            1024, #fftsize
            window.WIN_HAMMING, #wintype
            2.4e9, #fc
            samp_rate, #bw
            "", #name
            False, #plotfreq
            True, #plotwaterfall
            True, #plottime
            True, #plotconst
            None # parent
        )
        self.qtgui_sink_x_0.set_update_time(1.0/10)
        self._qtgui_sink_x_0_win = sip.wrapinstance(self.qtgui_sink_x_0.qwidget(), Qt.QWidget)

        self.qtgui_sink_x_0.enable_rf_freq(False)

        self.top_layout.addWidget(self._qtgui_sink_x_0_win)
        self.qtgui_number_sink_1 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_1.set_update_time(0.10)
        self.qtgui_number_sink_1.set_title("")

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_1.set_min(i, -10)
            self.qtgui_number_sink_1.set_max(i, 110)
            self.qtgui_number_sink_1.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_1.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_1.set_label(i, labels[i])
            self.qtgui_number_sink_1.set_unit(i, units[i])
            self.qtgui_number_sink_1.set_factor(i, factor[i])

        self.qtgui_number_sink_1.enable_autoscale(True)
        self._qtgui_number_sink_1_win = sip.wrapinstance(self.qtgui_number_sink_1.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._qtgui_number_sink_1_win)
        self.qtgui_number_sink_0 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_NONE,
            1,
            None # parent
        )
        self.qtgui_number_sink_0.set_update_time(0.10)
        self.qtgui_number_sink_0.set_title("")

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_0.set_min(i, -60)
            self.qtgui_number_sink_0.set_max(i, 60)
            self.qtgui_number_sink_0.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_0.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_0.set_label(i, labels[i])
            self.qtgui_number_sink_0.set_unit(i, units[i])
            self.qtgui_number_sink_0.set_factor(i, factor[i])

        self.qtgui_number_sink_0.enable_autoscale(True)
        self._qtgui_number_sink_0_win = sip.wrapinstance(self.qtgui_number_sink_0.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._qtgui_number_sink_0_win)
        self.iio_device_source_0_0 = iio.device_source('ip:169.254.59.68', 'axi-adrv9009-rx-hpc', ["voltage0_i", "voltage0_q"], 'adrv9009-phy', [], 32768, 1 - 1)
        self.iio_device_source_0_0.set_len_tag_key('packet_len')
        self.iio_device_sink_0 = iio.device_sink('ip:169.254.59.68', 'axi-adrv9009-tx-hpc', ["voltage2", "voltage3"], 'adrv9009-phy', [], 32768, 1 - 1, True)
        self.iio_device_sink_0.set_len_tag_key('')
        self.fosphor_qt_sink_c_1 = fosphor.qt_sink_c()
        self.fosphor_qt_sink_c_1.set_fft_window(window.WIN_BLACKMAN_hARRIS)
        self.fosphor_qt_sink_c_1.set_frequency_range(0, samp_rate)
        self._fosphor_qt_sink_c_1_win = sip.wrapinstance(self.fosphor_qt_sink_c_1.qwidget(), Qt.QWidget)
        self.top_layout.addWidget(self._fosphor_qt_sink_c_1_win)
        self.blocks_stream_to_vector_1 = blocks.stream_to_vector(gr.sizeof_gr_complex*1, 1024)
        self.blocks_short_to_float_4 = blocks.short_to_float(1, (4096*4))
        self.blocks_short_to_float_3 = blocks.short_to_float(1, (4096*4))
        self.blocks_short_to_float_2 = blocks.short_to_float(1, 1)
        self.blocks_null_sink_1 = blocks.null_sink(gr.sizeof_short*1)
        self.blocks_nlog10_ff_0 = blocks.nlog10_ff(10, 1, 0)
        self.blocks_float_to_short_1 = blocks.float_to_short(1, 4095)
        self.blocks_float_to_short_0 = blocks.float_to_short(1, 4095)
        self.blocks_float_to_complex_0 = blocks.float_to_complex(1)
        self.blocks_complex_to_mag_squared_1 = blocks.complex_to_mag_squared(1)
        self.blocks_complex_to_mag_squared_0 = blocks.complex_to_mag_squared(1024)
        self.blocks_argmax_xx_0 = blocks.argmax_fs(1024)
        self.analog_sig_source_x_0_0 = analog.sig_source_f(samp_rate, analog.GR_SIN_WAVE, tone_freq, tx_amp, 0, 0)
        self.analog_sig_source_x_0 = analog.sig_source_f(samp_rate, analog.GR_COS_WAVE, tone_freq, tx_amp, 0, 0)


        ##################################################
        # Connections
        ##################################################
        self.connect((self.analog_sig_source_x_0, 0), (self.blocks_float_to_short_0, 0))
        self.connect((self.analog_sig_source_x_0_0, 0), (self.blocks_float_to_short_1, 0))
        self.connect((self.blocks_argmax_xx_0, 1), (self.blocks_null_sink_1, 0))
        self.connect((self.blocks_argmax_xx_0, 0), (self.blocks_short_to_float_2, 0))
        self.connect((self.blocks_complex_to_mag_squared_0, 0), (self.blocks_argmax_xx_0, 0))
        self.connect((self.blocks_complex_to_mag_squared_1, 0), (self.blocks_nlog10_ff_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_complex_to_mag_squared_1, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_stream_to_vector_1, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.fosphor_qt_sink_c_1, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_sink_x_0, 0))
        self.connect((self.blocks_float_to_short_0, 0), (self.iio_device_sink_0, 0))
        self.connect((self.blocks_float_to_short_1, 0), (self.iio_device_sink_0, 1))
        self.connect((self.blocks_nlog10_ff_0, 0), (self.qtgui_number_sink_1, 0))
        self.connect((self.blocks_short_to_float_2, 0), (self.qtgui_number_sink_0, 0))
        self.connect((self.blocks_short_to_float_3, 0), (self.blocks_float_to_complex_0, 0))
        self.connect((self.blocks_short_to_float_4, 0), (self.blocks_float_to_complex_0, 1))
        self.connect((self.blocks_stream_to_vector_1, 0), (self.blocks_complex_to_mag_squared_0, 0))
        self.connect((self.iio_device_source_0_0, 0), (self.blocks_short_to_float_3, 0))
        self.connect((self.iio_device_source_0_0, 1), (self.blocks_short_to_float_4, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "untitled")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_variable_0(self):
        return self.variable_0

    def set_variable_0(self, variable_0):
        self.variable_0 = variable_0

    def get_tx_amp(self):
        return self.tx_amp

    def set_tx_amp(self, tx_amp):
        self.tx_amp = tx_amp
        self._tx_amp_callback(self.tx_amp)
        self.analog_sig_source_x_0.set_amplitude(self.tx_amp)
        self.analog_sig_source_x_0_0.set_amplitude(self.tx_amp)

    def get_tone_freq(self):
        return self.tone_freq

    def set_tone_freq(self, tone_freq):
        self.tone_freq = tone_freq
        self.analog_sig_source_x_0.set_frequency(self.tone_freq)
        self.analog_sig_source_x_0_0.set_frequency(self.tone_freq)

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.analog_sig_source_x_0.set_sampling_freq(self.samp_rate)
        self.analog_sig_source_x_0_0.set_sampling_freq(self.samp_rate)
        self.fosphor_qt_sink_c_1.set_frequency_range(0, self.samp_rate)
        self.qtgui_sink_x_0.set_frequency_range(2.4e9, self.samp_rate)




def main(top_block_cls=untitled, options=None):

    qapp = Qt.QApplication(sys.argv)

    tb = top_block_cls()

    tb.start()
    tb.flowgraph_started.set()

    tb.show()

    def sig_handler(sig=None, frame=None):
        tb.stop()
        tb.wait()

        Qt.QApplication.quit()

    signal.signal(signal.SIGINT, sig_handler)
    signal.signal(signal.SIGTERM, sig_handler)

    timer = Qt.QTimer()
    timer.start(500)
    timer.timeout.connect(lambda: None)

    qapp.exec_()

if __name__ == '__main__':
    main()
