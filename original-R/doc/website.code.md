### How this website works (including all the code!)

This website is controlled using the [R](http://www.r-project.org) package 
"[shiny](http://www.rstudio.com/shiny/)." 
There are four important components:

* The user interface ([ui.R](#ui.R)) that controls the sliders and passes inputs to the model
* The "server" ([server.R](#server.R)) that responds to user interface events in the web browser
* A very simple energy balance model ([rce.R](#rce.R)) that does the calculations
* A somewhat longer program that draws ([make.layer.diagram.R](#make.layer.diagram.R))
 and updates ([updateValues.R](#updateValues.R)) the diagram
 
Scroll down or click links in the list above to read all about it! 

*****************

<a name= ui.R></a>
#### This is the user interface that actually controls this website
**ui.R:**

	library(shiny)
  library(markdown)
  library(knitr)
  
  # Define UI for slider demo application
  shinyUI(pageWithSidebar(
  
    #  Application title
    headerPanel("2-Layer Atmosphere with Solar, Longwave, & Convection"),
    
    # Sidebar with sliders that adjust layer properties
    sidebarPanel(
      img(src='model.png',align='left'),
      h4('Adjust Layer Properties'),  
      
      wellPanel(
        h4('Upper Atmosphere'),
        sliderInput("eps2", "Emissivity of Upper Atmosphere", 
                    min = 0.01, max = 1, value = 0.5, step= 0.01)
      ),
      
      wellPanel(
        h4('Lower Atmosphere'),
        sliderInput("H2", "Convective Heat Flux from Lower to Upper Atmosphere (W/m2)", 
                    min = 0, max = 200, value = 0, step=10),
        sliderInput("eps1", "Emissivity of Lower Atmosphere", 
                    min = 0.01, max = 1, value = 0.5, step= 0.01)
  
      ),
  
      wellPanel(
        h4('Surface'),
        sliderInput("H1", "Convective Heat Flux from Surface to Lower Atmosphere (W/m2)", 
                    min = 0, max = 200, value = 0, step=10),
        sliderInput("albedo", "Planetary Albedo", 
                    min = 0.05, max = 0.9, value = 0.3, step=0.01)
      ),
    
      wellPanel(
        sliderInput("solar", "Solar Constant (W/m2)", 
                    min = 800, max = 1500, value = 1368, step=10),
        radioButtons("units", "Temperature Units:",
                     c("Kelvin" = "Kelvin",
                       "Celsius" = "Celsius",
                       "Fahrenheit" = "Fahrenheit"))
        
      )
      
    ),
    
     # Main panel consists of a tabset displays model output or model description
     mainPanel(
       tabsetPanel(
         tabPanel("Profile", 
                  h3("A simple model of vertical heat transfer and temperature 
                     in the Earth's climate system"),
                  plotOutput("profile"),
                  tags$style(type="text/css", ".tab-content { overflow: visible !important; }")),
         tabPanel("Diagram", 
                  h3("A simple model of vertical heat transfer and temperature 
                     in the Earth's climate system"),
                  plotOutput("diagram"),
                  tags$style(type="text/css", ".tab-content { overflow: visible !important; }")),
         tabPanel("Description", 
                  includeMarkdown('doc/model.description.md')),
         tabPanel("Physics", 
                  includeHTML('doc/physics.html')),
         tabPanel("Website Code",
                  includeMarkdown('doc/website.code.md'))
       )
    )
  ))
	

**********
	
<a name= server.R></a>
#### Here is the server module

**server.R:**

  library(shiny)
  
  # Source required R scripts
  source('model/rce.R')        
  source('model/temp.profile.R')
  source('model/updateValues.R')        
  
  shinyServer(function(input, output) {
    
    # Run model and store results in list "modelOutput"
    modelOutput <- reactive(rce(solar=input$solar, albedo=input$albedo, 
                                eps1=input$eps1, eps2=input$eps2, 
                                Hs=input$H1, HL=input$H2))
    
    # Draw an annotated diagram of the model output
    output$diagram <- renderPlot({
      source('model/make.layer.diagram.R')    
      updateValues(modelOutput())
    }, height=600)
    
    # Make a simple line plot of temperature vs height
    output$profile <- renderPlot(temp.profile(modelOutput(),units=input$units),
                                 height=800, width=500)
  })


************

<a name= rce.R></a>
#### This is the radiative-convective model that solves the heat balance of the 2-layer model

**rce.R:**

  rce = function (solar=1367., albedo=0.3, eps1=0.5, eps2=0.5, Hs=50., HL=50.){
  
    # solar     Solar constant at top of atmosphere (W/m^2)
    # albedo    Shortwave albedo of planet
    # eps1 			emissivity of lower atmosphere
    # eps2			emissivity of upper atmosphere
    # Hs				convective heat flux from surface to lower atmosphere (W/m^2)
    #	HL				convective heat flux from lower to upper atmosphere (W/m^2)
    
    sigma <- 5.67e-8  # Stefan-Boltzmann constant (W m^-2 K^-4)
    
    # Post-albedo solar power to heat the surface
    S <- solar/4*(1-albedo)
    
    # transfer matrix contains the energy budget coefficients for sfc and each layer
    transfer <- matrix(c(-1. , eps1, (1.-eps1)*eps2, 
                         eps1, -2.*eps1 , eps1*eps2,  
                         (1.-eps1)*eps2 , eps1*eps2 , -2.*eps2),
                       byrow=TRUE, nrow=3)
    
  
    # Right-hand-side vector in the energy budget equations      
    rhs <- matrix(c((Hs-S)/sigma , (HL-Hs)/sigma , -HL/sigma))
  
    # Solve planetary energy budget
    temps4 <- solve(transfer, rhs)  # invert matrix A and multiply by vector from right-hand-side
    
    # Extract temperatures by taking fourth root of each element of solution vector 
    Ts <- temps4[1]^.25     
    T1 <- temps4[2]^.25
    T2 <- temps4[3]^.25
    
    # Compute OLR at TOA
    olr <- sigma*(Ts^4*(1-eps1)*(1-eps2) + eps1*T1^4*(1-eps2) + eps2*T2^4)
    
    # return all the needed information to the calling function
    return(list(Tsfc=Ts, Tlower=T1, Tupper=T2, outgoing.longwave=olr, 
                solar=solar, albedo=albedo, solar.absorbed=S,
                emissivity.lower=eps1, emissivity.upper=eps2,
                convec.surface=Hs, convec.lower=HL,
                emission.surface=sigma*Ts^4,
                emission.lower=eps1*sigma*T1^4,
                emission.upper=eps2*sigma*T2^4))
  }


<a name= temp.profile.R></a>
#### This is the code that draws the vertical temperature profile

**temp.profile.R:**

    temp.profile <- function(rce.output, units='Kelvin'){
    
    # Make a simple plot of temperature (on the x-axis) vs height (on the y-axis)
    # using the results of the radiative-convective equilibrium model
    
    attach(rce.output)
    
    # Convert temperatures to Celsius or Fahrenheit if requested
    if (units=='Celsius'){
      Tsfc <- Tsfc - 273.15
      Tlower <- Tlower - 273.15
      Tupper <- Tupper - 273.15
    } else if (units=='Fahrenheit') {
      Tsfc <- 1.8 * (Tsfc - 273.15) + 32.
      Tlower <- 1.8 * (Tlower - 273.15) + 32.
      Tupper <- 1.8 * (Tupper - 273.15) + 32.
    }
    
    # Draw the line connecting the temperatures at each height
    plot(c(Tsfc, Tlower, Tupper), 1:3, type='b', col='red',lwd=6, axes=FALSE,
         main='Temperature Profile', xlab=units, ylab='Level',
         cex.main=1.8, cex.axis=1.3, cex.lab=1.4)
    
    # Draw and label the temperature (x) axis
    axis(1)
    
    # Draw and label the height (y) axis
    axis(2, at=1:3,labels=c('Surface','Lower','Upper'),cex.axis=1.3)
    
    # Draw a box around the plot
    box(lwd=3)
    
    detach(rce.output)
  }

**************

<a name= make.layer.diagram.R></a>
#### This is the code that draws the nice interactive diagram on the main panel
It uses the [R](http://www.r-project.org) package "diagram."

**make.layer.diagram.R:**

  library(diagram)
  # Draw the base diagram
  
  surface.emission.pos <- 0.9
  lower.emission.pos <- 0.8
  upper.emission.pos <- 0.9
  convec.pos <- 0.17
  layer.name.pos <- 0.35
  solar.pos <- 0.1
  box.pos <- 0.5
  temp.pos <- 0.6
  
  upper.height=0.84  # midpoint height of the upper box.
  lower.height=0.44  # midpoint height of the lower box.
  surface.height=0.04  # midpoint height of the surface box.
  
  upper.color = 'dodger blue'
  lower.color = 'light blue'
  surface.color = 'light green'
  
  # Set plot margins
  bottomMargin <- 0.02
  leftMargin <- 0.1
  topMargin <- 0.1
  rightMargin <- 0.1
  par(mfrow=c(1,1), mar=c(bottomMargin,leftMargin,topMargin,rightMargin), oma=c(0,0,0,0))
  
  radx=0.47	#horizontal radius of the boxes
  rady=0.12	#vertical radius of the boxes
  lwd=2	#line width of line surrounding the box.
  shadow.size=.004	#relative size of shadow.
  arrow.thickness <- 5
  
  ######################
  # Draw the diagram
    
  # Open a new plot window
  openplotmat(xlim = c(-0.1, 1.1))
  
  # Draw the incoming radiation from the Sun
  straightarrow(c(0.05,1.1),c(solar.pos,surface.height+rady*1.12), 
                lcol='yellow', arr.pos=1,
                endhead=TRUE, lwd=3*arrow.thickness, arr.width=1)
  textplain(c(0.05,1.02), lab=expression(over(S[0],4) * (1-alpha) == phantom(0)), cex=1.2)
  
  # Draw three boxes representing upper & lower atmosphere plus surface
  shadowbox(box.type='rect', c(box.pos,upper.height), radx, rady=rady, lwd=lwd, 
            shadow.size=shadow.size,  box.col = upper.color)
  shadowbox(box.type='rect', c(box.pos,lower.height), radx, rady=rady, lwd=lwd, 
            shadow.size=shadow.size,  box.col = lower.color)
  shadowbox(box.type='rect', c(box.pos,surface.height), radx, rady=rady, lwd=lwd, 
            shadow.size=shadow.size,  box.col = surface.color)
  
  # Label the three boxes with their names
  textplain(c(layer.name.pos,upper.height),  adj=c(0.5,0.5), 
           lab = c('Upper','Atmosphere'), cex=1.5)
  textplain(c(layer.name.pos,lower.height),  adj=c(0.5,0.5), 
           lab = c('Lower', 'Atmosphere'), cex=1.5)
  textplain(c(layer.name.pos,surface.height),  adj=c(0.5,0.5), 
            lab = 'Surface', cex=1.5)
  
  # Convective heat flux (thermals) from surface to lower atmosphere
  textplain(c(convec.pos,lower.height+rady/3), lab='convect', cex=1.5, adj=c(0.5,0.5))
  straightarrow(c(convec.pos,lower.height+rady/2), 
                c(convec.pos,upper.height-rady), arr.pos=1,
                endhead=TRUE, lwd=arrow.thickness)
  
  # Convective heat flux (thermals) from lower to upper atmosphere
  textplain(c(convec.pos,surface.height+rady/3), lab='convect', cex=1.5, adj=c(0.5,0.5))
  straightarrow(c(convec.pos,surface.height+rady/2), 
                c(convec.pos,lower.height-rady), arr.pos=1,
                endhead=TRUE, lwd=arrow.thickness)
  
  # Radiation emitted from upper to lower
  textplain(c(upper.emission.pos,upper.height), cex=1.5,
            lab=expression(epsilon[u]*sigma*T[u]^4))
  straightarrow(c(upper.emission.pos,upper.height-rady/2), 
                c(upper.emission.pos,lower.height+rady), arr.pos=1,
                endhead=TRUE, lwd=arrow.thickness)
  
  # Radiation emitted from upper to space
  straightarrow(c(upper.emission.pos,upper.height+rady/2), 
                c(upper.emission.pos,upper.height+2.*rady), arr.pos=1,
                endhead=TRUE, lwd=arrow.thickness)
  
  # Radiation emitted from lower to surface
  textplain(c(lower.emission.pos,lower.height), cex=1.5,
            lab=expression(epsilon[L]*sigma*T[L]^4))
  straightarrow(c(lower.emission.pos,lower.height-rady/2), 
                c(lower.emission.pos,surface.height+rady), arr.pos=1,
                endhead=TRUE, lwd=arrow.thickness)
  
  # Radiation from lower to upper
  straightarrow(c(lower.emission.pos,lower.height+rady/2), 
                c(lower.emission.pos,upper.height-rady), arr.pos=1,
                endhead=TRUE, lwd=arrow.thickness)
  
  # Radiation emitted from surface to lower
  textplain(c(surface.emission.pos,surface.height), cex=1.5,
            lab=expression(sigma*T[s]^4))
  straightarrow(c(surface.emission.pos,surface.height+rady/2), 
                c(surface.emission.pos,lower.height-rady), arr.pos=1,
                endhead=TRUE, lwd=arrow.thickness)
  
  # Add temperature labels in white rectangles
  # Add the temperatures
  textrect(c(temp.pos, upper.height), 0.10, rady=0.05, shadow.size=0, 
           lab=expression(T[u] == phantom(0) ), adj=c(1,0.5), cex=1.3)
  textrect(c(temp.pos, lower.height), 0.10, rady=0.05, shadow.size=0, 
           lab=expression(T[L] == phantom(0) ), adj=c(1.,0.5), cex=1.3)
  textrect(c(temp.pos, surface.height), 0.10, rady=0.05, shadow.size=0, 
           lab=expression(T[s] == phantom(0) ), adj=c(1.,0.5), cex=1.3)
  

**************

#### This code adds the model values to the diagram {#updateValues.R}

  updateValues = function(output){
  
  # Add the values of each temperature
  textrect(c(temp.pos+0.04, upper.height), 0.04, rady=0.04, shadow.size=0, 
           lab=format(output$Tupper,digits=4), lcol="white", cex=1.5)
  textrect(c(temp.pos+0.04, lower.height), 0.04, rady=0.04, shadow.size=0, 
           lab=format(output$Tlower,digits=4), lcol="white", cex=1.5)
  textrect(c(temp.pos+0.04, surface.height), 0.04, rady=0.04, shadow.size=0, 
           lab=format(output$Tsfc,digits=4), lcol="white", cex=1.5)
  
  # Add the values of the convective heat fluxes
  textrect(c(convec.pos+0.06, 0.5*(upper.height+lower.height)), 
           0.05, rady=0.04, shadow.size=0,  cex=1.5,
           lab=format(output$convec.lower,digits=4), lcol="white")
  textrect(c(convec.pos+0.06, 0.5*(surface.height+lower.height)), 
           0.05, rady=0.04, shadow.size=0, cex=1.5,
           lab=format(output$convec.surface,digits=4), lcol="white")
  
  # Add the values of the radiative heat fluxes
  textrect(c(surface.emission.pos+0.06, 0.5*(surface.height+lower.height)), 
           0.05, rady=0.04, shadow.size=0, cex=1.5,
           lab=format(output$emission.surface,digits=4), lcol="white")
  textrect(c(lower.emission.pos-0.06, 0.5*(surface.height+lower.height)), 
           0.05, rady=0.04, shadow.size=0, cex=1.5,
           lab=format(output$emission.lower,digits=4), lcol="white")
  textrect(c(lower.emission.pos-0.06, 0.5*(upper.height+lower.height)), 
           0.05, rady=0.04, shadow.size=0, cex=1.5,
           lab=format(output$emission.lower,digits=4), lcol="white")
  textrect(c(upper.emission.pos+0.06, 0.5*(upper.height+lower.height)), 
           0.05, rady=0.04, shadow.size=0, cex=1.5,
           lab=format(output$emission.upper,digits=4), lcol="white")
  textrect(c(upper.emission.pos+0.06, 1.01), 
           0.05, rady=0.04, shadow.size=0, cex=1.5,
           lab=format(output$emission.upper,digits=4), lcol="white")
  textrect(c(convec.pos-0.03, 1.02), 
           0.05, rady=0.04, shadow.size=0, cex=1.3,
           lab=format(output$solar.absorbed,digits=4), lcol="white")
  }

**************
