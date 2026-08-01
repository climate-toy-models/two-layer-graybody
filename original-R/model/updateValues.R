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

