"""Tests for the framework-independent Matplotlib views."""

import sys
import unittest
from pathlib import Path


PYTHON_SHINY_DIRECTORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PYTHON_SHINY_DIRECTORY))

from model.plots import (  # noqa: E402
    convert_temperature,
    make_layer_diagram,
    make_temperature_profile,
)
from model.rce import calculate_rce  # noqa: E402


class PlotTests(unittest.TestCase):
    def setUp(self) -> None:
        self.result = calculate_rce(
            solar_constant=1368.0,
            surface_convective_flux=50.0,
            lower_atmosphere_convective_flux=30.0,
        )

    def test_temperature_conversions(self) -> None:
        self.assertAlmostEqual(convert_temperature(273.15, "Celsius"), 0.0)
        self.assertAlmostEqual(convert_temperature(273.15, "Fahrenheit"), 32.0)
        self.assertAlmostEqual(convert_temperature(273.15, "Kelvin"), 273.15)

    def test_temperature_profile_renders(self) -> None:
        figure = make_temperature_profile(self.result, "Kelvin")
        self.assertEqual(len(figure.axes), 1)
        self.assertEqual(len(figure.axes[0].lines), 1)
        rotations = [label.get_rotation() for label in figure.axes[0].get_yticklabels()]
        self.assertEqual(rotations, [90.0, 90.0, 90.0])

    def test_layer_diagram_renders_flux_arrows(self) -> None:
        figure = make_layer_diagram(self.result, "Celsius")
        axis = figure.axes[0]
        self.assertEqual(len(axis.patches), 11)
        labels = " ".join(text.get_text() for text in axis.texts)
        self.assertIn("$H_S$", labels)
        self.assertIn("$H_L$", labels)
        self.assertIn("OLR =", labels)


if __name__ == "__main__":
    unittest.main()
