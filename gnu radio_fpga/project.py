#!/usr/bin/env python3
# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# GNU Radio Python Flow Graph
# Title: tor pomiarowy
# GNU Radio version: 3.10.12.0

from PyQt5 import Qt
from gnuradio import qtgui
from PyQt5 import Qt
import sip
from gnuradio import fosphor
from gnuradio.fft import window
from gnuradio import analog
import math
from gnuradio import blocks
from gnuradio import fft
from gnuradio import filter
from gnuradio.filter import firdes
from gnuradio import gr
import sys
import signal
from argparse import ArgumentParser
from gnuradio.eng_arg import eng_float, intx
from gnuradio import eng_notation
from gnuradio import iio
import project_epy_block_0 as epy_block_0  # embedded python block
import project_epy_block_1 as epy_block_1  # embedded python block
import threading



class project(gr.top_block, Qt.QWidget):

    def __init__(self):
        gr.top_block.__init__(self, "tor pomiarowy", catch_exceptions=True)
        Qt.QWidget.__init__(self)
        self.setWindowTitle("tor pomiarowy")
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

        self.settings = Qt.QSettings("gnuradio/flowgraphs", "project")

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
        self.samp_rate = samp_rate = 245.76e6
        self.decimation = decimation = 128
        self.transition_bw = transition_bw = 500e3
        self.snr_rate = snr_rate = samp_rate/decimation
        self.signal_freq = signal_freq = 10e6
        self.noise_freq = noise_freq = 15e6
        self.lo_freq_mhz = lo_freq_mhz = 2400
        self.fft_size = fft_size = 1024
        self.channel_bw = channel_bw = 1e6

        ##################################################
        # Blocks
        ##################################################

        self.qtgui_tab_widget_0 = Qt.QTabWidget()
        self.qtgui_tab_widget_0_widget_0 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_0 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_0)
        self.qtgui_tab_widget_0_grid_layout_0 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_0.addLayout(self.qtgui_tab_widget_0_grid_layout_0)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_0, 'Dashboard')
        self.qtgui_tab_widget_0_widget_1 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_1 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_1)
        self.qtgui_tab_widget_0_grid_layout_1 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_1.addLayout(self.qtgui_tab_widget_0_grid_layout_1)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_1, 'Spectrum Analysis')
        self.qtgui_tab_widget_0_widget_2 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_2 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_2)
        self.qtgui_tab_widget_0_grid_layout_2 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_2.addLayout(self.qtgui_tab_widget_0_grid_layout_2)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_2, 'Spectrum Window Analysis')
        self.qtgui_tab_widget_0_widget_3 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_3 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_3)
        self.qtgui_tab_widget_0_grid_layout_3 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_3.addLayout(self.qtgui_tab_widget_0_grid_layout_3)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_3, 'Waterfall')
        self.qtgui_tab_widget_0_widget_4 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_4 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_4)
        self.qtgui_tab_widget_0_grid_layout_4 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_4.addLayout(self.qtgui_tab_widget_0_grid_layout_4)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_4, 'Time')
        self.qtgui_tab_widget_0_widget_5 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_5 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_5)
        self.qtgui_tab_widget_0_grid_layout_5 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_5.addLayout(self.qtgui_tab_widget_0_grid_layout_5)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_5, '')
        self.qtgui_tab_widget_0_widget_6 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_6 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_6)
        self.qtgui_tab_widget_0_grid_layout_6 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_6.addLayout(self.qtgui_tab_widget_0_grid_layout_6)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_6, 'Amplitude & Phase')
        self.qtgui_tab_widget_0_widget_7 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_7 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_7)
        self.qtgui_tab_widget_0_grid_layout_7 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_7.addLayout(self.qtgui_tab_widget_0_grid_layout_7)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_7, 'Measurements')
        self.qtgui_tab_widget_0_widget_8 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_8 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_8)
        self.qtgui_tab_widget_0_grid_layout_8 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_8.addLayout(self.qtgui_tab_widget_0_grid_layout_8)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_8, 'RX Comparison')
        self.qtgui_tab_widget_0_widget_9 = Qt.QWidget()
        self.qtgui_tab_widget_0_layout_9 = Qt.QBoxLayout(Qt.QBoxLayout.TopToBottom, self.qtgui_tab_widget_0_widget_9)
        self.qtgui_tab_widget_0_grid_layout_9 = Qt.QGridLayout()
        self.qtgui_tab_widget_0_layout_9.addLayout(self.qtgui_tab_widget_0_grid_layout_9)
        self.qtgui_tab_widget_0.addTab(self.qtgui_tab_widget_0_widget_9, 'Phase properties')
        self.top_layout.addWidget(self.qtgui_tab_widget_0)
        self.qtgui_waterfall_sink_x_0 = qtgui.waterfall_sink_c(
            1024, #size
            window.WIN_HANN, #wintype
            0, #fc
            samp_rate, #bw
            'Waterfall', #name
            1, #number of inputs
            None # parent
        )
        self.qtgui_waterfall_sink_x_0.set_update_time(0.10)
        self.qtgui_waterfall_sink_x_0.enable_grid(False)
        self.qtgui_waterfall_sink_x_0.enable_axis_labels(True)



        labels = ['', '', '', '', '',
                  '', '', '', '', '']
        colors = [0, 0, 0, 0, 0,
                  0, 0, 0, 0, 0]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
                  1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_waterfall_sink_x_0.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_waterfall_sink_x_0.set_line_label(i, labels[i])
            self.qtgui_waterfall_sink_x_0.set_color_map(i, colors[i])
            self.qtgui_waterfall_sink_x_0.set_line_alpha(i, alphas[i])

        self.qtgui_waterfall_sink_x_0.set_intensity_range(-140, 10)

        self._qtgui_waterfall_sink_x_0_win = sip.wrapinstance(self.qtgui_waterfall_sink_x_0.qwidget(), Qt.QWidget)

        self.qtgui_tab_widget_0_layout_3.addWidget(self._qtgui_waterfall_sink_x_0_win)
        self.qtgui_time_sink_x_3 = qtgui.time_sink_f(
            4096, #size
            samp_rate, #samp_rate
            'SNR over Time', #name
            1, #number of inputs
            None # parent
        )
        self.qtgui_time_sink_x_3.set_update_time(0.10)
        self.qtgui_time_sink_x_3.set_y_axis(-10, 60)

        self.qtgui_time_sink_x_3.set_y_label('Amplitude', "")

        self.qtgui_time_sink_x_3.enable_tags(False)
        self.qtgui_time_sink_x_3.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.qtgui_time_sink_x_3.enable_autoscale(True)
        self.qtgui_time_sink_x_3.enable_grid(False)
        self.qtgui_time_sink_x_3.enable_axis_labels(True)
        self.qtgui_time_sink_x_3.enable_control_panel(False)
        self.qtgui_time_sink_x_3.enable_stem_plot(False)


        labels = ['Signal 1', 'Signal 2', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_time_sink_x_3.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_time_sink_x_3.set_line_label(i, labels[i])
            self.qtgui_time_sink_x_3.set_line_width(i, widths[i])
            self.qtgui_time_sink_x_3.set_line_color(i, colors[i])
            self.qtgui_time_sink_x_3.set_line_style(i, styles[i])
            self.qtgui_time_sink_x_3.set_line_marker(i, markers[i])
            self.qtgui_time_sink_x_3.set_line_alpha(i, alphas[i])

        self._qtgui_time_sink_x_3_win = sip.wrapinstance(self.qtgui_time_sink_x_3.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_7.addWidget(self._qtgui_time_sink_x_3_win, 0, 0, 4, 4)
        for r in range(0, 4):
            self.qtgui_tab_widget_0_grid_layout_7.setRowStretch(r, 1)
        for c in range(0, 4):
            self.qtgui_tab_widget_0_grid_layout_7.setColumnStretch(c, 1)
        self.qtgui_time_sink_x_2 = qtgui.time_sink_f(
            1024, #size
            samp_rate, #samp_rate
            'Amplitude', #name
            1, #number of inputs
            None # parent
        )
        self.qtgui_time_sink_x_2.set_update_time(0.10)
        self.qtgui_time_sink_x_2.set_y_axis(-1, 1)

        self.qtgui_time_sink_x_2.set_y_label('Amplitude', "")

        self.qtgui_time_sink_x_2.enable_tags(True)
        self.qtgui_time_sink_x_2.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.qtgui_time_sink_x_2.enable_autoscale(True)
        self.qtgui_time_sink_x_2.enable_grid(False)
        self.qtgui_time_sink_x_2.enable_axis_labels(True)
        self.qtgui_time_sink_x_2.enable_control_panel(False)
        self.qtgui_time_sink_x_2.enable_stem_plot(False)


        labels = ['Signal 1', 'Signal 2', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_time_sink_x_2.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_time_sink_x_2.set_line_label(i, labels[i])
            self.qtgui_time_sink_x_2.set_line_width(i, widths[i])
            self.qtgui_time_sink_x_2.set_line_color(i, colors[i])
            self.qtgui_time_sink_x_2.set_line_style(i, styles[i])
            self.qtgui_time_sink_x_2.set_line_marker(i, markers[i])
            self.qtgui_time_sink_x_2.set_line_alpha(i, alphas[i])

        self._qtgui_time_sink_x_2_win = sip.wrapinstance(self.qtgui_time_sink_x_2.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_6.addWidget(self._qtgui_time_sink_x_2_win, 0, 0, 1, 1)
        for r in range(0, 1):
            self.qtgui_tab_widget_0_grid_layout_6.setRowStretch(r, 1)
        for c in range(0, 1):
            self.qtgui_tab_widget_0_grid_layout_6.setColumnStretch(c, 1)
        self.qtgui_time_sink_x_1 = qtgui.time_sink_f(
            128, #size
            samp_rate, #samp_rate
            'Phase', #name
            1, #number of inputs
            None # parent
        )
        self.qtgui_time_sink_x_1.set_update_time(0.10)
        self.qtgui_time_sink_x_1.set_y_axis(-3.2, 3.2)

        self.qtgui_time_sink_x_1.set_y_label('Phase', "")

        self.qtgui_time_sink_x_1.enable_tags(True)
        self.qtgui_time_sink_x_1.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.qtgui_time_sink_x_1.enable_autoscale(False)
        self.qtgui_time_sink_x_1.enable_grid(False)
        self.qtgui_time_sink_x_1.enable_axis_labels(True)
        self.qtgui_time_sink_x_1.enable_control_panel(False)
        self.qtgui_time_sink_x_1.enable_stem_plot(False)


        labels = ['Signal 1', 'Signal 2', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_time_sink_x_1.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_time_sink_x_1.set_line_label(i, labels[i])
            self.qtgui_time_sink_x_1.set_line_width(i, widths[i])
            self.qtgui_time_sink_x_1.set_line_color(i, colors[i])
            self.qtgui_time_sink_x_1.set_line_style(i, styles[i])
            self.qtgui_time_sink_x_1.set_line_marker(i, markers[i])
            self.qtgui_time_sink_x_1.set_line_alpha(i, alphas[i])

        self._qtgui_time_sink_x_1_win = sip.wrapinstance(self.qtgui_time_sink_x_1.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_6.addWidget(self._qtgui_time_sink_x_1_win, 0, 1, 1, 1)
        for r in range(0, 1):
            self.qtgui_tab_widget_0_grid_layout_6.setRowStretch(r, 1)
        for c in range(1, 2):
            self.qtgui_tab_widget_0_grid_layout_6.setColumnStretch(c, 1)
        self.qtgui_time_sink_x_0 = qtgui.time_sink_c(
            1024, #size
            samp_rate, #samp_rate
            'Time', #name
            1, #number of inputs
            None # parent
        )
        self.qtgui_time_sink_x_0.set_update_time(0.10)
        self.qtgui_time_sink_x_0.set_y_axis(-1, 1)

        self.qtgui_time_sink_x_0.set_y_label('Amplitude', "")

        self.qtgui_time_sink_x_0.enable_tags(True)
        self.qtgui_time_sink_x_0.set_trigger_mode(qtgui.TRIG_MODE_FREE, qtgui.TRIG_SLOPE_POS, 0.0, 0, 0, "")
        self.qtgui_time_sink_x_0.enable_autoscale(True)
        self.qtgui_time_sink_x_0.enable_grid(False)
        self.qtgui_time_sink_x_0.enable_axis_labels(True)
        self.qtgui_time_sink_x_0.enable_control_panel(False)
        self.qtgui_time_sink_x_0.enable_stem_plot(False)


        labels = ['Signal 1', 'Signal 2', 'Signal 3', 'Signal 4', 'Signal 5',
            'Signal 6', 'Signal 7', 'Signal 8', 'Signal 9', 'Signal 10']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ['blue', 'red', 'green', 'black', 'cyan',
            'magenta', 'yellow', 'dark red', 'dark green', 'dark blue']
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]
        styles = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        markers = [-1, -1, -1, -1, -1,
            -1, -1, -1, -1, -1]


        for i in range(2):
            if len(labels[i]) == 0:
                if (i % 2 == 0):
                    self.qtgui_time_sink_x_0.set_line_label(i, "Re{{Data {0}}}".format(i/2))
                else:
                    self.qtgui_time_sink_x_0.set_line_label(i, "Im{{Data {0}}}".format(i/2))
            else:
                self.qtgui_time_sink_x_0.set_line_label(i, labels[i])
            self.qtgui_time_sink_x_0.set_line_width(i, widths[i])
            self.qtgui_time_sink_x_0.set_line_color(i, colors[i])
            self.qtgui_time_sink_x_0.set_line_style(i, styles[i])
            self.qtgui_time_sink_x_0.set_line_marker(i, markers[i])
            self.qtgui_time_sink_x_0.set_line_alpha(i, alphas[i])

        self._qtgui_time_sink_x_0_win = sip.wrapinstance(self.qtgui_time_sink_x_0.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_layout_4.addWidget(self._qtgui_time_sink_x_0_win)
        self.qtgui_number_sink_9 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_9.set_update_time(0.10)
        self.qtgui_number_sink_9.set_title('Channel Power (dB)')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_9.set_min(i, -120)
            self.qtgui_number_sink_9.set_max(i, 20)
            self.qtgui_number_sink_9.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_9.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_9.set_label(i, labels[i])
            self.qtgui_number_sink_9.set_unit(i, units[i])
            self.qtgui_number_sink_9.set_factor(i, factor[i])

        self.qtgui_number_sink_9.enable_autoscale(False)
        self._qtgui_number_sink_9_win = sip.wrapinstance(self.qtgui_number_sink_9.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_9_win, 0, 9, 1, 1)
        for r in range(0, 1):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(9, 10):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_number_sink_8 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_8.set_update_time(0.10)
        self.qtgui_number_sink_8.set_title('Occupied BW (MHz)')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_8.set_min(i, 0)
            self.qtgui_number_sink_8.set_max(i, 20)
            self.qtgui_number_sink_8.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_8.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_8.set_label(i, labels[i])
            self.qtgui_number_sink_8.set_unit(i, units[i])
            self.qtgui_number_sink_8.set_factor(i, factor[i])

        self.qtgui_number_sink_8.enable_autoscale(False)
        self._qtgui_number_sink_8_win = sip.wrapinstance(self.qtgui_number_sink_8.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_8_win, 4, 8, 2, 4)
        for r in range(4, 6):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(8, 12):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_number_sink_7 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_7.set_update_time(0.10)
        self.qtgui_number_sink_7.set_title('Noise Floor (dB)')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_7.set_min(i, -100)
            self.qtgui_number_sink_7.set_max(i, 100)
            self.qtgui_number_sink_7.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_7.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_7.set_label(i, labels[i])
            self.qtgui_number_sink_7.set_unit(i, units[i])
            self.qtgui_number_sink_7.set_factor(i, factor[i])

        self.qtgui_number_sink_7.enable_autoscale(False)
        self._qtgui_number_sink_7_win = sip.wrapinstance(self.qtgui_number_sink_7.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_layout_0.addWidget(self._qtgui_number_sink_7_win)
        self.qtgui_number_sink_6 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_6.set_update_time(0.10)
        self.qtgui_number_sink_6.set_title('Phase Difference [deg]')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_6.set_min(i, -20)
            self.qtgui_number_sink_6.set_max(i, 20)
            self.qtgui_number_sink_6.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_6.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_6.set_label(i, labels[i])
            self.qtgui_number_sink_6.set_unit(i, units[i])
            self.qtgui_number_sink_6.set_factor(i, factor[i])

        self.qtgui_number_sink_6.enable_autoscale(False)
        self._qtgui_number_sink_6_win = sip.wrapinstance(self.qtgui_number_sink_6.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_layout_8.addWidget(self._qtgui_number_sink_6_win)
        self.qtgui_number_sink_5 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_NONE,
            1,
            None # parent
        )
        self.qtgui_number_sink_5.set_update_time(0.10)
        self.qtgui_number_sink_5.set_title('Tuning Error')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_5.set_min(i, -10)
            self.qtgui_number_sink_5.set_max(i, 10)
            self.qtgui_number_sink_5.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_5.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_5.set_label(i, labels[i])
            self.qtgui_number_sink_5.set_unit(i, units[i])
            self.qtgui_number_sink_5.set_factor(i, factor[i])

        self.qtgui_number_sink_5.enable_autoscale(False)
        self._qtgui_number_sink_5_win = sip.wrapinstance(self.qtgui_number_sink_5.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_5_win, 2, 8, 2, 4)
        for r in range(2, 4):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(8, 12):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_number_sink_4 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_4.set_update_time(0.10)
        self.qtgui_number_sink_4.set_title('SNR (dB)')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_4.set_min(i, 0)
            self.qtgui_number_sink_4.set_max(i, 60)
            self.qtgui_number_sink_4.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_4.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_4.set_label(i, labels[i])
            self.qtgui_number_sink_4.set_unit(i, units[i])
            self.qtgui_number_sink_4.set_factor(i, factor[i])

        self.qtgui_number_sink_4.enable_autoscale(False)
        self._qtgui_number_sink_4_win = sip.wrapinstance(self.qtgui_number_sink_4.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_4_win, 0, 4, 2, 2)
        for r in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(4, 6):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_number_sink_3 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_NONE,
            1,
            None # parent
        )
        self.qtgui_number_sink_3.set_update_time(0.10)
        self.qtgui_number_sink_3.set_title('DETECTED RF')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_3.set_min(i, 75)
            self.qtgui_number_sink_3.set_max(i, 6000)
            self.qtgui_number_sink_3.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_3.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_3.set_label(i, labels[i])
            self.qtgui_number_sink_3.set_unit(i, units[i])
            self.qtgui_number_sink_3.set_factor(i, factor[i])

        self.qtgui_number_sink_3.enable_autoscale(False)
        self._qtgui_number_sink_3_win = sip.wrapinstance(self.qtgui_number_sink_3.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_3_win, 2, 2, 1, 4)
        for r in range(2, 3):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(2, 6):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_number_sink_2 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_HORIZ,
            1,
            None # parent
        )
        self.qtgui_number_sink_2.set_update_time(0.10)
        self.qtgui_number_sink_2.set_title('Signal Power (dB)')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_2.set_min(i, -50)
            self.qtgui_number_sink_2.set_max(i, 80)
            self.qtgui_number_sink_2.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_2.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_2.set_label(i, labels[i])
            self.qtgui_number_sink_2.set_unit(i, units[i])
            self.qtgui_number_sink_2.set_factor(i, factor[i])

        self.qtgui_number_sink_2.enable_autoscale(False)
        self._qtgui_number_sink_2_win = sip.wrapinstance(self.qtgui_number_sink_2.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_2_win, 0, 2, 2, 2)
        for r in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(2, 4):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_number_sink_1 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_NONE,
            1,
            None # parent
        )
        self.qtgui_number_sink_1.set_update_time(0.10)
        self.qtgui_number_sink_1.set_title('Frequency Offset (MHz)')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_1.set_min(i, -122.88)
            self.qtgui_number_sink_1.set_max(i, 122.88)
            self.qtgui_number_sink_1.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_1.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_1.set_label(i, labels[i])
            self.qtgui_number_sink_1.set_unit(i, units[i])
            self.qtgui_number_sink_1.set_factor(i, factor[i])

        self.qtgui_number_sink_1.enable_autoscale(False)
        self._qtgui_number_sink_1_win = sip.wrapinstance(self.qtgui_number_sink_1.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_1_win, 0, 6, 2, 2)
        for r in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(6, 8):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_number_sink_0 = qtgui.number_sink(
            gr.sizeof_float,
            0,
            qtgui.NUM_GRAPH_NONE,
            1,
            None # parent
        )
        self.qtgui_number_sink_0.set_update_time(0.10)
        self.qtgui_number_sink_0.set_title('Peak Offset (MHz)')

        labels = ['', '', '', '', '',
            '', '', '', '', '']
        units = ['', '', '', '', '',
            '', '', '', '', '']
        colors = [("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"),
            ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black"), ("black", "black")]
        factor = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]

        for i in range(1):
            self.qtgui_number_sink_0.set_min(i, -122.88)
            self.qtgui_number_sink_0.set_max(i, 122.88)
            self.qtgui_number_sink_0.set_color(i, colors[i][0], colors[i][1])
            if len(labels[i]) == 0:
                self.qtgui_number_sink_0.set_label(i, "Data {0}".format(i))
            else:
                self.qtgui_number_sink_0.set_label(i, labels[i])
            self.qtgui_number_sink_0.set_unit(i, units[i])
            self.qtgui_number_sink_0.set_factor(i, factor[i])

        self.qtgui_number_sink_0.enable_autoscale(True)
        self._qtgui_number_sink_0_win = sip.wrapinstance(self.qtgui_number_sink_0.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_number_sink_0_win, 0, 0, 2, 2)
        for r in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_9 = qtgui.freq_sink_c(
            4096, #size
            window.WIN_BLACKMAN_hARRIS, #wintype
            0, #fc
            samp_rate, #bw
            'Blackman-harris Window | FFT 4096', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_9.set_update_time(0.10)
        self.qtgui_freq_sink_x_9.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_9.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_9.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_9.enable_autoscale(True)
        self.qtgui_freq_sink_x_9.enable_grid(False)
        self.qtgui_freq_sink_x_9.set_fft_average(0.2)
        self.qtgui_freq_sink_x_9.enable_axis_labels(True)
        self.qtgui_freq_sink_x_9.enable_control_panel(False)
        self.qtgui_freq_sink_x_9.set_fft_window_normalized(True)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_9.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_9.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_9.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_9.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_9.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_9_win = sip.wrapinstance(self.qtgui_freq_sink_x_9.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_2.addWidget(self._qtgui_freq_sink_x_9_win, 4, 0, 2, 4)
        for r in range(4, 6):
            self.qtgui_tab_widget_0_grid_layout_2.setRowStretch(r, 1)
        for c in range(0, 4):
            self.qtgui_tab_widget_0_grid_layout_2.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_8 = qtgui.freq_sink_c(
            4096, #size
            window.WIN_BLACKMAN, #wintype
            0, #fc
            samp_rate, #bw
            'Blackman Window | FFT 4096', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_8.set_update_time(0.10)
        self.qtgui_freq_sink_x_8.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_8.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_8.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_8.enable_autoscale(True)
        self.qtgui_freq_sink_x_8.enable_grid(True)
        self.qtgui_freq_sink_x_8.set_fft_average(0.2)
        self.qtgui_freq_sink_x_8.enable_axis_labels(True)
        self.qtgui_freq_sink_x_8.enable_control_panel(False)
        self.qtgui_freq_sink_x_8.set_fft_window_normalized(True)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_8.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_8.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_8.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_8.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_8.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_8_win = sip.wrapinstance(self.qtgui_freq_sink_x_8.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_2.addWidget(self._qtgui_freq_sink_x_8_win, 2, 4, 2, 4)
        for r in range(2, 4):
            self.qtgui_tab_widget_0_grid_layout_2.setRowStretch(r, 1)
        for c in range(4, 8):
            self.qtgui_tab_widget_0_grid_layout_2.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_7 = qtgui.freq_sink_c(
            4096, #size
            window.WIN_HAMMING, #wintype
            0, #fc
            samp_rate, #bw
            'Hamming Window | FFT 4096', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_7.set_update_time(0.10)
        self.qtgui_freq_sink_x_7.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_7.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_7.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_7.enable_autoscale(True)
        self.qtgui_freq_sink_x_7.enable_grid(True)
        self.qtgui_freq_sink_x_7.set_fft_average(0.2)
        self.qtgui_freq_sink_x_7.enable_axis_labels(True)
        self.qtgui_freq_sink_x_7.enable_control_panel(False)
        self.qtgui_freq_sink_x_7.set_fft_window_normalized(True)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_7.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_7.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_7.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_7.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_7.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_7_win = sip.wrapinstance(self.qtgui_freq_sink_x_7.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_2.addWidget(self._qtgui_freq_sink_x_7_win, 2, 0, 2, 4)
        for r in range(2, 4):
            self.qtgui_tab_widget_0_grid_layout_2.setRowStretch(r, 1)
        for c in range(0, 4):
            self.qtgui_tab_widget_0_grid_layout_2.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_6 = qtgui.freq_sink_c(
            4096, #size
            window.WIN_HANN, #wintype
            0, #fc
            samp_rate, #bw
            'Hann Window | FFT 4096', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_6.set_update_time(0.10)
        self.qtgui_freq_sink_x_6.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_6.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_6.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_6.enable_autoscale(True)
        self.qtgui_freq_sink_x_6.enable_grid(True)
        self.qtgui_freq_sink_x_6.set_fft_average(0.2)
        self.qtgui_freq_sink_x_6.enable_axis_labels(True)
        self.qtgui_freq_sink_x_6.enable_control_panel(False)
        self.qtgui_freq_sink_x_6.set_fft_window_normalized(True)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_6.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_6.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_6.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_6.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_6.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_6_win = sip.wrapinstance(self.qtgui_freq_sink_x_6.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_2.addWidget(self._qtgui_freq_sink_x_6_win, 0, 4, 2, 4)
        for r in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_2.setRowStretch(r, 1)
        for c in range(4, 8):
            self.qtgui_tab_widget_0_grid_layout_2.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_5 = qtgui.freq_sink_c(
            4096, #size
            window.WIN_RECTANGULAR, #wintype
            0, #fc
            samp_rate, #bw
            'Rectangular Window | FFT 4096', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_5.set_update_time(0.10)
        self.qtgui_freq_sink_x_5.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_5.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_5.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_5.enable_autoscale(True)
        self.qtgui_freq_sink_x_5.enable_grid(True)
        self.qtgui_freq_sink_x_5.set_fft_average(0.2)
        self.qtgui_freq_sink_x_5.enable_axis_labels(True)
        self.qtgui_freq_sink_x_5.enable_control_panel(False)
        self.qtgui_freq_sink_x_5.set_fft_window_normalized(True)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_5.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_5.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_5.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_5.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_5.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_5_win = sip.wrapinstance(self.qtgui_freq_sink_x_5.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_2.addWidget(self._qtgui_freq_sink_x_5_win, 0, 0, 2, 4)
        for r in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_2.setRowStretch(r, 1)
        for c in range(0, 4):
            self.qtgui_tab_widget_0_grid_layout_2.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_4 = qtgui.freq_sink_c(
            8192, #size
            window.WIN_HANN, #wintype
            0, #fc
            samp_rate, #bw
            'FFT 8192 | Frequency Resolution: 30 kHz/bin', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_4.set_update_time(0.10)
        self.qtgui_freq_sink_x_4.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_4.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_4.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_4.enable_autoscale(True)
        self.qtgui_freq_sink_x_4.enable_grid(True)
        self.qtgui_freq_sink_x_4.set_fft_average(0.1)
        self.qtgui_freq_sink_x_4.enable_axis_labels(True)
        self.qtgui_freq_sink_x_4.enable_control_panel(False)
        self.qtgui_freq_sink_x_4.set_fft_window_normalized(False)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_4.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_4.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_4.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_4.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_4.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_4_win = sip.wrapinstance(self.qtgui_freq_sink_x_4.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_1.addWidget(self._qtgui_freq_sink_x_4_win, 4, 0, 2, 8)
        for r in range(4, 6):
            self.qtgui_tab_widget_0_grid_layout_1.setRowStretch(r, 1)
        for c in range(0, 8):
            self.qtgui_tab_widget_0_grid_layout_1.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_3 = qtgui.freq_sink_c(
            1024, #size
            window.WIN_HANN, #wintype
            0, #fc
            samp_rate, #bw
            'FFT 1024 | Frequency Resolution: 240 kHz/bin', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_3.set_update_time(0.10)
        self.qtgui_freq_sink_x_3.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_3.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_3.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_3.enable_autoscale(True)
        self.qtgui_freq_sink_x_3.enable_grid(True)
        self.qtgui_freq_sink_x_3.set_fft_average(0.2)
        self.qtgui_freq_sink_x_3.enable_axis_labels(True)
        self.qtgui_freq_sink_x_3.enable_control_panel(False)
        self.qtgui_freq_sink_x_3.set_fft_window_normalized(False)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_3.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_3.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_3.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_3.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_3.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_3_win = sip.wrapinstance(self.qtgui_freq_sink_x_3.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_1.addWidget(self._qtgui_freq_sink_x_3_win, 0, 0, 2, 8)
        for r in range(0, 2):
            self.qtgui_tab_widget_0_grid_layout_1.setRowStretch(r, 1)
        for c in range(0, 8):
            self.qtgui_tab_widget_0_grid_layout_1.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_2 = qtgui.freq_sink_c(
            4096, #size
            window.WIN_HANN, #wintype
            0, #fc
            samp_rate, #bw
            'FFT 4096 | Frequency Resolution: 60 kHz/bin', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_2.set_update_time(0.10)
        self.qtgui_freq_sink_x_2.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_2.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_2.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_2.enable_autoscale(True)
        self.qtgui_freq_sink_x_2.enable_grid(True)
        self.qtgui_freq_sink_x_2.set_fft_average(0.1)
        self.qtgui_freq_sink_x_2.enable_axis_labels(True)
        self.qtgui_freq_sink_x_2.enable_control_panel(False)
        self.qtgui_freq_sink_x_2.set_fft_window_normalized(False)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_2.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_2.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_2.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_2.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_2.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_2_win = sip.wrapinstance(self.qtgui_freq_sink_x_2.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_1.addWidget(self._qtgui_freq_sink_x_2_win, 2, 0, 2, 8)
        for r in range(2, 4):
            self.qtgui_tab_widget_0_grid_layout_1.setRowStretch(r, 1)
        for c in range(0, 8):
            self.qtgui_tab_widget_0_grid_layout_1.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_12 = qtgui.freq_sink_c(
            1024, #size
            window.WIN_HANN, #wintype
            0, #fc
            samp_rate, #bw
            'Tune Spectrum', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_12.set_update_time(0.10)
        self.qtgui_freq_sink_x_12.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_12.set_y_label('Relative Gain', 'dB')
        self.qtgui_freq_sink_x_12.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_12.enable_autoscale(False)
        self.qtgui_freq_sink_x_12.enable_grid(False)
        self.qtgui_freq_sink_x_12.set_fft_average(0.2)
        self.qtgui_freq_sink_x_12.enable_axis_labels(True)
        self.qtgui_freq_sink_x_12.enable_control_panel(False)
        self.qtgui_freq_sink_x_12.set_fft_window_normalized(False)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_12.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_12.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_12.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_12.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_12.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_12_win = sip.wrapinstance(self.qtgui_freq_sink_x_12.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_7.addWidget(self._qtgui_freq_sink_x_12_win, 0, 4, 4, 4)
        for r in range(0, 4):
            self.qtgui_tab_widget_0_grid_layout_7.setRowStretch(r, 1)
        for c in range(4, 8):
            self.qtgui_tab_widget_0_grid_layout_7.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_10 = qtgui.freq_sink_c(
            4096, #size
            window.WIN_KAISER, #wintype
            0, #fc
            samp_rate, #bw
            'Kaiser Window | FFt 4096', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_10.set_update_time(0.10)
        self.qtgui_freq_sink_x_10.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_10.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_10.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_10.enable_autoscale(True)
        self.qtgui_freq_sink_x_10.enable_grid(True)
        self.qtgui_freq_sink_x_10.set_fft_average(0.2)
        self.qtgui_freq_sink_x_10.enable_axis_labels(True)
        self.qtgui_freq_sink_x_10.enable_control_panel(False)
        self.qtgui_freq_sink_x_10.set_fft_window_normalized(True)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_10.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_10.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_10.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_10.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_10.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_10_win = sip.wrapinstance(self.qtgui_freq_sink_x_10.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_2.addWidget(self._qtgui_freq_sink_x_10_win, 4, 4, 2, 4)
        for r in range(4, 6):
            self.qtgui_tab_widget_0_grid_layout_2.setRowStretch(r, 1)
        for c in range(4, 8):
            self.qtgui_tab_widget_0_grid_layout_2.setColumnStretch(c, 1)
        self.qtgui_freq_sink_x_1 = qtgui.freq_sink_c(
            1024, #size
            window.WIN_FLATTOP, #wintype
            0, #fc
            samp_rate, #bw
            "", #name
            2,
            None # parent
        )
        self.qtgui_freq_sink_x_1.set_update_time(0.10)
        self.qtgui_freq_sink_x_1.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_1.set_y_label('Relative Gain', 'dB')
        self.qtgui_freq_sink_x_1.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_1.enable_autoscale(False)
        self.qtgui_freq_sink_x_1.enable_grid(False)
        self.qtgui_freq_sink_x_1.set_fft_average(1.0)
        self.qtgui_freq_sink_x_1.enable_axis_labels(True)
        self.qtgui_freq_sink_x_1.enable_control_panel(False)
        self.qtgui_freq_sink_x_1.set_fft_window_normalized(False)



        labels = ['RX0', 'RX1', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(2):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_1.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_1.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_1.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_1.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_1.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_1_win = sip.wrapinstance(self.qtgui_freq_sink_x_1.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_layout_8.addWidget(self._qtgui_freq_sink_x_1_win)
        self.qtgui_freq_sink_x_0 = qtgui.freq_sink_c(
            1024, #size
            window.WIN_FLATTOP, #wintype
            0, #fc
            samp_rate, #bw
            'RX0 Spectrum', #name
            1,
            None # parent
        )
        self.qtgui_freq_sink_x_0.set_update_time(0.10)
        self.qtgui_freq_sink_x_0.set_y_axis((-140), 10)
        self.qtgui_freq_sink_x_0.set_y_label('Relative Power', 'dB')
        self.qtgui_freq_sink_x_0.set_trigger_mode(qtgui.TRIG_MODE_FREE, 0.0, 0, "")
        self.qtgui_freq_sink_x_0.enable_autoscale(False)
        self.qtgui_freq_sink_x_0.enable_grid(True)
        self.qtgui_freq_sink_x_0.set_fft_average(0.05)
        self.qtgui_freq_sink_x_0.enable_axis_labels(True)
        self.qtgui_freq_sink_x_0.enable_control_panel(False)
        self.qtgui_freq_sink_x_0.set_fft_window_normalized(False)



        labels = ['', '', '', '', '',
            '', '', '', '', '']
        widths = [1, 1, 1, 1, 1,
            1, 1, 1, 1, 1]
        colors = ["blue", "red", "green", "black", "cyan",
            "magenta", "yellow", "dark red", "dark green", "dark blue"]
        alphas = [1.0, 1.0, 1.0, 1.0, 1.0,
            1.0, 1.0, 1.0, 1.0, 1.0]

        for i in range(1):
            if len(labels[i]) == 0:
                self.qtgui_freq_sink_x_0.set_line_label(i, "Data {0}".format(i))
            else:
                self.qtgui_freq_sink_x_0.set_line_label(i, labels[i])
            self.qtgui_freq_sink_x_0.set_line_width(i, widths[i])
            self.qtgui_freq_sink_x_0.set_line_color(i, colors[i])
            self.qtgui_freq_sink_x_0.set_line_alpha(i, alphas[i])

        self._qtgui_freq_sink_x_0_win = sip.wrapinstance(self.qtgui_freq_sink_x_0.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_grid_layout_0.addWidget(self._qtgui_freq_sink_x_0_win, 3, 0, 5, 8)
        for r in range(3, 8):
            self.qtgui_tab_widget_0_grid_layout_0.setRowStretch(r, 1)
        for c in range(0, 8):
            self.qtgui_tab_widget_0_grid_layout_0.setColumnStretch(c, 1)
        self.iio_device_source_0 = iio.device_source('ip:169.254.59.68', 'axi-adrv9009-rx-hpc', ["voltage0_i", "voltage0_q", "voltage1_i", "voltage1_q"] , 'adrv9009-phy', [], 32768, 1 - 1)
        self.iio_device_source_0.set_len_tag_key('packet_len')
        self.freq_xlating_fir_filter_xxx_5 = filter.freq_xlating_fir_filter_ccf(1, firdes.low_pass(1.0,samp_rate,100e3,20e3,window.WIN_HAMMING), 0, samp_rate)
        self.freq_xlating_fir_filter_xxx_4 = filter.freq_xlating_fir_filter_ccf(1, firdes.low_pass(1.0, samp_rate, channel_bw/2, transition_bw,), 0, samp_rate)
        self.freq_xlating_fir_filter_xxx_3 = filter.freq_xlating_fir_filter_ccf(128, firdes.low_pass(1.0, samp_rate, channel_bw/2, transition_bw), signal_freq, samp_rate)
        self.freq_xlating_fir_filter_xxx_2 = filter.freq_xlating_fir_filter_ccf(128, firdes.low_pass(1.0, samp_rate, channel_bw/2, transition_bw), noise_freq, samp_rate)
        self.freq_xlating_fir_filter_xxx_1 = filter.freq_xlating_fir_filter_ccf(decimation, firdes.low_pass(1.0, samp_rate, channel_bw/2, transition_bw), signal_freq, samp_rate)
        self.freq_xlating_fir_filter_xxx_0 = filter.freq_xlating_fir_filter_ccf(decimation, firdes.low_pass(1.0, samp_rate, channel_bw/2, transition_bw), noise_freq, samp_rate)
        self.freq_xlating_fft_filter_ccc_1 = filter.freq_xlating_fft_filter_ccc(1, firdes.low_pass(1.0,samp_rate,channel_bw/2,transition_bw), 0, samp_rate)
        self.freq_xlating_fft_filter_ccc_1.set_nthreads(1)
        self.freq_xlating_fft_filter_ccc_1.declare_sample_delay(0)
        self.fosphor_qt_sink_c_0 = fosphor.qt_sink_c()
        self.fosphor_qt_sink_c_0.set_fft_window(window.WIN_BLACKMAN_hARRIS)
        self.fosphor_qt_sink_c_0.set_frequency_range(0, samp_rate)
        self._fosphor_qt_sink_c_0_win = sip.wrapinstance(self.fosphor_qt_sink_c_0.qwidget(), Qt.QWidget)
        self.qtgui_tab_widget_0_layout_9.addWidget(self._fosphor_qt_sink_c_0_win)
        self.fft_vxx_0_1 = fft.fft_vcc(fft_size, True, window.blackmanharris(1024), True, 1)
        self.fft_vxx_0_0 = fft.fft_vcc(fft_size, True, window.blackmanharris(fft_size), True, 1)
        self.fft_vxx_0 = fft.fft_vcc(fft_size, True, window.blackmanharris(1024), True, 1)
        self.epy_block_1 = epy_block_1.blk(fft_size=1024, samp_rate=245760000.0)
        self.epy_block_0 = epy_block_0.blk()
        self.blocks_sub_xx_1 = blocks.sub_ff(1)
        self.blocks_sub_xx_0 = blocks.sub_ff(1)
        self.blocks_stream_to_vector_2 = blocks.stream_to_vector(gr.sizeof_gr_complex*1, fft_size)
        self.blocks_stream_to_vector_1 = blocks.stream_to_vector(gr.sizeof_gr_complex*1, 1024)
        self.blocks_stream_to_vector_0 = blocks.stream_to_vector(gr.sizeof_gr_complex*1, fft_size)
        self.blocks_short_to_float_4 = blocks.short_to_float(1, 1)
        self.blocks_short_to_float_3 = blocks.short_to_float(1, 1)
        self.blocks_short_to_float_2_0 = blocks.short_to_float(1, 1)
        self.blocks_short_to_float_2 = blocks.short_to_float(1, 1)
        self.blocks_short_to_float_1 = blocks.short_to_float(1, 1)
        self.blocks_short_to_float_0 = blocks.short_to_float(1, 1)
        self.blocks_null_sink_0_0 = blocks.null_sink(gr.sizeof_short*1)
        self.blocks_null_sink_0 = blocks.null_sink(gr.sizeof_short*1)
        self.blocks_nlog10_ff_4 = blocks.nlog10_ff(1, 1, 10)
        self.blocks_nlog10_ff_3 = blocks.nlog10_ff(10, 1, 10)
        self.blocks_nlog10_ff_2 = blocks.nlog10_ff(10, 1, 10)
        self.blocks_nlog10_ff_1 = blocks.nlog10_ff(1, 1, 0)
        self.blocks_nlog10_ff_0 = blocks.nlog10_ff(10, 1, 10)
        self.blocks_multiply_const_vxx_4 = blocks.multiply_const_ff(10)
        self.blocks_multiply_const_vxx_3 = blocks.multiply_const_ff((180.0/math.pi))
        self.blocks_multiply_const_vxx_2 = blocks.multiply_const_ff(1e6)
        self.blocks_multiply_const_vxx_1_0 = blocks.multiply_const_ff(((samp_rate/fft_size)*1e-6))
        self.blocks_multiply_const_vxx_1 = blocks.multiply_const_ff(((samp_rate/fft_size)*1e-6))
        self.blocks_multiply_const_vxx_0 = blocks.multiply_const_ff((1e-6))
        self.blocks_multiply_conjugate_cc_0 = blocks.multiply_conjugate_cc(1)
        self.blocks_moving_average_xx_9 = blocks.moving_average_ff(fft_size, (1/fft_size), 4000, 1)
        self.blocks_moving_average_xx_8 = blocks.moving_average_ff(4096, (1/4096), 4000, 1)
        self.blocks_moving_average_xx_7 = blocks.moving_average_ff(4096, (1/4096), 4000, 1)
        self.blocks_moving_average_xx_6 = blocks.moving_average_ff(4096, (1/4096), 4000, 1)
        self.blocks_moving_average_xx_5 = blocks.moving_average_ff(4096, (1/4096), 4000, 1)
        self.blocks_moving_average_xx_4 = blocks.moving_average_ff(1000, (1/1000), 4000, 1)
        self.blocks_moving_average_xx_3 = blocks.moving_average_ff(4096, (1/4096), 4000, 1)
        self.blocks_moving_average_xx_2 = blocks.moving_average_ff(4096, (1/4096), 4000, 1)
        self.blocks_moving_average_xx_1 = blocks.moving_average_ff(1024, (1/1024), 4000, 1)
        self.blocks_moving_average_xx_0 = blocks.moving_average_ff(4096, (1/4096), 4000, 1)
        self.blocks_max_xx_1 = blocks.max_ff(1, 1)
        self.blocks_max_xx_0 = blocks.max_ff(1, 1)
        self.blocks_keep_one_in_n_0 = blocks.keep_one_in_n(gr.sizeof_float*1, 100000)
        self.blocks_float_to_complex_1 = blocks.float_to_complex(1)
        self.blocks_float_to_complex_0 = blocks.float_to_complex(1)
        self.blocks_divide_xx_0 = blocks.divide_ff(1)
        self.blocks_complex_to_mag_squared_8 = blocks.complex_to_mag_squared(1)
        self.blocks_complex_to_mag_squared_6 = blocks.complex_to_mag_squared(fft_size)
        self.blocks_complex_to_mag_squared_5 = blocks.complex_to_mag_squared(1)
        self.blocks_complex_to_mag_squared_4 = blocks.complex_to_mag_squared(1)
        self.blocks_complex_to_mag_squared_3 = blocks.complex_to_mag_squared(1)
        self.blocks_complex_to_mag_squared_2_0 = blocks.complex_to_mag_squared(fft_size)
        self.blocks_complex_to_mag_squared_2 = blocks.complex_to_mag_squared(fft_size)
        self.blocks_complex_to_mag_squared_1 = blocks.complex_to_mag_squared(1)
        self.blocks_complex_to_mag_squared_0 = blocks.complex_to_mag_squared(1)
        self.blocks_complex_to_mag_0 = blocks.complex_to_mag(1)
        self.blocks_complex_to_arg_1 = blocks.complex_to_arg(1)
        self.blocks_complex_to_arg_0 = blocks.complex_to_arg(1)
        self.blocks_argmax_xx_0_0 = blocks.argmax_fs(fft_size)
        self.blocks_argmax_xx_0 = blocks.argmax_fs(fft_size)
        self.blocks_add_const_vxx_1 = blocks.add_const_ff(lo_freq_mhz)
        self.blocks_add_const_vxx_0_0 = blocks.add_const_ff((-fft_size/2))
        self.blocks_add_const_vxx_0 = blocks.add_const_ff((-fft_size/2))
        self.analog_quadrature_demod_cf_0 = analog.quadrature_demod_cf((samp_rate/(2*math.pi)))
        self.analog_const_source_x_0 = analog.sig_source_f(0, analog.GR_CONST_WAVE, 0, 0, (1e-12))


        ##################################################
        # Connections
        ##################################################
        self.msg_connect((self.epy_block_0, 'freq'), (self.freq_xlating_fir_filter_xxx_4, 'freq'))
        self.connect((self.analog_const_source_x_0, 0), (self.blocks_max_xx_0, 1))
        self.connect((self.analog_const_source_x_0, 0), (self.blocks_max_xx_1, 1))
        self.connect((self.analog_quadrature_demod_cf_0, 0), (self.blocks_moving_average_xx_1, 0))
        self.connect((self.blocks_add_const_vxx_0, 0), (self.blocks_multiply_const_vxx_1, 0))
        self.connect((self.blocks_add_const_vxx_0_0, 0), (self.blocks_multiply_const_vxx_1_0, 0))
        self.connect((self.blocks_add_const_vxx_1, 0), (self.qtgui_number_sink_3, 0))
        self.connect((self.blocks_argmax_xx_0, 1), (self.blocks_null_sink_0, 0))
        self.connect((self.blocks_argmax_xx_0, 0), (self.blocks_short_to_float_2, 0))
        self.connect((self.blocks_argmax_xx_0_0, 1), (self.blocks_null_sink_0_0, 0))
        self.connect((self.blocks_argmax_xx_0_0, 0), (self.blocks_short_to_float_2_0, 0))
        self.connect((self.blocks_complex_to_arg_0, 0), (self.qtgui_time_sink_x_1, 0))
        self.connect((self.blocks_complex_to_arg_1, 0), (self.blocks_multiply_const_vxx_3, 0))
        self.connect((self.blocks_complex_to_mag_0, 0), (self.qtgui_time_sink_x_2, 0))
        self.connect((self.blocks_complex_to_mag_squared_0, 0), (self.blocks_moving_average_xx_0, 0))
        self.connect((self.blocks_complex_to_mag_squared_1, 0), (self.blocks_moving_average_xx_3, 0))
        self.connect((self.blocks_complex_to_mag_squared_2, 0), (self.blocks_argmax_xx_0, 0))
        self.connect((self.blocks_complex_to_mag_squared_2_0, 0), (self.blocks_argmax_xx_0_0, 0))
        self.connect((self.blocks_complex_to_mag_squared_3, 0), (self.blocks_moving_average_xx_5, 0))
        self.connect((self.blocks_complex_to_mag_squared_4, 0), (self.blocks_moving_average_xx_6, 0))
        self.connect((self.blocks_complex_to_mag_squared_5, 0), (self.blocks_moving_average_xx_9, 0))
        self.connect((self.blocks_complex_to_mag_squared_6, 0), (self.epy_block_1, 0))
        self.connect((self.blocks_complex_to_mag_squared_8, 0), (self.blocks_moving_average_xx_2, 0))
        self.connect((self.blocks_divide_xx_0, 0), (self.blocks_nlog10_ff_3, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.analog_quadrature_demod_cf_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_complex_to_arg_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_complex_to_mag_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_multiply_conjugate_cc_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_stream_to_vector_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.blocks_stream_to_vector_2, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.fosphor_qt_sink_c_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.freq_xlating_fft_filter_ccc_1, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.freq_xlating_fir_filter_xxx_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.freq_xlating_fir_filter_xxx_1, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.freq_xlating_fir_filter_xxx_2, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.freq_xlating_fir_filter_xxx_3, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.freq_xlating_fir_filter_xxx_4, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.freq_xlating_fir_filter_xxx_5, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_1, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_10, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_2, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_3, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_4, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_5, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_6, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_7, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_8, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_freq_sink_x_9, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_time_sink_x_0, 0))
        self.connect((self.blocks_float_to_complex_0, 0), (self.qtgui_waterfall_sink_x_0, 0))
        self.connect((self.blocks_float_to_complex_1, 0), (self.blocks_multiply_conjugate_cc_0, 1))
        self.connect((self.blocks_float_to_complex_1, 0), (self.qtgui_freq_sink_x_1, 1))
        self.connect((self.blocks_keep_one_in_n_0, 0), (self.qtgui_number_sink_4, 0))
        self.connect((self.blocks_max_xx_0, 0), (self.blocks_divide_xx_0, 0))
        self.connect((self.blocks_max_xx_1, 0), (self.blocks_divide_xx_0, 1))
        self.connect((self.blocks_moving_average_xx_0, 0), (self.blocks_nlog10_ff_0, 0))
        self.connect((self.blocks_moving_average_xx_1, 0), (self.blocks_multiply_const_vxx_0, 0))
        self.connect((self.blocks_moving_average_xx_2, 0), (self.blocks_nlog10_ff_1, 0))
        self.connect((self.blocks_moving_average_xx_3, 0), (self.blocks_nlog10_ff_2, 0))
        self.connect((self.blocks_moving_average_xx_4, 0), (self.blocks_keep_one_in_n_0, 0))
        self.connect((self.blocks_moving_average_xx_5, 0), (self.blocks_max_xx_1, 0))
        self.connect((self.blocks_moving_average_xx_5, 0), (self.blocks_sub_xx_1, 1))
        self.connect((self.blocks_moving_average_xx_6, 0), (self.blocks_sub_xx_1, 0))
        self.connect((self.blocks_moving_average_xx_7, 0), (self.qtgui_time_sink_x_3, 0))
        self.connect((self.blocks_moving_average_xx_8, 0), (self.qtgui_number_sink_6, 0))
        self.connect((self.blocks_moving_average_xx_9, 0), (self.blocks_nlog10_ff_4, 0))
        self.connect((self.blocks_multiply_conjugate_cc_0, 0), (self.blocks_complex_to_arg_1, 0))
        self.connect((self.blocks_multiply_const_vxx_0, 0), (self.qtgui_number_sink_1, 0))
        self.connect((self.blocks_multiply_const_vxx_1, 0), (self.blocks_add_const_vxx_1, 0))
        self.connect((self.blocks_multiply_const_vxx_1, 0), (self.blocks_multiply_const_vxx_2, 0))
        self.connect((self.blocks_multiply_const_vxx_1, 0), (self.qtgui_number_sink_0, 0))
        self.connect((self.blocks_multiply_const_vxx_1_0, 0), (self.qtgui_number_sink_5, 0))
        self.connect((self.blocks_multiply_const_vxx_2, 0), (self.epy_block_0, 0))
        self.connect((self.blocks_multiply_const_vxx_3, 0), (self.blocks_moving_average_xx_8, 0))
        self.connect((self.blocks_multiply_const_vxx_4, 0), (self.qtgui_number_sink_9, 0))
        self.connect((self.blocks_nlog10_ff_0, 0), (self.blocks_sub_xx_0, 0))
        self.connect((self.blocks_nlog10_ff_0, 0), (self.qtgui_number_sink_2, 0))
        self.connect((self.blocks_nlog10_ff_1, 0), (self.blocks_multiply_const_vxx_4, 0))
        self.connect((self.blocks_nlog10_ff_2, 0), (self.blocks_sub_xx_0, 1))
        self.connect((self.blocks_nlog10_ff_3, 0), (self.blocks_moving_average_xx_7, 0))
        self.connect((self.blocks_nlog10_ff_4, 0), (self.qtgui_number_sink_7, 0))
        self.connect((self.blocks_short_to_float_0, 0), (self.blocks_float_to_complex_1, 0))
        self.connect((self.blocks_short_to_float_1, 0), (self.blocks_float_to_complex_1, 1))
        self.connect((self.blocks_short_to_float_2, 0), (self.blocks_add_const_vxx_0, 0))
        self.connect((self.blocks_short_to_float_2_0, 0), (self.blocks_add_const_vxx_0_0, 0))
        self.connect((self.blocks_short_to_float_3, 0), (self.blocks_float_to_complex_0, 0))
        self.connect((self.blocks_short_to_float_4, 0), (self.blocks_float_to_complex_0, 1))
        self.connect((self.blocks_stream_to_vector_0, 0), (self.fft_vxx_0, 0))
        self.connect((self.blocks_stream_to_vector_1, 0), (self.fft_vxx_0_0, 0))
        self.connect((self.blocks_stream_to_vector_2, 0), (self.fft_vxx_0_1, 0))
        self.connect((self.blocks_sub_xx_0, 0), (self.blocks_moving_average_xx_4, 0))
        self.connect((self.blocks_sub_xx_1, 0), (self.blocks_max_xx_0, 0))
        self.connect((self.epy_block_1, 0), (self.qtgui_number_sink_8, 0))
        self.connect((self.fft_vxx_0, 0), (self.blocks_complex_to_mag_squared_2, 0))
        self.connect((self.fft_vxx_0_0, 0), (self.blocks_complex_to_mag_squared_2_0, 0))
        self.connect((self.fft_vxx_0_1, 0), (self.blocks_complex_to_mag_squared_6, 0))
        self.connect((self.freq_xlating_fft_filter_ccc_1, 0), (self.blocks_complex_to_mag_squared_5, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_0, 0), (self.blocks_complex_to_mag_squared_1, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_1, 0), (self.blocks_complex_to_mag_squared_0, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_2, 0), (self.blocks_complex_to_mag_squared_3, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_3, 0), (self.blocks_complex_to_mag_squared_4, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_4, 0), (self.blocks_stream_to_vector_1, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_4, 0), (self.qtgui_freq_sink_x_12, 0))
        self.connect((self.freq_xlating_fir_filter_xxx_5, 0), (self.blocks_complex_to_mag_squared_8, 0))
        self.connect((self.iio_device_source_0, 2), (self.blocks_short_to_float_0, 0))
        self.connect((self.iio_device_source_0, 3), (self.blocks_short_to_float_1, 0))
        self.connect((self.iio_device_source_0, 0), (self.blocks_short_to_float_3, 0))
        self.connect((self.iio_device_source_0, 1), (self.blocks_short_to_float_4, 0))


    def closeEvent(self, event):
        self.settings = Qt.QSettings("gnuradio/flowgraphs", "project")
        self.settings.setValue("geometry", self.saveGeometry())
        self.stop()
        self.wait()

        event.accept()

    def get_samp_rate(self):
        return self.samp_rate

    def set_samp_rate(self, samp_rate):
        self.samp_rate = samp_rate
        self.set_snr_rate(self.samp_rate/self.decimation)
        self.analog_quadrature_demod_cf_0.set_gain((self.samp_rate/(2*math.pi)))
        self.blocks_multiply_const_vxx_1.set_k(((self.samp_rate/self.fft_size)*1e-6))
        self.blocks_multiply_const_vxx_1_0.set_k(((self.samp_rate/self.fft_size)*1e-6))
        self.fosphor_qt_sink_c_0.set_frequency_range(0, self.samp_rate)
        self.freq_xlating_fft_filter_ccc_1.set_taps(firdes.low_pass(1.0,self.samp_rate,self.channel_bw/2,self.transition_bw))
        self.freq_xlating_fir_filter_xxx_0.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_1.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_2.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_3.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_4.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw,))
        self.freq_xlating_fir_filter_xxx_5.set_taps(firdes.low_pass(1.0,self.samp_rate,100e3,20e3,window.WIN_HAMMING))
        self.qtgui_freq_sink_x_0.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_1.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_10.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_12.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_2.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_3.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_4.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_5.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_6.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_7.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_8.set_frequency_range(0, self.samp_rate)
        self.qtgui_freq_sink_x_9.set_frequency_range(0, self.samp_rate)
        self.qtgui_time_sink_x_0.set_samp_rate(self.samp_rate)
        self.qtgui_time_sink_x_1.set_samp_rate(self.samp_rate)
        self.qtgui_time_sink_x_2.set_samp_rate(self.samp_rate)
        self.qtgui_time_sink_x_3.set_samp_rate(self.samp_rate)
        self.qtgui_waterfall_sink_x_0.set_frequency_range(0, self.samp_rate)

    def get_decimation(self):
        return self.decimation

    def set_decimation(self, decimation):
        self.decimation = decimation
        self.set_snr_rate(self.samp_rate/self.decimation)

    def get_transition_bw(self):
        return self.transition_bw

    def set_transition_bw(self, transition_bw):
        self.transition_bw = transition_bw
        self.freq_xlating_fft_filter_ccc_1.set_taps(firdes.low_pass(1.0,self.samp_rate,self.channel_bw/2,self.transition_bw))
        self.freq_xlating_fir_filter_xxx_0.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_1.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_2.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_3.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_4.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw,))

    def get_snr_rate(self):
        return self.snr_rate

    def set_snr_rate(self, snr_rate):
        self.snr_rate = snr_rate

    def get_signal_freq(self):
        return self.signal_freq

    def set_signal_freq(self, signal_freq):
        self.signal_freq = signal_freq
        self.freq_xlating_fir_filter_xxx_1.set_center_freq(self.signal_freq)
        self.freq_xlating_fir_filter_xxx_3.set_center_freq(self.signal_freq)

    def get_noise_freq(self):
        return self.noise_freq

    def set_noise_freq(self, noise_freq):
        self.noise_freq = noise_freq
        self.freq_xlating_fir_filter_xxx_0.set_center_freq(self.noise_freq)
        self.freq_xlating_fir_filter_xxx_2.set_center_freq(self.noise_freq)

    def get_lo_freq_mhz(self):
        return self.lo_freq_mhz

    def set_lo_freq_mhz(self, lo_freq_mhz):
        self.lo_freq_mhz = lo_freq_mhz
        self.blocks_add_const_vxx_1.set_k(self.lo_freq_mhz)

    def get_fft_size(self):
        return self.fft_size

    def set_fft_size(self, fft_size):
        self.fft_size = fft_size
        self.blocks_add_const_vxx_0.set_k((-self.fft_size/2))
        self.blocks_add_const_vxx_0_0.set_k((-self.fft_size/2))
        self.blocks_moving_average_xx_9.set_length_and_scale(self.fft_size, (1/self.fft_size))
        self.blocks_multiply_const_vxx_1.set_k(((self.samp_rate/self.fft_size)*1e-6))
        self.blocks_multiply_const_vxx_1_0.set_k(((self.samp_rate/self.fft_size)*1e-6))
        self.fft_vxx_0_0.set_window(window.blackmanharris(self.fft_size))

    def get_channel_bw(self):
        return self.channel_bw

    def set_channel_bw(self, channel_bw):
        self.channel_bw = channel_bw
        self.freq_xlating_fft_filter_ccc_1.set_taps(firdes.low_pass(1.0,self.samp_rate,self.channel_bw/2,self.transition_bw))
        self.freq_xlating_fir_filter_xxx_0.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_1.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_2.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_3.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw))
        self.freq_xlating_fir_filter_xxx_4.set_taps(firdes.low_pass(1.0, self.samp_rate, self.channel_bw/2, self.transition_bw,))




def main(top_block_cls=project, options=None):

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
