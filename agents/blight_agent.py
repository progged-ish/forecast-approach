"""
B.L.I.G.H.T. - Blizzard Logic & Ice Gathering Heuristic Tracker
Specialized sub-agent for heavy snowfall analysis in the V.I.L.E. framework.

Focus Parameters:
- Dendritic Growth Zone (DGZ: -12°C to -18°C)
- Vertical velocity (omega) intersection with DGZ
- 850-700mb and 700-500mb frontogenesis
- Equivalent Potential Vorticity (EPV) for CSI
- Warm nose absence (> 0°C aloft)
- Snow-to-Liquid Ratio (SLR: 15:1 to 20:1+ for optimal DGZ)
- Snow banding potential

Output: Heavy snow accumulation rates with banding warnings
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class BLIGHTInput:
    """Input data structure for B.L.I.G.H.T. analysis."""
    dgz_temp_min_c: float  # Minimum temperature in DGZ layer (°C)
    dgz_temp_max_c: float  # Maximum temperature in DGZ layer (°C)
    omega_500mb_pa_s: float  # Vertical velocity at 500mb in Pa/s (negative = ascent)
    frontogen_850_700mb_k_100km_3h: float  # 850-700mb frontogenesis in K/100km/3h
    frontogen_700_500mb_k_100km_3h: float  # 700-500mb frontogenesis in K/100km/3h
    epv_csi_pvu: float  # Equivalent Potential Vorticity for CSI in PVU
    warm_nose_max_temp_c: float  # Maximum temperature in warm nose layer (°C)
    sfc_temp_c: float  # Surface temperature (°C)
    # Optional parameters
    snow_ice_ratio: Optional[float] = None  # Observed snow-to-liquid ratio
    wind_speed_kt: Optional[float] = None  # Wind speed for drifting considerations
    instability_index: Optional[float] = None  # Elevated convection indicator
    moisture_depth_m: Optional[float] = None  # Depth of moist layer in meters


@dataclass
class BLIGHTOutput:
    """Output data structure from B.L.I.G.H.T. analysis."""
    snow_rate_mm_hr: float  # Snow accumulation rate in mm/hr (water equivalent)
    snow_rate_in_hr: float  # Snow accumulation rate in inches/hr (water equivalent)
    dgz_overlap_factor: float  # How well omega overlaps with DGZ (0-1)
    frontogen_contribution: float  # Frontogenesis contribution to snow rate
    csi_contribution: float  # CSI/SLIDE contribution to snow rate
    warm_nose_inhibition: float  # Inhibition from warm nose (0-1)
    slr_estimate: float  # Estimated Snow-to-Liquid Ratio
    banding_potential: float  # Snow banding potential (0-1)
    confidence: float = 0.0    # Confidence in the assessment (0.0 to 1.0)
    analysis_notes: str = ""   # Additional analysis details


class BLIGHTAgent:
    """
    B.L.I.G.H.T. - Blizzard Logic & Ice Gathering Heuristic Tracker
    Specialized agent for heavy snowfall analysis.
    """

    def __init__(self):
        self.agent_name = "B.L.I.G.H.T."
        self.threat_domain = "Heavy Snowfall"
        logger.info(f"Initialized {self.agent_name} agent")

    def analyze(self, input_data: BLIGHTInput) -> BLIGHTOutput:
        """
        Perform heavy snowfall analysis based on input parameters.

        Args:
            input_data: BLIGHTInput containing atmospheric parameters

        Returns:
            BLIGHTOutput with snow accumulation rates and banding potential
        """
        logger.debug(f"{self.agent_name} analyzing input: {input_data}")

        # Calculate individual contributions
        dgz_factor = self._calculate_dgz_overlap(
            input_data.dgz_temp_min_c, input_data.dgz_temp_max_c,
            input_data.omega_500mb_pa_s
        )
        frontogen_contrib = self._calculate_frontogen_contribution(
            input_data.frontogen_850_700mb_k_100km_3h,
            input_data.frontogen_700_500mb_k_100km_3h
        )
        csi_contrib = self._calculate_csi_contribution(
            input_data.epv_csi_pvu, input_data.omega_500mb_pa_s
        )
        warm_nose_inhib = self._calculate_warm_nose_inhibition(
            input_data.warm_nose_max_temp_c
        )
        slr_est = self._estimate_slr(
            input_data.dgz_temp_min_c, input_data.dgz_temp_max_c,
            input_data.warm_nose_max_temp_c, input_data.moisture_depth_m
        )
        banding_pot = self._calculate_banding_potential(
            input_data.frontogen_850_700mb_k_100km_3h,
            input_data.frontogen_700_500mb_k_100km_3h,
            input_data.wind_speed_kt, input_data.instability_index
        )

        # Base snow rate from DGZ overlap and vertical motion
        base_snow_rate = self._calculate_base_snow_rate(
            dgz_factor, abs(input_data.omega_500mb_pa_s)
        )
        
        # Apply frontogenesis enhancement
        frontogen_enhanced = base_snow_rate * (1.0 + frontogen_contrib * 0.5)
        
        # Apply CSI/SLIDE enhancement
        csi_enhanced = frontogen_enhanced * (1.0 + csi_contrib * 0.3)
        
        # Apply warm nose inhibition (reduces snow efficiency)
        inhibited = csi_enhanced * (1.0 - warm_nose_inhib * 0.7)  # Up to 70% reduction
        
        # Apply snow banding enhancement (can locally double rates)
        banding_enhanced = inhibited * (1.0 + banding_pot * 1.0)  # Up to 100% enhancement
        
        # Convert to mm/hr water equivalent
        snow_rate_mm_hr = banding_enhanced
        
        # Convert to inches/hr water equivalent (1 mm/hr = 0.03937 in/hr)
        snow_rate_in_hr = snow_rate_mm_hr * 0.03937

        # Calculate confidence
        confidence = self._calculate_confidence(input_data)

        # Generate analysis notes
        analysis_notes = self._generate_analysis_notes(
            input_data, dgz_factor, frontogen_contrib, csi_contrib,
            warm_nose_inhib, slr_est, banding_pot, snow_rate_mm_hr
        )

        output = BLIGHTOutput(
            snow_rate_mm_hr=snow_rate_mm_hr,
            snow_rate_in_hr=snow_rate_in_hr,
            dgz_overlap_factor=dgz_factor,
            frontogen_contribution=frontogen_contrib,
            csi_contribution=csi_contrib,
            warm_nose_inhibition=warm_nose_inhib,
            slr_estimate=slr_est,
            banding_potential=banding_pot,
            confidence=confidence,
            analysis_notes=analysis_notes
        )

        logger.info(f"{self.agent_name} analysis complete: Snow rate={snow_rate_mm_hr:.2f} mm/hr")
        return output

    def _calculate_dgz_overlap(self, dgz_min_c: float, dgz_max_c: float,
                              omega_pa_s: float) -> float:
        """Calculate DGZ overlap factor: how well vertical motion overlaps with DGZ."""
        # Ideal DGZ is -12°C to -18°C
        ideal_min, ideal_max = -18.0, -12.0
        
        # Check if DGZ layer overlaps with ideal zone
        overlap_min = max(dgz_min_c, ideal_min)
        overlap_max = min(dgz_max_c, ideal_max)
        
        if overlap_max <= overlap_min:
            # No overlap
            return 0.0
            
        # Calculate overlap fraction
        dgz_range = dgz_max_c - dgz_min_c
        overlap_range = overlap_max - overlap_min
        overlap_fraction = overlap_range / dgz_range if dgz_range > 0 else 0.0
        
        # Vertical motion scaling: stronger ascent = better snow growth
        # Omega negative = ascent, more negative = stronger
        omega_factor = min(abs(omega_pa_s) / 0.5, 1.0)  # Normalize to 0.5 Pa/s as strong
        
        # Combined factor
        return overlap_fraction * omega_factor

    def _calculate_frontogen_contribution(self, frontogen_850_700: float,
                                        frontogen_700_500: float) -> float:
        """Calculate frontogenesis contribution to snow growth."""
        # Frontogenesis enhances lift and moisture convergence
        # Values typically range from 0 to ~20 K/100km/3h
        # Use the stronger of the two layers
        max_frontogen = max(frontogen_850_700, frontogen_700_500)
        
        # Scale: 0 = no contribution, 10 = moderate, 20+ = strong
        if max_frontogen <= 0:
            return 0.0
        elif max_frontogen >= 20:
            return 1.0
        else:
            return max_frontogen / 20.0  # Linear scaling

    def _calculate_csi_contribution(self, epv_pvu: float, omega_pa_s: float) -> float:
        """Calculate CSI/SLIDE contribution from EPV and vertical motion."""
        # Negative EPV indicates potential for CSI/SLIDE (slantwise convection)
        # Strong ascent with negative EPV enhances snow growth
        if epv_pvu >= 0:  # Positive EPV = stable to slantwise convection
            return 0.0
        else:
            # Negative EPV - potential for CSI
            epv_factor = min(abs(epv_pvu) / 2.0, 1.0)  # Normalize to -2 PVU as strong
            omega_factor = min(abs(omega_pa_s) / 0.5, 1.0)  # Ascent enhancement
            return epv_factor * omega_factor

    def _calculate_warm_nose_inhibition(self, warm_nose_temp_c: float) -> float:
        """Calculate inhibition from warm nose (melting layer)."""
        # Warm nose above 0°C melts snow, reducing accumulation
        # Warm nose at or below 0°C = no inhibition
        if warm_nose_temp_c <= 0.0:
            return 0.0  # No warm nose or freezing warm nose
        elif warm_nose_temp_c >= 5.0:
            return 1.0  # Strong warm nose - significant melting
        else:
            # Linear scaling from 0-5°C
            return warm_nose_temp_c / 5.0

    def _estimate_slr(self, dgz_min_c: float, dgz_max_c: float,
                     warm_nose_temp_c: float, moisture_depth_m: Optional[float]) -> float:
        """Estimate Snow-to-Liquid Ratio based on temperature profile."""
        # Base SLR from DGZ temperature
        # Colder DGZ = higher SLR (drier snow)
        dgz_avg_c = (dgz_min_c + dgz_max_c) / 2.0
        
        if dgz_avg_c <= -20:
            base_slr = 25.0  # Very cold = very dry snow
        elif dgz_avg_c <= -15:
            base_slr = 20.0  # Cold = dry snow
        elif dgz_avg_c <= -10:
            base_slr = 15.0  # Optimal DGZ = typical snow
        elif dgz_avg_c <= -5:
            base_slr = 12.0  # Warmer = wetter snow
        else:
            base_slr = 8.0   # Quite warm = very wet snow
            
        # Adjust for warm nose presence (melting and refreezing can affect density)
        if warm_nose_temp_c > 0:
            # Warm nose can increase density through melting/refreezing cycles
            warm_nose_adj = min(warm_nose_temp_c * 0.5, 5.0)  # Up to 5:1 reduction
            base_slr = max(base_slr - warm_nose_adj, 5.0)
            
        # Adjust for moisture depth (deeper moisture = typically warmer profile = lower SLR)
        if moisture_depth_m is not None:
            if moisture_depth_m > 2000:  # Deep moisture
                base_slr = max(base_slr - 3.0, 5.0)
            elif moisture_depth_m > 1500:  # Moderate depth
                base_slr = max(base_slr - 1.5, 5.0)
                
        return base_slr

    def _calculate_banding_potential(self, frontogen_850_700: float,
                                   frontogen_700_500: float,
                                   wind_speed_kt: Optional[float],
                                   instability_index: Optional[float]) -> float:
        """Calculate snow banding potential."""
        # Banding favored by:
        # 1. Strong frontogenesis (especially 700-500mb)
        # 2. Moderate winds (10-25 kt) - not too calm, not too strong
        # 3. Some elevated instability (elevated convection)
        # 4. Stationary or slow-moving baroclinic zone
        
        # Frontogenesis contribution (stronger 700-500mb favors banding)
        frontogen_factor = min(frontogen_700_500 / 15.0, 1.0)  # Normalize to 15
        
        # Wind contribution: optimal 10-25 kt
        if wind_speed_kt is not None:
            if 10 <= wind_speed_kt <= 25:
                wind_factor = 1.0
            elif wind_speed_kt < 10:
                wind_factor = wind_speed_kt / 10.0  # Too calm
            else:  # > 25 kt
                wind_factor = max(0.5, 25.0 / wind_speed_kt)  # Decrease with stronger wind
        else:
            wind_factor = 0.5  # Unknown winds
            
        # Instability contribution: some elevated instability enhances banding
        if instability_index is not None:
            if instability_index > 0:  # Some instability
                instab_factor = min(instability_index / 5.0, 1.0)  # Normalize to 5
            else:  # Stable
                instab_factor = 0.3  # Reduced but not zero
        else:
            instab_factor = 0.5  # Unknown
            
        # Combined potential
        return (frontogen_factor * 0.4 + wind_factor * 0.3 + instab_factor * 0.3)

    def _calculate_base_snow_rate(self, dgz_factor: float, omega_abs: float) -> float:
        """Calculate base snow rate from DGZ overlap and vertical motion."""
        # Empirical relationship: stronger ascent in DGZ = higher snow rates
        # Typical values: 0.1 Pa/s omega ≈ 1 mm/hr snow, 0.5 Pa/s ≈ 5 mm/hr
        base_rate = (omega_abs / 0.1) * dgz_factor * 2.0  # Scaling factor
        return min(base_rate, 20.0)  # Cap at 20 mm/hr water equivalent

    def _calculate_confidence(self, input_data: BLIGHTInput) -> float:
        """Calculate confidence based on data completeness and physical consistency."""
        confidence = 0.6  # Base confidence
        
        # Check for presence of key parameters
        key_params = [
            input_data.dgz_temp_min_c is not None,
            input_data.dgz_temp_max_c is not None,
            input_data.omega_500mb_pa_s is not None,
            input_data.frontogen_850_700mb_k_100km_3h is not None,
            input_data.frontogen_700_500mb_k_100km_3h is not None,
            input_data.epv_csi_pvu is not None,
            input_data.warm_nose_max_temp_c is not None,
            input_data.sfc_temp_c is not None
        ]
        
        key_available = sum(key_params)
        confidence += (key_available / len(key_params)) * 0.3  # Up to 0.3 boost
        
        # Bonus for having observed SLR or moisture depth
        if input_data.snow_ice_ratio is not None:
            confidence += 0.05
        if input_data.moisture_depth_m is not None:
            confidence += 0.05
            
        # Penalty for implausible combinations
        # Example: Surface above freezing but no warm nose is questionable
        if input_data.sfc_temp_c > 2.0 and input_data.warm_nose_max_temp_c <= 0:
            confidence -= 0.2  # Should have warm nose if surface is above freezing
            
        # Example: Strong ascent but no DGZ overlap
        if abs(input_data.omega_500mb_pa_s) > 0.5 and input_data.dgz_temp_min_c > -5:
            confidence -= 0.2  # Strong ascent with warm DGZ is inefficient for snow
            
        return max(0.0, min(confidence, 1.0))

    def _generate_analysis_notes(self, input_data: BLIGHTInput, dgz_factor: float,
                                frontogen_contrib: float, csi_contrib: float,
                                warm_nose_inhib: float, slr_est: float,
                                banding_pot: float, snow_rate_mm_hr: float) -> str:
        """Generate human-readable analysis notes."""
        notes = []
        
        # DGZ assessment
        dgz_avg = (input_data.dgz_temp_min_c + input_data.dgz_temp_max_c) / 2
        if -18 <= input_data.dgz_temp_min_c <= -12 and -18 <= input_data.dgz_temp_max_c <= -12:
            notes.append(f"DGZ ({input_data.dgz_temp_min_c:.0f} to {input_data.dgz_temp_max_c:.0f}°C) is ideally positioned for dendritic growth")
        elif -20 <= input_data.dgz_temp_min_c <= -10 and -20 <= input_data.dgz_temp_max_c <= -10:
            notes.append(f"DGZ ({input_data.dgz_temp_min_c:.0f} to {input_data.dgz_temp_max_c:.0f}°C) is reasonably positioned for snow growth")
        else:
            notes.append(f"DGZ ({input_data.dgz_temp_min_c:.0f} to {input_data.dgz_temp_max_c:.0f}°C) is suboptimal for dendritic growth")
            
        if dgz_factor >= 0.7:
            notes.append(f"Strong DGZ-omega overlap ({dgz_factor:.2f}) - efficient snow growth zone")
        elif dgz_factor >= 0.3:
            notes.append(f"Moderate DGZ-omega overlap ({dgz_factor:.2f}) - some snow growth potential")
        else:
            notes.append(f"Weak DGZ-omega overlap ({dgz_factor:.2f}) - limited snow growth efficiency")
            
        # Frontogenesis assessment
        max_frontogen = max(input_data.frontogen_850_700mb_k_100km_3h,
                           input_data.frontogen_700_500mb_k_100km_3h)
        if max_frontogen >= 15:
            notes.append(f"Strong frontogenesis (max {max_frontogen:.1f}) - enhances lift and moisture convergence")
        elif max_frontogen >= 8:
            notes.append(f"Moderate frontogenesis (max {max_frontogen:.1f}) - some lift enhancement")
        else:
            notes.append(f"Weak frontogenesis (max {max_frontogen:.1f}) - limited lift enhancement")
            
        # CSI/SLIDE assessment
        if input_data.epv_csi_pvu < -1.0:
            notes.append(f"EPV ({input_data.epv_csi_pvu:.1f} PVU) indicates CSI/SLIDE potential - enhances snow growth via slantwise convection")
        elif input_data.epv_csi_pvu < 0:
            notes.append(f"EPV ({input_data.epv_csi_pvu:.1f} PVU) slightly negative - limited CSI potential")
        else:
            notes.append(f"EPV ({input_data.epv_csi_pvu:.1f} PVU) positive - stable to slantwise convection")
            
        # Warm nose assessment
        if input_data.warm_nose_max_temp_c <= 0:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) at or below freezing - no melting inhibition")
        elif input_data.warm_nose_max_temp_c <= 2.0:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) slightly above freezing - minimal melting")
        elif input_data.warm_nose_max_temp_c <= 4.0:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) moderate - some melting and refreezing possible")
        else:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) significant - substantial melting likely")
            
        # SLR assessment
        if slr_est >= 20:
            notes.append(f"Estimated SLR {slr_est:.1f}:1 - very dry, fluffy snow expected")
        elif slr_est >= 15:
            notes.append(f"Estimated SLR {slr_est:.1f}:1 - dry snow favorable for accumulation")
        elif slr_est >= 10:
            notes.append(f"Estimated SLR {slr_est:.1f}:1 - moderate density snow")
        else:
            notes.append(f"Estimated SLR {slr_est:.1f}:1 - wet, heavy snow expected")
            
        # Banding assessment
        if banding_pot >= 0.7:
            notes.append(f"High banding potential ({banding_pot:.2f}) - expect localized heavy snow bands")
        elif banding_pot >= 0.4:
            notes.append(f"Moderate banding potential ({banding_pot:.2f}) - some banding possible")
        else:
            notes.append(f"Low banding potential ({banding_pot:.2f}) - more uniform snow distribution expected")
            
        # Snow rate assessment
        if snow_rate_mm_hr >= 10:
            notes.append(f"Heavy snow rate: {snow_rate_mm_hr:.1f} mm/hr water equivalent - rapid accumulation expected")
        elif snow_rate_mm_hr >= 5:
            notes.append(f"Moderate snow rate: {snow_rate_mm_hr:.1f} mm/hr water equivalent - steady accumulation")
        elif snow_rate_mm_hr >= 1:
            notes.append(f"Light snow rate: {snow_rate_mm_hr:.1f} mm/hr water equivalent - slow accumulation")
        else:
            notes.append(f"Very light snow rate: {snow_rate_mm_hr:.1f} mm/hr water equivalent - minimal accumulation")
            
        return "; ".join(notes)

    def get_agent_info(self) -> Dict[str, Any]:
        """Return agent metadata."""
        return {
            "name": self.agent_name,
            "acronym": "B.L.I.G.H.T.",
            "full_name": "Blizzard Logic & Ice Gathering Heuristic Tracker",
            "threat_domain": self.threat_domain,
            "primary_function": "Heavy snowfall analysis focusing on DGZ, frontogenesis, CSI, warm nose, SLR, and banding potential",
            "output_description": "Heavy snow accumulation rates with banding warnings"
        }