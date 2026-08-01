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
