### MODEL DESCRIPTION

This is a very simple model of vertical energy transfer and temperatures in the Earth system, intended to be used for teaching and learning about weather and climate.  

There are two layers of atmosphere and a single layer of surface. The atmosphere is
perfectly transparent to solar radiation, so sunshine warms the surface directly without
changing the atmosphere. The warm surface then transfers heat to the overlying atmosphere
both by radiation of (thermal) infrared radiation and by upward convective heat flux.

The user can use the sliders at left to manipulate the absorptivity/emissivity of each 
atmospheric layer, the amount of convective heat flux transferred at each level, the 
intensity of solar radiation, and the albedo of the planet. You can read about how the website works by selecting the tab "Website Code" to the right of this tab in your browser.

The diagram on the right shows the resulting temperature of the surface and each layer of 
the atmosphere as well as the magnitude of each heat transfer in Watts per square meter.
The diagram updates automatically every time the setting are changed.

The model consists of three equations (conservation of energy in each layer) in three 
unknowns (the three temperatures). You can read more about the underlying physics of this simple energy balance model by viewing the "**Physics**" tab to the right of this one.

The program that does the calculation is very simple, and the code that controls this website is surprisingly simple too! It is all written in the programming language [R](http://www.r-project.org). You can read all about it on the "**Website Code**" tab to the right. 