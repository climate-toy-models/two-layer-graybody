"""Numerical checks against the corrected R implementation."""

import sys
import unittest
from pathlib import Path


# ``python-shiny`` contains a hyphen and is not itself a Python package. Add its
# directory to the import path so tests can import the ``model`` package.
PYTHON_SHINY_DIRECTORY = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PYTHON_SHINY_DIRECTORY))

from model.rce import calculate_rce  # noqa: E402


class RCEParityTests(unittest.TestCase):
    """Compare Python results with values produced by original-R/model/rce.R."""

    def assert_close(self, actual: float, expected: float) -> None:
        self.assertAlmostEqual(actual, expected, places=10)

    def test_r_function_defaults_match_r(self) -> None:
        result = calculate_rce()

        self.assert_close(result.surface_temperature, 280.039837399137)
        self.assert_close(
            result.lower_atmosphere_temperature,
            250.3025075174334,
        )
        self.assert_close(
            result.upper_atmosphere_temperature,
            241.4851215013986,
        )
        self.assert_close(result.outgoing_longwave_radiation, 239.225)

    def test_shiny_ui_defaults_match_r(self) -> None:
        result = calculate_rce(
            solar_constant=1368.0,
            surface_convective_flux=0.0,
            lower_atmosphere_convective_flux=0.0,
        )

        self.assert_close(result.surface_temperature, 289.6326108724397)
        self.assert_close(
            result.lower_atmosphere_temperature,
            254.909060186948,
        )
        self.assert_close(
            result.upper_atmosphere_temperature,
            230.3363375232288,
        )
        self.assert_close(result.surface_emission, 399.0)
        self.assert_close(result.lower_atmosphere_emission, 119.7)
        self.assert_close(result.upper_atmosphere_emission, 79.8)

    def test_unequal_emissivities_and_convection_match_r(self) -> None:
        # Unequal emissivities exercise the matrix terms that were previously
        # incorrect in the R model but hidden when both emissivities were 0.5.
        result = calculate_rce(
            solar_constant=1368.0,
            planetary_albedo=0.3,
            lower_atmosphere_emissivity=0.2,
            upper_atmosphere_emissivity=0.8,
            surface_convective_flux=50.0,
            lower_atmosphere_convective_flux=30.0,
        )

        self.assert_close(result.surface_temperature, 287.2729982453178)
        self.assert_close(
            result.lower_atmosphere_temperature,
            275.2334458781847,
        )
        self.assert_close(
            result.upper_atmosphere_temperature,
            245.4365266223902,
        )
        self.assert_close(result.surface_emission, 386.1555555555556)
        self.assert_close(result.lower_atmosphere_emission, 65.07555555555557)
        self.assert_close(result.upper_atmosphere_emission, 164.6)

    def test_top_of_atmosphere_energy_is_conserved(self) -> None:
        result = calculate_rce(
            solar_constant=1420.0,
            planetary_albedo=0.25,
            lower_atmosphere_emissivity=0.35,
            upper_atmosphere_emissivity=0.75,
            surface_convective_flux=40.0,
            lower_atmosphere_convective_flux=20.0,
        )

        self.assert_close(
            result.outgoing_longwave_radiation,
            result.absorbed_solar_radiation,
        )

    def test_zero_emissivity_has_a_clear_error(self) -> None:
        with self.assertRaisesRegex(ValueError, "must be greater than 0"):
            calculate_rce(lower_atmosphere_emissivity=0.0)

    def test_infeasible_fluxes_have_a_clear_error(self) -> None:
        with self.assertRaisesRegex(ValueError, "physical equilibrium"):
            calculate_rce(
                solar_constant=800.0,
                planetary_albedo=0.9,
                lower_atmosphere_emissivity=0.01,
                upper_atmosphere_emissivity=0.01,
                surface_convective_flux=100.0,
                lower_atmosphere_convective_flux=0.0,
            )


if __name__ == "__main__":
    unittest.main()

