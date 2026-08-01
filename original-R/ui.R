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
