"""Numerical checks against the corrected R implementation."""

import sys
import unittest
from math import isfinite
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
        with self.assertRaisesRegex(ValueError, "absorbed solar radiation"):
            calculate_rce(
                solar_constant=800.0,
                planetary_albedo=0.9,
                lower_atmosphere_emissivity=0.01,
                upper_atmosphere_emissivity=0.01,
                surface_convective_flux=100.0,
                lower_atmosphere_convective_flux=0.0,
            )

    def test_lower_flux_cannot_exceed_surface_flux(self) -> None:
        with self.assertRaisesRegex(ValueError, "surface_convective_flux"):
            calculate_rce(
                surface_convective_flux=20.0,
                lower_atmosphere_convective_flux=20.1,
            )

    def test_safe_slider_region_has_positive_finite_outputs(self) -> None:
        # Exercise endpoints and interiors of every UI input dimension. The
        # flux fractions span 0 <= H_L <= H_S <= absorbed solar radiation.
        for solar_constant in (800.0, 1150.0, 1500.0):
            for planetary_albedo in (0.05, 0.5, 0.9):
                absorbed = solar_constant / 4.0 * (1.0 - planetary_albedo)
                for lower_emissivity in (0.01, 0.5, 1.0):
                    for upper_emissivity in (0.01, 0.5, 1.0):
                        for surface_fraction in (0.0, 0.5, 1.0):
                            surface_flux = absorbed * surface_fraction
                            for lower_fraction in (0.0, 0.5, 1.0):
                                lower_flux = surface_flux * lower_fraction
                                result = calculate_rce(
                                    solar_constant=solar_constant,
                                    planetary_albedo=planetary_albedo,
                                    lower_atmosphere_emissivity=lower_emissivity,
                                    upper_atmosphere_emissivity=upper_emissivity,
                                    surface_convective_flux=surface_flux,
                                    lower_atmosphere_convective_flux=lower_flux,
                                )
                                temperatures = (
                                    result.surface_temperature,
                                    result.lower_atmosphere_temperature,
                                    result.upper_atmosphere_temperature,
                                )
                                radiation_fluxes = (
                                    result.outgoing_longwave_radiation,
                                    result.surface_emission,
                                    result.lower_atmosphere_emission,
                                    result.upper_atmosphere_emission,
                                )
                                self.assertTrue(
                                    all(t > 0 for t in temperatures)
                                )
                                self.assertTrue(all(map(isfinite, temperatures)))
                                self.assertTrue(
                                    all(map(isfinite, radiation_fluxes))
                                )


if __name__ == "__main__":
    unittest.main()
