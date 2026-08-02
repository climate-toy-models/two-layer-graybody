"""Radiative-convective equilibrium for a two-layer atmosphere.

The model represents the climate system with three objects:

1. A blackbody surface
2. A lower graybody atmospheric layer
3. An upper graybody atmospheric layer

Each object is in energy balance. Incoming energy must equal outgoing energy.
The three energy-balance equations are solved simultaneously for the fourth
powers of the three temperatures.

The derivation is documented in ``original-R/doc/physics.md``. This module is
intentionally written in a step-by-step style so that students can connect the
Python statements to the equations presented in class.
"""

from dataclasses import dataclass
from math import isfinite

import numpy as np


# Stefan-Boltzmann constant in watts per square metre per kelvin to the fourth
STEFAN_BOLTZMANN_CONSTANT = 5.67e-8


@dataclass(frozen=True)
class RCEOutput:
    """All model results and inputs needed by the future Shiny interface."""

    # Equilibrium temperatures, in kelvin
    surface_temperature: float
    lower_atmosphere_temperature: float
    upper_atmosphere_temperature: float

    # Planetary energy fluxes, in watts per square metre
    outgoing_longwave_radiation: float
    absorbed_solar_radiation: float

    # Inputs are retained so plots can label the calculation that produced them
    solar_constant: float
    planetary_albedo: float
    lower_atmosphere_emissivity: float
    upper_atmosphere_emissivity: float
    surface_convective_flux: float
    lower_atmosphere_convective_flux: float

    # Longwave emission by the surface and each atmospheric layer, in W m^-2
    surface_emission: float
    lower_atmosphere_emission: float
    upper_atmosphere_emission: float


def calculate_rce(
    solar_constant: float = 1367.0,
    planetary_albedo: float = 0.3,
    lower_atmosphere_emissivity: float = 0.5,
    upper_atmosphere_emissivity: float = 0.5,
    surface_convective_flux: float = 50.0,
    lower_atmosphere_convective_flux: float = 50.0,
) -> RCEOutput:
    """Calculate equilibrium temperatures and energy fluxes.

    Parameters
    ----------
    solar_constant:
        Solar radiation incident on a surface perpendicular to the Sun's rays
        at the top of the atmosphere, in W m^-2.
    planetary_albedo:
        Fraction of incoming solar radiation reflected back to space.
    lower_atmosphere_emissivity, upper_atmosphere_emissivity:
        Longwave emissivity of each atmospheric layer. Emissivity must be
        greater than zero because a completely transparent layer has no
        radiatively determined temperature in this model.
    surface_convective_flux:
        Upward nonradiative heat flux from the surface to the lower atmosphere,
        in W m^-2. This is H_S in the equations.
    lower_atmosphere_convective_flux:
        Upward nonradiative heat flux from the lower atmosphere to the upper
        atmosphere, in W m^-2. This is H_L in the equations.

    Returns
    -------
    RCEOutput
        Equilibrium temperatures, energy fluxes, and a copy of the inputs.

    Raises
    ------
    ValueError
        If an input is outside its physical range, or if the prescribed fluxes
        imply a non-positive fourth power of temperature.
    """

    _validate_inputs(
        solar_constant=solar_constant,
        planetary_albedo=planetary_albedo,
        lower_atmosphere_emissivity=lower_atmosphere_emissivity,
        upper_atmosphere_emissivity=upper_atmosphere_emissivity,
        surface_convective_flux=surface_convective_flux,
        lower_atmosphere_convective_flux=lower_atmosphere_convective_flux,
    )

    sigma = STEFAN_BOLTZMANN_CONSTANT

    # A sphere intercepts sunlight over a disk but distributes that energy over
    # its entire surface. The factor of 1/4 accounts for this geometry. Albedo
    # removes the fraction of sunlight that the planet reflects.
    absorbed_solar_radiation = solar_constant / 4.0 * (1.0 - planetary_albedo)

    lower_emissivity = lower_atmosphere_emissivity
    upper_emissivity = upper_atmosphere_emissivity

    # Put the coefficients of the three energy-balance equations into a matrix.
    # The unknown vector is [T_surface^4, T_lower^4, T_upper^4].
    #
    # Row 1: energy balance of the surface
    # Row 2: energy balance of the lower atmospheric layer
    # Row 3: energy balance of the upper atmospheric layer
    transfer_matrix = np.array(
        [
            [
                -1.0,
                lower_emissivity,
                (1.0 - lower_emissivity) * upper_emissivity,
            ],
            [
                lower_emissivity,
                -2.0 * lower_emissivity,
                lower_emissivity * upper_emissivity,
            ],
            [
                (1.0 - lower_emissivity) * upper_emissivity,
                lower_emissivity * upper_emissivity,
                -2.0 * upper_emissivity,
            ],
        ],
        dtype=float,
    )

    # Move the absorbed solar and prescribed convective fluxes to the right-hand
    # side of the equations. Dividing by sigma leaves units of kelvin to the
    # fourth, matching the unknowns in the vector above.
    right_hand_side = np.array(
        [
            (surface_convective_flux - absorbed_solar_radiation) / sigma,
            (lower_atmosphere_convective_flux - surface_convective_flux)
            / sigma,
            -lower_atmosphere_convective_flux / sigma,
        ],
        dtype=float,
    )

    # Solve A x = b. NumPy performs the same operation as solve() in the R model.
    temperature_fourth_powers = np.linalg.solve(
        transfer_matrix,
        right_hand_side,
    )

    # A real physical temperature requires T^4 to be positive. Negative values
    # mean that the chosen prescribed convective fluxes are incompatible with
    # the available radiative energy in this simple equilibrium model.
    if np.any(temperature_fourth_powers <= 0.0):
        raise ValueError(
            "This combination of radiative and convective fluxes does not "
            "produce physical equilibrium temperatures."
        )

    surface_temperature = float(temperature_fourth_powers[0] ** 0.25)
    lower_temperature = float(temperature_fourth_powers[1] ** 0.25)
    upper_temperature = float(temperature_fourth_powers[2] ** 0.25)

    # Calculate the longwave radiation emitted by each object. Atmospheric
    # layers are graybodies, so their emission includes their emissivity.
    surface_emission = sigma * surface_temperature**4
    lower_emission = lower_emissivity * sigma * lower_temperature**4
    upper_emission = upper_emissivity * sigma * upper_temperature**4

    # Radiation reaches space from three sources:
    #   1. Surface radiation transmitted through both atmospheric layers
    #   2. Lower-layer radiation transmitted through the upper layer
    #   3. Radiation emitted upward by the upper layer
    outgoing_longwave_radiation = (
        surface_emission
        * (1.0 - lower_emissivity)
        * (1.0 - upper_emissivity)
        + lower_emission * (1.0 - upper_emissivity)
        + upper_emission
    )

    return RCEOutput(
        surface_temperature=surface_temperature,
        lower_atmosphere_temperature=lower_temperature,
        upper_atmosphere_temperature=upper_temperature,
        outgoing_longwave_radiation=outgoing_longwave_radiation,
        absorbed_solar_radiation=absorbed_solar_radiation,
        solar_constant=solar_constant,
        planetary_albedo=planetary_albedo,
        lower_atmosphere_emissivity=lower_emissivity,
        upper_atmosphere_emissivity=upper_emissivity,
        surface_convective_flux=surface_convective_flux,
        lower_atmosphere_convective_flux=lower_atmosphere_convective_flux,
        surface_emission=surface_emission,
        lower_atmosphere_emission=lower_emission,
        upper_atmosphere_emission=upper_emission,
    )


