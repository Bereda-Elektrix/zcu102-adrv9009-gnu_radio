"""
Embedded Python Blocks:

Each time this file is saved, GRC will instantiate the first class it finds
to get ports and parameters of your block. The arguments to __init__  will
be the parameters. All of them are required to have default values!
"""

import pmt
import numpy as np
from gnuradio import gr

class blk(gr.sync_block):

    def __init__(self):
        gr.sync_block.__init__(
            self,
            name='AutoTune',
            in_sig=[np.float32],
            out_sig=None
        )

        self.message_port_register_out(
            pmt.intern("freq")
        )

    def work(self, input_items, output_items):

        freq = float(input_items[0][-1])

        msg = pmt.cons(
            pmt.intern("freq"),
            pmt.from_double(freq)
        )

        self.message_port_pub(
            pmt.intern("freq"),
            msg
        )

        return len(input_items[0])