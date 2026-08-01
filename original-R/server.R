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
