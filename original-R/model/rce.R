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