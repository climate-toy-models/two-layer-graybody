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

  if (any(!is.finite(c(solar, albedo, eps1, eps2, Hs, HL)))) {
    stop("All model inputs must be finite numbers.")
  }
  if (solar <= 0 || albedo < 0 || albedo >= 1) {
    stop("Solar constant and albedo do not produce a physical solar input.")
  }
  if (eps1 <= 0 || eps1 > 1 || eps2 <= 0 || eps2 > 1) {
    stop("Atmospheric emissivities must be greater than 0 and no more than 1.")
  }
  if (Hs < 0 || Hs > S) {
    stop("Surface convective flux must be between 0 and absorbed solar radiation.")
  }
  if (HL < 0 || HL > Hs) {
    stop("Lower-atmosphere convective flux must be between 0 and the surface convective flux.")
  }
  
  # transfer matrix contains the energy budget coefficients for sfc and each layer
  transfer <- matrix(c(-1. , eps1, (1.-eps1)*eps2, 
                       eps1, -2.*eps1 , eps1*eps2,  
                       (1.-eps1)*eps2 , eps1*eps2 , -2.*eps2),
                     byrow=TRUE, nrow=3)
  

  # Right-hand-side vector in the energy budget equations      
  rhs <- matrix(c((Hs-S)/sigma , (HL-Hs)/sigma , -HL/sigma))

  # Solve planetary energy budget
  temps4 <- solve(transfer, rhs)  # invert matrix A and multiply by vector from right-hand-side

  if (any(!is.finite(temps4)) || any(temps4 <= 0)) {
    stop("The selected inputs do not produce finite, positive equilibrium temperatures.")
  }
  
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
