library(shiny)

# Source required R scripts
source('model/rce.R')        
source('model/temp.profile.R')
source('model/updateValues.R')        

shinyServer(function(input, output, session) {

  # Convective heat is redistributed solar energy in this model. Keep the
  # controls inside the sequential energy-flow region
  #
  #   0 <= H2 <= H1 <= absorbed solar radiation.
  #
  # Clamp current values as well as changing the displayed maxima when albedo
  # rises or the solar constant falls.
  absorbedSolar <- reactive(input$solar / 4 * (1 - input$albedo))

  observeEvent(absorbedSolar(), {
    solarLimit <- absorbedSolar()
    surfaceFlux <- min(input$H1, solarLimit)
    lowerFlux <- min(input$H2, surfaceFlux)

    updateSliderInput(session, "H1", max=solarLimit, value=surfaceFlux)
    updateSliderInput(session, "H2", max=surfaceFlux, value=lowerFlux)
  })

  observeEvent(input$H1, {
    lowerLimit <- min(input$H1, absorbedSolar())
    updateSliderInput(session, "H2", max=lowerLimit,
                      value=min(input$H2, lowerLimit))
  })
  
  # Run model and store results in list "modelOutput"
  modelOutput <- reactive({
    # Use clamped values here too, so a solar-control change cannot send one
    # transient, out-of-range calculation while the browser updates sliders.
    surfaceFlux <- min(input$H1, absorbedSolar())
    lowerFlux <- min(input$H2, surfaceFlux)
    rce(solar=input$solar, albedo=input$albedo,
        eps1=input$eps1, eps2=input$eps2,
        Hs=surfaceFlux, HL=lowerFlux)
  })
  
  # Draw an annotated diagram of the model output
  output$diagram <- renderPlot({
    source('model/make.layer.diagram.R')    
    updateValues(modelOutput())
  }, height=600)
  
  # Make a simple line plot of temperature vs height
  output$profile <- renderPlot(temp.profile(modelOutput(),units=input$units),
                               height=800, width=500)
})
