"""
G.L.A.Z.E. - Geospatial Logic for Accretion Zones & Environments
Specialized sub-agent for freezing precipitation analysis in the V.I.L.E. framework.

Focus Parameters:
- Warm nose profile (melting layer depth/max temp)
- Surface cold layer (refreezing layer depth/min temp)
- Moisture depth & ice introduction (cloud layer vs DGZ)
- Surface temperatures (≤ 0°C)
- Precipitation type prediction (FZRA, FZDZ, PL)

Output: Freezing precipitation type and severity assessment
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class GLAZEInput:
    """Input data structure for G.L.A.Z.E. analysis."""
    warm_nose_max_temp_c: float  # Maximum temperature in warm nose/melting layer (°C)
    warm_nose_depth_m: float  # Depth of warm nose/melting layer in meters
    surface_temp_c: float  # Surface temperature (°C)
    sfc_cold_layer_depth_m: float  # Surface cold layer/refreezing layer depth in meters
    sfc_cold_layer_min_temp_c: float  # Minimum temperature in surface cold layer (°C)
    # Moisture and ice introduction
    cloud_base_m: float  # Cloud base height in meters
    cloud_top_m: float  # Cloud top height in meters
    dgz_base_m: Optional[float] = None  # Dendritic Growth Zone base height (if applicable)
    dgz_top_m: Optional[float] = None  # Dendritic Growth Zone top height (if applicable)
    # Optional parameters
    precip_rate_mm_hr: Optional[float] = None  # Precipitation rate in mm/hr
    wind_speed_kt: Optional[float] = None  # Wind speed at surface
    wet_bulb_zero_m: Optional[float] = None  # Wet-bulb zero height
    inversion_strength: Optional[float] = None  # Strength of temperature inversion


@dataclass
class GLAZEOutput:
    """Output data structure from G.L.A.Z.E. analysis."""
    precip_type: str  # Precipitation type: FZRA (freezing rain), FZDZ (freezing drizzle), PL (ice pellets/sleet), SN (snow), RA (rain)
    precip_type_confidence: float  # Confidence in precipitation type prediction (0.0 to 1.0)
    severity_index: float  # Freezing precipitation severity index (0.0 to 1.0)
    ice_accumulation_mm_hr: float  # Ice accumulation rate in mm/hr
    warm_nose_melt_factor: float  # Melting efficiency in warm nose (0.0 to 1.0)
    refreeze_factor: float  # Refreezing efficiency in surface cold layer (0.0 to 1.0)
    confidence: float = 0.0    # Overall confidence in the assessment (0.0 to 1.0)
    analysis_notes: str = ""   # Additional analysis details


class GLAZEAgent:
    """
    G.L.A.Z.E. - Geospatial Logic for Accretion Zones & Environments
    Specialized agent for freezing precipitation (freezing rain, freezing drizzle, sleet) analysis.
    """

    def __init__(self):
        self.agent_name = "G.L.A.Z.E."
        self.threat_domain = "Freezing Precipitation"
        logger.info(f"Initialized {self.agent_name} agent")

    def analyze(self, input_data: GLAZEInput) -> GLAZEOutput:
        """
        Perform freezing precipitation analysis based on input parameters.

        Args:
            input_data: GLAZEInput containing atmospheric profile parameters

        Returns:
            GLAZEOutput with precipitation type and severity assessment
        """
        logger.debug(f"{self.agent_name} analyzing input: {input_data}")

        # Calculate melting and refreezing factors
        warm_nose_melt = self._calculate_warm_nose_melt_factor(
            input_data.warm_nose_max_temp_c, input_data.warm_nose_depth_m
        )
        refreeze_factor = self._calculate_refreeze_factor(
            input_data.sfc_cold_layer_min_temp_c, 
            input_data.sfc_cold_layer_depth_m,
            input_data.surface_temp_c
        )
        
        # Determine precipitation type
        precip_type, precip_type_conf = self._determine_precip_type(
            input_data.surface_temp_c,
            input_data.warm_nose_max_temp_c,
            input_data.warm_nose_depth_m,
            input_data.sfc_cold_layer_min_temp_c,
            input_data.sfc_cold_layer_depth_m,
            input_data.cloud_base_m,
            input_data.cloud_top_m
        )
        
        # Calculate severity index based on precipitation type and accumulation potential
        severity_index = self._calculate_severity_index(
            precip_type, warm_nose_melt, refreeze_factor,
            input_data.precip_rate_mm_hr, input_data.wind_speed_kt
        )
        
        # Calculate ice accumulation rate
        ice_accumulation_mm_hr = self._calculate_ice_accumulation(
            precip_type, severity_index, 
            input_data.precip_rate_mm_hr, warm_nose_melt, refreeze_factor
        )

        # Calculate overall confidence
        confidence = self._calculate_confidence(input_data)

        # Generate analysis notes
        analysis_notes = self._generate_analysis_notes(
            input_data, warm_nose_melt, refreeze_factor, 
            precip_type, precip_type_conf, severity_index, ice_accumulation_mm_hr
        )

        output = GLAZEOutput(
            precip_type=precip_type,
            precip_type_confidence=precip_type_conf,
            severity_index=severity_index,
            ice_accumulation_mm_hr=ice_accumulation_mm_hr,
            warm_nose_melt_factor=warm_nose_melt,
            refreeze_factor=refreeze_factor,
            confidence=confidence,
            analysis_notes=analysis_notes
        )

        logger.info(f"{self.agent_name} analysis complete: Precip type={precip_type}, Severity={severity_index:.2f}")
        return output

    def _calculate_warm_nose_melt_factor(self, max_temp_c: float, depth_m: float) -> float:
        """Calculate melting factor in the warm nose (melting layer)."""
        # Melting requires temperatures above 0°C
        # Depth determines how much time particles have to melt
        # Complete melting typically requires >1000m depth with temps >1-2°C
        
        if max_temp_c <= 0.0:
            return 0.0  # No melting possible
            
        # Temperature factor: exponential increase in melting efficiency above 0°C
        # At 0°C: 0% melting, at 1°C: ~50%, at 2°C: ~75%, at 3°C: ~90%, at 5°C: ~99%
        temp_factor = 1.0 - math.exp(-max_temp_c * 0.8)
        
        # Depth factor: longer exposure = more complete melting
        # ~200m = minimal melting, ~500m = moderate, ~1000m+ = complete
        depth_factor = 1.0 - math.exp(-depth_m / 300.0)
        
        return temp_factor * depth_factor

    def _calculate_refreeze_factor(self, min_temp_c: float, depth_m: float,
                                 surface_temp_c: float) -> float:
        """Calculate refreezing factor in the surface cold layer."""
        # Refreezing requires temperatures below 0°C
        # Surface must be at or below freezing for ice pellets to reach ground
        # Depth determines how much time particles have to refreeze
        
        if surface_temp_c > 0.0:
            return 0.0  # Surface above freezing - no refreezing possible (will be rain)
            
        if min_temp_c >= 0.0:
            return 0.0  # No cold layer for refreezing
            
        # Temperature factor: colder = faster refreezing
        # At 0°C: 0% refreezing, at -5°C: ~50%, at -10°C: ~75%, at -15°C: ~90%
        temp_factor = 1.0 - math.exp(abs(min_temp_c) * 0.2)
        
        # Depth factor: longer exposure = more complete refreezing
        # Similar to melting depth requirements
        depth_factor = 1.0 - math.exp(-depth_m / 300.0)
        
        return temp_factor * depth_factor

    def _determine_precip_type(self, surface_temp_c: float,
                              warm_nose_max_temp_c: float, warm_nose_depth_m: float,
                              sfc_cold_layer_min_temp_c: float, sfc_cold_layer_depth_m: float,
                              cloud_base_m: float, cloud_top_m: float) -> tuple[str, float]:
        """Determine precipitation type based on thermal profile."""
        
        # Calculate melting and refreezing factors
        melt_factor = self._calculate_warm_nose_melt_factor(
            warm_nose_max_temp_c, warm_nose_depth_m
        )
        refreeze_factor = self._calculate_refreeze_factor(
            sfc_cold_layer_min_temp_c, sfc_cold_layer_depth_m, surface_temp_c
        )
        
        # Determine if we have ice particles to start with
        # Ice particles exist if cloud top is above freezing level OR if we have DGZ with ice nucleation
        # Simplified: assume ice particles if cloud top >= 0°C level (we need freezing level data)
        # Since we don't have explicit freezing level, we'll infer from available data
        
        # Heuristic: if we have significant warm nose melting AND surface is below freezing,
        # we likely started with ice that melted
        has_initial_ice = True  # Simplified assumption for winter storms
        
        if not has_initial_ice:
            # No ice to begin with - liquid precipitation
            if surface_temp_c <= 0.0:
                return "SN", 0.8  # Snow if surface cold enough
            else:
                return "RA", 0.9  # Rain if surface above freezing
                
        # We have ice particles starting aloft
        if melt_factor >= 0.95:  # Nearly complete melting
            if refreeze_factor >= 0.9:  # Nearly complete refreezing
                return "PL", 0.85  # Ice pellets (sleet) - melted then refrozen
            elif refreeze_factor >= 0.5:  # Partial refreezing
                # Mix of ice pellets and freezing rain depending on drop size
                return "PL", 0.7  # Lean toward ice pellets
            else:  # Little to no refreezing
                if surface_temp_c <= 0.0:
                    return "FZRA", 0.9  # Freezing rain - melts, supercooled droplets freeze on contact
                else:
                    return "RA", 0.8  # Warm rain - melts and stays liquid
                    
        elif melt_factor >= 0.5:  # Partial melting
            if refreeze_factor >= 0.8:  # Strong refreezing of partially melted
                return "PL", 0.8  # Ice pellets
            elif refreeze_factor >= 0.3:  # Some refreezing
                return "PL", 0.7  # Ice pellets (smaller, softer)
            else:  # Little refreezing
                if surface_temp_c <= 0.0:
                    # Partially melted drops that refreeze incompletely or freeze on contact
                    return "FZRA", 0.75  # Freezing rain
                else:
                    return "RA", 0.7  # Rain with some melted fraction
                    
        else:  # Minimal melting (<50%)
            if surface_temp_c <= 0.0:
                # Mostly ice reaches surface
                if refreeze_factor >= 0.5:
                    return "SN", 0.8  # Snow
                else:
                    # Some melting/refreezing cycles possible
                    return "PL", 0.6  # Ice pellets or wet snow
            else:
                # Surface above freezing but little melting aloft
                return "RA", 0.6  # Rain (unexpected situation)

    def _calculate_severity_index(self, precip_type: str,
                                 warm_nose_melt: float, refreeze_factor: float,
                                 precip_rate_mm_hr: Optional[float],
                                 wind_speed_kt: Optional[float]) -> float:
        """Calculate freezing precipitation severity index."""
        # Severity based on:
        # 1. Precipitation type (freezing rain worst, then drizzle, then ice pellets)
        # 2. Accumulation potential (rate × time)
        # 3. Wind enhancement (blowing snow/ice, accretion on structures)
        
        # Base severity by type
        type_severity = {
            "FZRA": 1.0,  # Freezing rain - highest impact
            "FZDZ": 0.7,  # Freezing drizzle - less accumulation but persistent
            "PL": 0.4,    # Ice pellets - bounce and don't accumulate as much
            "SN": 0.3,    # Snow - different hazard type
            "RA": 0.0     # Rain - no freezing precipitation hazard
        }
        
        base_severity = type_severity.get(precip_type, 0.0)
        
        # If no freezing precipitation type, severity is zero
        if precip_type not in ["FZRA", "FZDZ", "PL"]:
            return 0.0
            
        # Precipitation rate enhancement
        rate_factor = 1.0
        if precip_rate_mm_hr is not None:
            # Higher rates = faster accumulation
            # 1 mm/hr = baseline, 3 mm/hr = double, 5 mm/hr = triple, etc.
            rate_factor = 1.0 + (precip_rate_mm_hr - 1.0) * 0.5  # 0.5 increase per mm/hr above 1
            rate_factor = min(rate_factor, 3.0)  # Cap at 3x enhancement
            
        # Wind enhancement factor
        wind_factor = 1.0
        if wind_speed_kt is not None:
            # Winds enhance impact by:
            # - Blowing snow/ice accumulation on windward sides
            # - Increased accretion on structures (power lines, trees)
            # - Reduced effectiveness of melting
            if wind_speed_kt >= 25:
                wind_factor = 1.5  # Significant enhancement
            elif wind_speed_kt >= 15:
                wind_factor = 1.2  # Moderate enhancement
            else:
                wind_factor = 1.0  # Minimal enhancement
                
        # Melting/refreezing efficiency factors
        # For freezing rain/drizzle: high melt + low refreeze = worst case
        # For ice pellets: moderate melt + high refreeze = typical
        process_factor = 1.0
        if precip_type == "FZRA":
            # Freezing rain worst when melting is complete and refreeze is minimal
            process_factor = warm_nose_melt * (1.0 - refreeze_factor * 0.5)
            process_factor = max(process_factor, 0.5)  # Always some factor
        elif precip_type == "FZDZ":
            # Freezing drizzle similar but less intense
            process_factor = warm_nose_melt * 0.7 * (1.0 - refreeze_factor * 0.3)
            process_factor = max(process_factor, 0.3)
        elif precip_type == "PL":
            # Ice pellets need some melt and good refreeze
            process_factor = (0.3 + warm_nose_melt * 0.4) * refreeze_factor
            
        # Combine factors
        severity = base_severity * rate_factor * wind_factor * process_factor
        
        return min(severity, 1.0)  # Cap at 1.0

    def _calculate_ice_accumulation(self, precip_type: str,
                                   severity_index: float,
                                   precip_rate_mm_hr: Optional[float],
                                   warm_nose_melt: float, refreeze_factor: float) -> float:
        """Calculate ice accumulation rate in mm/hr."""
        # Only freezing precipitation types accumulate ice
        if precip_type not in ["FZRA", "FZDZ"]:
            return 0.0  # Ice pellets bounce, snow is different hazard
            
        if precip_rate_mm_hr is None:
            # Estimate accumulation from severity if no rate given
            # This is a rough approximation
            base_accum = severity_index * 2.0  # Up to 2 mm/hr ice equivalent
            return base_accum
            
        # For freezing rain/drizzle, ice accumulation ≈ liquid equivalent × severity
        # Assuming severity already incorporates efficiency factors
        ice_accum = precip_rate_mm_hr * severity_index
        
        return ice_accum

    def _calculate_confidence(self, input_data: GLAZEInput) -> float:
        """Calculate confidence based on data completeness and physical consistency."""
        confidence = 0.6  # Base confidence
        
        # Check for presence of key parameters
        key_params = [
            input_data.warm_nose_max_temp_c is not None,
            input_data.warm_nose_depth_m is not None,
            input_data.surface_temp_c is not None,
            input_data.sfc_cold_layer_depth_m is not None,
            input_data.sfc_cold_layer_min_temp_c is not None,
            input_data.cloud_base_m is not None,
            input_data.cloud_top_m is not None
        ]
        
        key_available = sum(key_params)
        confidence += (key_available / len(key_params)) * 0.3  # Up to 0.3 boost
        
        # Bonus for having precipitation rate and wind data
        if input_data.precip_rate_mm_hr is not None:
            confidence += 0.05
        if input_data.wind_speed_kt is not None:
            confidence += 0.05
            
        # Penalty for implausible combinations
        # Example: Surface above freezing but no warm nose is impossible for freezing precip
        if input_data.surface_temp_c > 0.0 and input_data.warm_nose_max_temp_c <= 0.0:
            confidence -= 0.3  # Physically impossible scenario
            
        # Example: Warm nose present but surface bitterly cold with deep cold layer - check consistency
        if (input_data.warm_nose_max_temp_c > 2.0 and 
            input_data.surface_temp_c < -10.0 and 
            input_data.sfc_cold_layer_depth_m > 500):
            confidence -= 0.1  # Unusually strong surface cold with warm nose aloft
            
        # Example: DGZ specified but inconsistent with temperatures
        if (input_data.dgz_base_m is not None and input_data.dgz_top_m is not None):
            # DGZ should be -12°C to -18°C - if we had temp profiles we could check
            # For now, just check if depths make sense
            if input_data.dgz_top_m <= input_data.dgz_base_m:
                confidence -= 0.2  # Invalid DGZ depth specification
                
        return max(0.0, min(confidence, 1.0))

    def _generate_analysis_notes(self, input_data: GLAZEInput,
                                warm_nose_melt: float, refreeze_factor: float,
                                precip_type: str, precip_type_conf: float,
                                severity_index: float, ice_accumulation_mm_hr: float) -> str:
        """Generate human-readable analysis notes."""
        notes = []
        
        # Surface temperature assessment
        if input_data.surface_temp_c <= -5.0:
            notes.append(f"Surface temperature ({input_data.surface_temp_c:.1f}°C) is well below freezing - favorable for ice accumulation")
        elif input_data.surface_temp_c <= 0.0:
            notes.append(f"Surface temperature ({input_data.surface_temp_c:.1f}°C) is at or below freezing - freezing precipitation possible")
        else:
            notes.append(f"Surface temperature ({input_data.surface_temp_c:.1f}°C) is above freezing - limits freezing precipitation accumulation")
            
        # Warm nose (melting layer) assessment
        if input_data.warm_nose_max_temp_c >= 3.0:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) is strong - complete melting likely")
        elif input_data.warm_nose_max_temp_c >= 1.0:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) is moderate - partial to complete melting")
        elif input_data.warm_nose_max_temp_c > 0.0:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) is weak - minimal melting possible")
        else:
            notes.append(f"Warm nose max temp ({input_data.warm_nose_max_temp_c:.1f}°C) is at or below freezing - no melting layer")
            
        if input_data.warm_nose_depth_m >= 1000:
            notes.append(f"Warm nose depth ({input_data.warm_nose_depth_m:.0f}m) is deep - allows complete melting")
        elif input_data.warm_nose_depth_m >= 500:
            notes.append(f"Warm nose depth ({input_data.warm_nose_depth_m:.0f}m) is moderate - allows partial melting")
        elif input_data.warm_nose_depth_m >= 200:
            notes.append(f"Warm nose depth ({input_data.warm_nose_depth_m:.0f}m) is shallow - limited melting")
        else:
            notes.append(f"Warm nose depth ({input_data.warm_nose_depth_m:.0f}m) is very shallow - minimal melting time")
            
        # Surface cold layer (refreezing layer) assessment
        if input_data.sfc_cold_layer_min_temp_c <= -10.0:
            notes.append(f"Surface cold layer min temp ({input_data.sfc_cold_layer_min_temp_c:.1f}°C) is very cold - rapid refreezing")
        elif input_data.sfc_cold_layer_min_temp_c <= -5.0:
            notes.append(f"Surface cold layer min temp ({input_data.sfc_cold_layer_min_temp_c:.1f}°C) is cold - good refreezing potential")
        elif input_data.sfc_cold_layer_min_temp_c <= 0.0:
            notes.append(f"Surface cold layer min temp ({input_data.sfc_cold_layer_min_temp_c:.1f}°C) is at/below freezing - some refreezing possible")
        else:
            notes.append(f"Surface cold layer min temp ({input_data.sfc_cold_layer_min_temp_c:.1f}°C) is above freezing - no refreezing layer")
            
        if input_data.sfc_cold_layer_depth_m >= 1000:
            notes.append(f"Surface cold layer depth ({input_data.sfc_cold_layer_depth_m:.0f}m) is deep - allows complete refreezing")
        elif input_data.sfc_cold_layer_depth_m >= 500:
            notes.append(f"Surface cold layer depth ({input_data.sfc_cold_layer_depth_m:.0f}m) is moderate - allows partial refreezing")
        elif input_data.sfc_cold_layer_depth_m >= 200:
            notes.append(f"Surface cold layer depth ({input_data.sfc_cold_layer_depth_m:.0f}m) is shallow - limited refreezing")
        else:
            notes.append(f"Surface cold layer depth ({input_data.sfc_cold_layer_depth_m:.0f}m) is very shallow - minimal refreezing time")
            
        # Precipitation type determination
        type_names = {
            "FZRA": "Freezing Rain",
            "FZDZ": "Freezing Drizzle", 
            "PL": "Ice Pellets (Sleet)",
            "SN": "Snow",
            "RA": "Rain"
        }
        type_name = type_names.get(precip_type, precip_type)
        notes.append(f"Predicted precipitation type: {type_name} (confidence: {precip_type_conf:.2f})")
        
        # Melting and refreezing factors
        notes.append(f"Melting factor: {warm_nose_melt:.2f} (0=no melt, 1=complete melt)")
        notes.append(f"Refreeze factor: {refreeze_factor:.2f} (0=no refreeze, 1=complete refreeze)")
        
        # Process explanation based on factors
        if precip_type == "FZRA":
            if warm_nose_melt > 0.8 and refreeze_factor < 0.2:
                notes.append("Process: Complete melting aloft + minimal refreezing at surface = freezing rain")
            elif warm_nose_melt > 0.5 and refreeze_factor < 0.5:
                notes.append("Process: Significant melting + limited refreezing = freezing rain")
            else:
                notes.append("Process: Incomplete melting/refreezing mix = freezing rain possible")
        elif precip_type == "PL":
            if warm_nose_melt > 0.5 and refreeze_factor > 0.5:
                notes.append("Process: Partial melting + good refreezing = ice pellets")
            elif warm_nose_melt > 0.2 and refreeze_factor > 0.3:
                notes.append("Process: Some melting + some refreezing = ice pellets")
            else:
                notes.append("Process: Limited melting/refreezing = ice pellets possible")
        elif precip_type == "SN":
            notes.append("Process: Minimal melting + cold surface = snow")
        elif precip_type == "RA":
            if warm_nose_melt > 0.8:
                notes.append("Process: Complete melting + warm surface = rain")
            else:
                notes.append("Process: Unexpected rain scenario given thermal profile")
                
        # Severity and accumulation assessment
        if precip_type in ["FZRA", "FZDZ"]:
            if severity_index >= 0.7:
                notes.append(f"SEVERITY: HIGH ({severity_index:.2f}) - significant ice accumulation threat")
            elif severity_index >= 0.4:
                notes.append(f"SEVERITY: MODERATE ({severity_index:.2f}) - notable ice accumulation possible")
            else:
                notes.append(f"SEVERITY: LOW ({severity_index:.2f}) - limited ice accumulation threat")
                
            if ice_accumulation_mm_hr >= 2.0:
                notes.append(f"ICE ACCUMULATION: {ice_accumulation_mm_hr:.2f} mm/hr liquid equivalent - hazardous accumulation rate")
            elif ice_accumulation_mm_hr >= 0.5:
                notes.append(f"ICE ACCUMULATION: {ice_accumulation_mm_hr:.2f} mm/hr liquid equivalent - moderate accumulation rate")
            else:
                notes.append(f"ICE ACCUMULATION: {ice_accumulation_mm_hr:.2f} mm/hr liquid equivalent - slow accumulation rate")
        elif precip_type == "PL":
            notes.append(f"ICE PELLETS: Severity {severity_index:.2f} - bounce on impact, limited accumulation")
        elif precip_type == "SN":
            notes.append(f"SNOW: Severity {severity_index:.2f} - different hazard (accumulation, not ice)")
        else:
            notes.append(f"LIQUID PRECIP: No ice accumulation threat")
            
        return "; ".join(notes)

    def get_agent_info(self) -> Dict[str, Any]:
        """Return agent metadata."""
        return {
            "name": self.agent_name,
            "acronym": "G.L.A.Z.E.",
            "full_name": "Geospatial Logic for Accretion Zones & Environments",
            "threat_domain": self.threat_domain,
            "primary_function": "Freezing precipitation analysis focusing on warm nose profile, surface cold layer, moisture depth, and precipitation type prediction (FZRA, FZDZ, PL)",
            "output_description": "Freezing precipitation type and severity assessment"
        }