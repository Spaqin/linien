import logging

from rpyc import Service

from pyfastservo.pounder import pounder

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

class PounderControl:
    # Extra exposed controls for Pounder, to be extended by the Linien server
    # control (e.g. RedPitayaControlService)

    def __init__(self):
        # query on startup
        self.pounder_present = pounder.is_pounder_present()
        # does not make sense to initialize anything if it's not there
        if self.pounder_present:
            self.pounder = pounder.Pounder()
            self.pounder.configure()

    def exposed_pounder_present(self) -> bool:
        return self.pounder_present

    def exposed_pounder_set_channel(self, direction, channel, freq, phoff, ampl, att) -> None:
        if direction == "in":
            self.pounder.in_channels[channel].set_channel(freq, phoff, ampl, att)
        elif direction == "out":
            self.pounder.out_channels[channel].set_channel(freq, phoff, ampl, att)
        else:
            raise ValueError("'direction' can only be 'in' or 'out'")

    def exposed_pounder_change_clk(self, ext, freq, mult) -> None:
        self.pounder.reconfigure_dds_clk(ext, freq, mult)