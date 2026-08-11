# Copyright 2018-2022 Benjamin Wiegand <benjamin.wiegand@physik.hu-berlin.de>
# Copyright 2021-2022 Bastian Leykauf <leykauf@physik.hu-berlin.de>
#
# This file is part of Linien and based on redpid.
#
# Linien is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Linien is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Linien.  If not, see <http://www.gnu.org/licenses/>.

from linien_common.common import MHz, Vpp
from linien_gui.ui.spin_box import CustomDoubleSpinBoxNoSign
from linien_gui.utils import get_linien_app_instance, param2ui
from linien_gui.widgets import UI_PATH
from PyQt5 import QtWidgets, uic


class ModulationAndSweepPanel(QtWidgets.QWidget):
    sweepSpeedComboBox: QtWidgets.QGroupBox
    modulation_amplitude_group = QtWidgets.QGroupBox
    modulationAmplitudeSpinBox: CustomDoubleSpinBoxNoSign
    modulation_frequency_group = QtWidgets.QGroupBox
    modulationFrequencySpinBox: CustomDoubleSpinBoxNoSign
    spectroscopyTabs: QtWidgets.QTabWidget
    spectroscopy_channel_1_page: QtWidgets.QWidget
    spectroscopy_channel_2_page: QtWidgets.QWidget
    spectroscopyBPanelDisabled: QtWidgets.QLabel

    pounder_in_tabs: QtWidgets.QTabWidget
    pounder_out_tabs: QtWidgets.QTabWidget
    inch0_freq: CustomDoubleSpinBoxNoSign
    inch0_phoff: CustomDoubleSpinBoxNoSign
    inch0_ampl: CustomDoubleSpinBoxNoSign
    inch0_att: CustomDoubleSpinBoxNoSign

    inch1_freq: CustomDoubleSpinBoxNoSign
    inch1_phoff: CustomDoubleSpinBoxNoSign
    inch1_ampl: CustomDoubleSpinBoxNoSign
    inch1_att: CustomDoubleSpinBoxNoSign

    ouch0_freq: CustomDoubleSpinBoxNoSign
    ouch0_phoff: CustomDoubleSpinBoxNoSign
    ouch0_ampl: CustomDoubleSpinBoxNoSign
    ouch0_att: CustomDoubleSpinBoxNoSign

    ouch1_freq: CustomDoubleSpinBoxNoSign
    ouch1_phoff: CustomDoubleSpinBoxNoSign
    ouch1_ampl: CustomDoubleSpinBoxNoSign
    ouch1_att: CustomDoubleSpinBoxNoSign

    def __init__(self, *args, **kwargs):
        super(ModulationAndSweepPanel, self).__init__(*args, **kwargs)
        uic.loadUi(UI_PATH / "modulation_sweep_panel.ui", self)
        self.app = get_linien_app_instance()
        self.app.connection_established.connect(self.on_connection_established)

        self.modulationFrequencySpinBox.setKeyboardTracking(False)
        self.modulationFrequencySpinBox.valueChanged.connect(
            self.change_modulation_frequency
        )
        self.modulationAmplitudeSpinBox.setKeyboardTracking(False)
        self.modulationAmplitudeSpinBox.valueChanged.connect(
            self.change_modulation_amplitude
        )
        self.sweepSpeedComboBox.currentIndexChanged.connect(self.change_sweep_speed)

        self.spectroscopyTabs.setCurrentIndex(0)

        self.pounder_in_tabs.enabled(False)
        self.pounder_out_tabs.enabled(False)


    def on_connection_established(self):
        self.parameters = self.app.parameters
        self.control = self.app.control

        param2ui(
            self.parameters.modulation_frequency,
            self.modulationFrequencySpinBox,
            lambda value: value / MHz,
        )
        param2ui(
            self.parameters.modulation_amplitude,
            self.modulationAmplitudeSpinBox,
            lambda value: value / Vpp,
        )
        param2ui(self.parameters.sweep_speed, self.sweepSpeedComboBox)

        pounder_present = self.control.exposed_pounder_present()
        if pounder_present:
            self.pounder_detected()

        self.parameters.dual_channel.add_callback(self.dual_channel_changed)

        def pid_only_mode_changed(pid_only_mode_enabled):
            """Disables controls that are irrelevant if PID-only mode is enabled"""
            widgets_to_disable = (
                self.modulation_frequency_group,
                self.modulation_amplitude_group,
                self.spectroscopyTabs,
            )
            for widget in widgets_to_disable:
                widget.setEnabled(not pid_only_mode_enabled)

        self.parameters.pid_only_mode.add_callback(pid_only_mode_changed)

        def pid_only_mode_changed(pid_only_mode_enabled):
            """Disables controls that are irrelevant if PID-only mode is enabled"""
            widgets_to_disable = (
                self.modulation_frequency_group,
                self.modulation_amplitude_group,
                self.spectroscopyTabs,
            )
            for widget in widgets_to_disable:
                widget.setEnabled(not pid_only_mode_enabled)

        self.parameters.pid_only_mode.add_callback(pid_only_mode_changed)

    def change_modulation_frequency(self):
        self.parameters.modulation_frequency.value = (
            self.modulationFrequencySpinBox.value() * MHz
        )
        self.control.write_registers()

    def change_modulation_amplitude(self):
        self.parameters.modulation_amplitude.value = (
            self.modulationAmplitudeSpinBox.value() * Vpp
        )
        self.control.write_registers()

    def change_sweep_speed(self, decimation):
        self.parameters.sweep_speed.value = decimation
        self.control.write_registers()

    def dual_channel_changed(self, value):
        self.spectroscopyBPanel.setEnabled(value)
        self.spectroscopyBPanelDisabled.setVisible(not value)

    def pounder_changed_value(self, is_in, ch_number, type, value):
        # todo: implement setting the registers
        pass

    def pounder_detected(self):
        self.pounder_in_tabs.setEnabled(True)
        self.pounder_out_tabs.setEnabled(True)

        self.inch0_freq.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 0, "freq", val)
        )
        self.inch0_phoff.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 0, "phoff", val)
        )
        self.inch0_ampl.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 0, "ampl", val)
        )
        self.inch0_att.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 0, "att", val)
        )
        self.inch1_freq.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 1, "freq", val)
        )
        self.inch1_phoff.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 1, "phoff", val)
        )
        self.inch1_ampl.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 1, "ampl", val)
        )
        self.inch1_att.valueChanged.connect(
            lambda val: self.pounder_changed_value(True, 1, "att", val)
        )
        self.ouch0_freq.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 0, "freq", val)
        )
        self.ouch0_phoff.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 0, "phoff", val)
        )
        self.ouch0_ampl.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 0, "ampl", val)
        )
        self.ouch0_att.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 0, "att", val)
        )
        self.ouch1_freq.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 1, "freq", val)
        )
        self.ouch1_phoff.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 1, "phoff", val)
        )
        self.ouch1_ampl.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 1, "ampl", val)
        )
        self.ouch1_att.valueChanged.connect(
            lambda val: self.pounder_changed_value(False, 1, "att", val)
        )

        return 0