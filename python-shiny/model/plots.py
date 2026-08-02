"""Matplotlib views for the two-layer atmosphere teaching model."""

from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from .rce import RCEOutput


LAYER_HEIGHTS = {
    "Surface": 0.12,
    "Lower atmosphere": 0.50,
    "Upper atmosphere": 0.88,
}


def convert_temperature(temperature_kelvin: float, units: str) -> float:
    """Convert a Kelvin temperature to the selected display units."""

    if units == "Celsius":
        return temperature_kelvin - 273.15
    if units == "Fahrenheit":
        return (temperature_kelvin - 273.15) * 9.0 / 5.0 + 32.0
    return temperature_kelvin


def temperature_unit_symbol(units: str) -> str:
    """Return the short unit label used in plots."""

    return {"Celsius": "°C", "Fahrenheit": "°F"}.get(units, "K")


def make_temperature_profile(result: RCEOutput, units: str) -> Figure:
    """Draw temperature against the three model levels."""

    temperatures = [
        convert_temperature(result.surface_temperature, units),
        convert_temperature(result.lower_atmosphere_temperature, units),
        convert_temperature(result.upper_atmosphere_temperature, units),
    ]
    levels = [0, 1, 2]

    figure, axis = plt.subplots(figsize=(7.2, 6.2))
    axis.plot(
        temperatures,
        levels,
        color="#d84a3a",
        marker="o",
        markersize=9,
        linewidth=3,
    )
    axis.set_yticks(levels, ["Surface", "Lower", "Upper"])
    axis.set_ylabel("Level", labelpad=24)
    axis.tick_params(axis="y", pad=8, labelsize=10)
    plt.setp(
        axis.get_yticklabels(),
        rotation=90,
        horizontalalignment="center",
        verticalalignment="center",
    )
    axis.set_xlabel(f"Temperature ({temperature_unit_symbol(units)})")
    axis.grid(axis="x", color="#d9e2e8", linewidth=1)
    axis.set_axisbelow(True)
    axis.spines[["top", "right"]].set_visible(False)
    axis.margins(x=0.15, y=0.14)
    figure.tight_layout(pad=0.6)
    return figure


def _box(axis: Axes, y: float, color: str, label: str) -> None:
    """Draw one physical layer."""

    patch = FancyBboxPatch(
        (0.05, y - 0.09),
        0.90,
        0.18,
        boxstyle="round,pad=0.012,rounding_size=0.025",
        facecolor=color,
        edgecolor="#23343e",
        linewidth=1.6,
        zorder=2,
    )
    axis.add_patch(patch)
    axis.text(0.22, y, label, ha="center", va="center", weight="bold")


def _arrow(
    axis: Axes,
    start: tuple[float, float],
    end: tuple[float, float],
    color: str,
    label: str,
    value: float,
    *,
    label_x: float | None = None,
    label_y: float | None = None,
    label_ha: str = "left",
    linestyle: str = "-",
    fontsize: float = 9.5,
) -> None:
    """Draw a labeled energy-flux arrow."""

    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=15,
            linewidth=2.3,
            linestyle=linestyle,
            color=color,
            zorder=4,
        )
    )
    midpoint_y = (start[1] + end[1]) / 2
    axis.text(
        label_x if label_x is not None else start[0] + 0.025,
        label_y if label_y is not None else midpoint_y,
        f"{label}\n{value:.1f} W m⁻²",
        ha=label_ha,
        va="center",
        fontsize=fontsize,
        color="#24343d",
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.88, "pad": 2},
        zorder=5,
    )


def make_layer_diagram(result: RCEOutput, units: str) -> Figure:
    """Draw temperatures and energy transfers through the model layers."""

    figure, axis = plt.subplots(figsize=(9.0, 7.0))
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1.08)
    axis.axis("off")

    _box(axis, LAYER_HEIGHTS["Upper atmosphere"], "#8cc9f0", "Upper\natmosphere")
    _box(axis, LAYER_HEIGHTS["Lower atmosphere"], "#c9e8f7", "Lower\natmosphere")
    _box(axis, LAYER_HEIGHTS["Surface"], "#bfe3b4", "Surface")

    unit = temperature_unit_symbol(units)
    temperature_rows = (
        (LAYER_HEIGHTS["Upper atmosphere"], result.upper_atmosphere_temperature),
        (LAYER_HEIGHTS["Lower atmosphere"], result.lower_atmosphere_temperature),
        (LAYER_HEIGHTS["Surface"], result.surface_temperature),
    )
    for y, temperature in temperature_rows:
        axis.text(
            0.78,
            y,
            f"{convert_temperature(temperature, units):.1f} {unit}",
            ha="center",
            va="center",
            fontsize=12,
            weight="bold",
            bbox={
                "boxstyle": "round,pad=0.28",
                "facecolor": "white",
                "edgecolor": "#6b7c85",
            },
            zorder=5,
        )

    # Incoming absorbed sunlight terminates at the surface.
    _arrow(
        axis,
        (0.02, 1.04),
        (0.06, 0.20),
        "#e0a800",
        r"$S_0(1-\alpha)/4$",
        result.absorbed_solar_radiation,
        label_x=0.025,
        label_y=0.99,
    )

    # Convection moves energy upward sequentially.
    _arrow(
        axis,
        (0.16, 0.225),
        (0.16, 0.395),
        "#b24b3f",
        r"$H_S$",
        result.surface_convective_flux,
        label_x=0.18,
        linestyle="--",
        fontsize=8.5,
    )
    _arrow(
        axis,
        (0.16, 0.605),
        (0.16, 0.775),
        "#b24b3f",
        r"$H_L$",
        result.lower_atmosphere_convective_flux,
        label_x=0.18,
        linestyle="--",
        fontsize=8.5,
    )

    radiation_color = "#654b8b"
    # Surface emission.
    _arrow(
        axis,
        (0.46, 0.225),
        (0.46, 0.395),
        radiation_color,
        r"$\sigma T_S^4$",
        result.surface_emission,
        label_x=0.48,
        fontsize=8.5,
    )
    # Lower-layer emission is equal upward and downward.
    _arrow(
        axis,
        (0.72, 0.395),
        (0.72, 0.225),
        radiation_color,
        r"$\epsilon_L\sigma T_L^4$",
        result.lower_atmosphere_emission,
        label_x=0.95,
        label_ha="right",
        fontsize=8.5,
    )
    _arrow(
        axis,
        (0.46, 0.605),
        (0.46, 0.775),
        radiation_color,
        r"$\epsilon_L\sigma T_L^4$",
        result.lower_atmosphere_emission,
        label_x=0.48,
        fontsize=8.5,
    )
    # Upper-layer emission is equal upward and downward.
    _arrow(
        axis,
        (0.72, 0.775),
        (0.72, 0.605),
        radiation_color,
        r"$\epsilon_U\sigma T_U^4$",
        result.upper_atmosphere_emission,
        label_x=0.95,
        label_ha="right",
        fontsize=8.5,
    )
    _arrow(
        axis,
        (0.72, 0.985),
        (0.72, 1.07),
        radiation_color,
        r"$\epsilon_U\sigma T_U^4$",
        result.upper_atmosphere_emission,
        label_x=0.95,
        label_ha="right",
        fontsize=8.5,
    )

    axis.text(
        0.46,
        1.055,
        f"OLR = {result.outgoing_longwave_radiation:.1f} W m⁻²",
        ha="center",
        va="bottom",
        fontsize=10.5,
        weight="bold",
        color="#24343d",
    )
    figure.tight_layout(pad=0.6)
    return figure
