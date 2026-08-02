"""Interactive Python/Shiny interface for the two-layer atmosphere model."""

import re
from pathlib import Path

from shiny import App, Inputs, Outputs, Session, reactive, render, ui

from model.plots import make_layer_diagram, make_temperature_profile
from model.rce import RCEOutput, calculate_rce


APP_DIRECTORY = Path(__file__).resolve().parent
PROJECT_DIRECTORY = APP_DIRECTORY.parent


def _read_markdown(path: Path) -> str:
    """Read teaching text kept with the scientific baseline."""

    return path.read_text(encoding="utf-8")


DESCRIPTION = """
## A simple model of vertical heat transfer

This teaching model represents Earth's surface and two atmospheric layers. The
atmosphere is transparent to sunlight, so absorbed solar radiation warms the
surface. Energy then moves upward through thermal radiation and prescribed
convective heat fluxes.

Use the controls to explore how emissivity, convection, sunlight, and albedo
affect equilibrium temperatures. The sliders enforce a physically consistent
sequence: the surface cannot convect more energy than the planet absorbs, and
the lower atmosphere cannot convect upward more energy than it receives from
the surface.

The model solves three simultaneous energy-balance equations for three
temperatures. The **Physics** tab develops those equations in detail.
"""

PHYSICS_SOURCE = _read_markdown(
    PROJECT_DIRECTORY / "original-R" / "doc" / "physics.md"
).replace(
    '<img src="../www/model.png" alt="diagram" style="width: 250px;" align="left"/>',
    "",
).replace(
    'To see how easy this is to set up and solve in [R](http://www.r-project.org), see the "Website Code" tab to the right!',
    "The numerical implementation and its tests are maintained in the project repository.",
)


def _preserve_display_math(markdown: str) -> str:
    """Keep multiline TeX intact while the surrounding Markdown is parsed."""

    def display_block(match: re.Match[str]) -> str:
        # A blank line inside a raw HTML block makes the Markdown parser insert
        # paragraph tags into the TeX. Collapse ordinary whitespace while
        # preserving TeX commands such as ``\\`` before MathJax sees it.
        tex = " ".join(match.group(1).split())
        return f'<div class="math-display">\\[{tex}\\]</div>'

    return re.sub(
        r"\$\$(.*?)\$\$",
        display_block,
        markdown,
        flags=re.DOTALL,
    )


PHYSICS = _preserve_display_math(PHYSICS_SOURCE)

APP_STYLES = """
body { background: #f5f7f8; color: #24343d; }
.navbar-brand { font-weight: 650; }
.sidebar { background: #eef3f5 !important; }
.control-section {
  background: white;
  border: 1px solid #dce5e9;
  border-radius: 0.7rem;
  margin-bottom: 0.85rem;
  padding: 0.85rem 0.9rem 0.35rem;
}
.control-section h5 { color: #34515e; font-weight: 700; margin-bottom: 0.8rem; }
.teaching-copy { max-width: 860px; line-height: 1.65; padding: 1rem 0.5rem; }
.math-display { max-width: 100%; overflow-x: auto; padding: 0.5rem 0; }
.plot-card { min-height: 680px; }
.flux-note { color: #52636d; font-size: 0.88rem; margin-top: -0.25rem; }
"""

MATHJAX_CONFIGURATION = r"""
window.MathJax = {
  tex: {
    inlineMath: [['$', '$'], ['\\(', '\\)']],
    displayMath: [['$$', '$$'], ['\\[', '\\]']]
  }
};
"""