def _validate_inputs(
    solar_constant: float,
    planetary_albedo: float,
    lower_atmosphere_emissivity: float,
    upper_atmosphere_emissivity: float,
    surface_convective_flux: float,
    lower_atmosphere_convective_flux: float,
) -> None:
    """Give students and app users clear messages for invalid inputs."""

    inputs = {
        "solar_constant": solar_constant,
        "planetary_albedo": planetary_albedo,
        "lower_atmosphere_emissivity": lower_atmosphere_emissivity,
        "upper_atmosphere_emissivity": upper_atmosphere_emissivity,
        "surface_convective_flux": surface_convective_flux,
        "lower_atmosphere_convective_flux": lower_atmosphere_convective_flux,
    }

    for name, value in inputs.items():
        if not isfinite(value):
            raise ValueError(f"{name} must be a finite number.")

    if solar_constant <= 0.0:
        raise ValueError("solar_constant must be greater than zero.")

    if not 0.0 <= planetary_albedo < 1.0:
        raise ValueError("planetary_albedo must be at least 0 and less than 1.")

    for name, emissivity in (
        ("lower_atmosphere_emissivity", lower_atmosphere_emissivity),
        ("upper_atmosphere_emissivity", upper_atmosphere_emissivity),
    ):
        if not 0.0 < emissivity <= 1.0:
            raise ValueError(f"{name} must be greater than 0 and no more than 1.")

    for name, convective_flux in (
        ("surface_convective_flux", surface_convective_flux),
        (
            "lower_atmosphere_convective_flux",
            lower_atmosphere_convective_flux,
        ),
    ):
        if convective_flux < 0.0:
            raise ValueError(f"{name} must not be negative.")

    absorbed_solar_radiation = (
        solar_constant / 4.0 * (1.0 - planetary_albedo)
    )
    if surface_convective_flux > absorbed_solar_radiation:
        raise ValueError(
            "surface_convective_flux must not exceed absorbed solar radiation."
        )
    if lower_atmosphere_convective_flux > surface_convective_flux:
        raise ValueError(
            "lower_atmosphere_convective_flux must not exceed "
            "surface_convective_flux."
        )
