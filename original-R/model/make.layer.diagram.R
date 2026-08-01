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