controls = ui.sidebar(
    ui.div(
        ui.h5("Upper atmosphere"),
        ui.input_slider(
            "upper_emissivity",
            "Emissivity",
            min=0.01,
            max=1.0,
            value=0.5,
            step=0.01,
        ),
        class_="control-section",
    ),
    ui.div(
        ui.h5("Lower atmosphere"),
        ui.input_slider(
            "lower_flux",
            "Convective heat flux to upper atmosphere (W/m²)",
            min=0,
            max=0,
            value=0,
            step=1,
        ),
        ui.input_slider(
            "lower_emissivity",
            "Emissivity",
            min=0.01,
            max=1.0,
            value=0.5,
            step=0.01,
        ),
        class_="control-section",
    ),
    ui.div(
        ui.h5("Surface and sunlight"),
        ui.input_slider(
            "surface_flux",
            "Convective heat flux to lower atmosphere (W/m²)",
            min=0,
            max=239.4,
            value=0,
            step=1,
        ),
        ui.p(
            "Convective limits follow the available absorbed solar energy.",
            class_="flux-note",
        ),
        ui.input_slider(
            "planetary_albedo",
            "Planetary albedo",
            min=0.05,
            max=0.9,
            value=0.3,
            step=0.01,
        ),
        ui.input_slider(
            "solar_constant",
            "Solar constant (W/m²)",
            min=800,
            max=1500,
            value=1368,
            step=10,
        ),
        class_="control-section",
    ),
    ui.input_radio_buttons(
        "temperature_units",
        "Temperature units",
        choices=["Kelvin", "Celsius", "Fahrenheit"],
        selected="Kelvin",
    ),
    width=320,
    open="desktop",
)


app_ui = ui.page_navbar(
    ui.nav_panel(
        "Profile",
        ui.card(
            ui.card_header("Equilibrium temperature profile"),
            ui.output_plot("temperature_profile", height="630px"),
            class_="plot-card",
        ),
    ),
    ui.nav_panel(
        "Diagram",
        ui.card(
            ui.card_header("Temperatures and vertical energy fluxes"),
            ui.output_plot("layer_diagram", height="700px"),
            class_="plot-card",
        ),
    ),
    ui.nav_panel("Description", ui.div(ui.markdown(DESCRIPTION), class_="teaching-copy")),
    ui.nav_panel("Physics", ui.div(ui.markdown(PHYSICS), class_="teaching-copy")),
    title="Two-Layer Atmosphere",
    window_title="Two-Layer Atmosphere Teaching Model",
    sidebar=controls,
    fillable=False,
    header=ui.TagList(
        ui.tags.style(APP_STYLES),
        ui.tags.script(ui.HTML(MATHJAX_CONFIGURATION)),
        ui.tags.script(
            src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js",
            **{"defer": "defer"},
        ),
    ),
)


def server(input: Inputs, output: Outputs, session: Session) -> None:
    """Connect inputs, the numerical model, and the two plots."""

    @reactive.calc
    def absorbed_solar_radiation() -> float:
        return round(
            input.solar_constant() / 4.0 * (1.0 - input.planetary_albedo()),
            2,
        )

    @reactive.effect
    def _update_convective_limits() -> None:
        solar_limit = absorbed_solar_radiation()
        surface_flux = min(input.surface_flux(), solar_limit)
        lower_flux = min(input.lower_flux(), surface_flux)
        ui.update_slider(
            "surface_flux",
            max=solar_limit,
            value=surface_flux,
            session=session,
        )
        ui.update_slider(
            "lower_flux",
            max=surface_flux,
            value=lower_flux,
            session=session,
        )

    @reactive.calc
    def model_result() -> RCEOutput:
        # Clamp inside the calculation as well as in the browser. Input updates
        # are asynchronous, so this prevents a transient invalid calculation.
        solar_limit = absorbed_solar_radiation()
        surface_flux = min(input.surface_flux(), solar_limit)
        lower_flux = min(input.lower_flux(), surface_flux)
        return calculate_rce(
            solar_constant=input.solar_constant(),
            planetary_albedo=input.planetary_albedo(),
            lower_atmosphere_emissivity=input.lower_emissivity(),
            upper_atmosphere_emissivity=input.upper_emissivity(),
            surface_convective_flux=surface_flux,
            lower_atmosphere_convective_flux=lower_flux,
        )

    @output
    @render.plot(alt="Equilibrium temperatures at the surface and two atmospheric layers")
    def temperature_profile():
        return make_temperature_profile(model_result(), input.temperature_units())

    @output
    @render.plot(alt="Diagram of temperatures and vertical energy fluxes")
    def layer_diagram():
        return make_layer_diagram(model_result(), input.temperature_units())


app = App(app_ui, server)
