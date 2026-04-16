"""
H.A.V.O.C. - High-Altitude Velocity & Orographic Calculator
Specialized sub-agent for non-convective wind analysis in the V.I.L.E. framework.

Focus Parameters:
- Synoptic pressure gradients (tight isobars)
- 3-hour isallobaric forcing (pressure falls/rises)
- 850mb and 700mb wind speeds (LLJs)
- Boundary layer lapse rates
- Downslope/gap channeling potential
- Topographical effects

Output: Maximum expected non-convective wind gusts
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging
import math

logger = logging.getLogger(__name__)


@dataclass
class HAVOCInput:
    """Input data structure for H.A.V.O.C. analysis."""
    pressure_gradient_hpa_100km: float  # Pressure gradient in hPa per 100km
    isallobaric_3h_hpa: float  # 3-hour isallobaric forcing in hPa (negative = falls)
    wind_850mb_kt: float  # 850mb wind speed in knots (LLJ indicator)
    wind_700mb_kt: float  # 700mb wind speed in knots
    bl_lapse_rate_k_km: float  # Boundary layer lapse rate in K/km
    downslope_potential: float  # Downslope/gap channeling potential (0-1 scale)
    topography_factor: float  # Topographical enhancement factor (0-1 scale)
    # Optional parameters
    temp_advection_k_3h: Optional[float] = None  # Temperature advection in K/3h
    wind_925mb_kt: Optional[float] = None  # 925mb wind speed
    wind_700mb_dir_deg: Optional[float] = None  # 700mb wind direction
    stability_index: Optional[float] = None  # Static stability indicator


@dataclass
class HAVOCOutput:
    """Output data structure from H.A.V.O.C. analysis."""
    max_wind_gust_kt: float  # Maximum expected non-convective wind gust in knots
    pressure_grad_contrib_kt: float  # Wind contribution from pressure gradient
    isallobaric_contrib_kt: float  # Wind contribution from isallobaric forcing
    llj_contrib_kt: float  # Wind contribution from low-level jet
    bl_contrib_kt: float  # Wind contribution from boundary layer processes
    topo_contrib_kt: float  # Wind contribution from topographical effects
    confidence: float = 0.0    # Confidence in the assessment (0.0 to 1.0)
    analysis_notes: str = ""   # Additional analysis details


class HAVOCAgent:
    """
    H.A.V.O.C. - High-Altitude Velocity & Orographic Calculator
    Specialized agent for non-convective wind (squall lines, downslope, gap winds) analysis.
    """

    def __init__(self):
        self.agent_name = "H.A.V.O.C."
        self.threat_domain = "Non-Convective Wind"
        logger.info(f"Initialized {self.agent_name} agent")

    def analyze(self, input_data: HAVOCInput) -> HAVOCOutput:
        """
        Perform non-convective wind analysis based on input parameters.

        Args:
            input_data: HAVOCInput containing atmospheric and topographical parameters

        Returns:
            HAVOCOutput with maximum expected non-convective wind gusts
        """
        logger.debug(f"{self.agent_name} analyzing input: {input_data}")

        # Calculate individual contributions
        pressure_grad_contrib = self._calculate_pressure_gradient_contribution(
            input_data.pressure_gradient_hpa_100km
        )
        isallobaric_contrib = self._calculate_isallobaric_contribution(
            input_data.isallobaric_3h_hpa
        )
        llj_contrib = self._calculate_llj_contribution(
            input_data.wind_850mb_kt, input_data.wind_700mb_kt
        )
        bl_contrib = self._calculate_boundary_layer_contribution(
            input_data.bl_lapse_rate_k_km
        )
        topo_contrib = self._calculate_topographical_contribution(
            input_data.downslope_potential, input_data.topography_factor
        )

        # Combine contributions (vector-like combination for wind speeds)
        # Use root-sum-square for independent mechanical forcing mechanisms
        mechanical_wind = math.sqrt(
            pressure_grad_contrib**2 + 
            isallobaric_contrib**2 + 
            llj_contrib**2 + 
            bl_contrib**2
        )
        
        # Apply topographical enhancement (can channel and accelerate flow)
        total_wind = mechanical_wind * (1.0 + topo_contrib * 0.8)  # Up to 80% enhancement
        
        # Apply stability modifiers
        if input_data.stability_index is not None:
            # Very stable conditions can trap and accelerate flows in valleys/gaps
            if input_data.stability_index > 0.8:  # Very stable
                total_wind *= 1.15
            elif input_data.stability_index < 0.3:  # Very unstable (less channeling)
                total_wind *= 0.9

        # Calculate confidence based on data quality and consistency
        confidence = self._calculate_confidence(input_data)

        # Generate analysis notes
        analysis_notes = self._generate_analysis_notes(
            input_data, pressure_grad_contrib, isallobaric_contrib, llj_contrib,
            bl_contrib, topo_contrib, mechanical_wind, total_wind
        )

        output = HAVOCOutput(
            max_wind_gust_kt=min(max(total_wind, 0.0), 100.0),  # Cap at reasonable maximum for non-convective
            pressure_grad_contrib_kt=pressure_grad_contrib,
            isallobaric_contrib_kt=isallobaric_contrib,
            llj_contrib_kt=llj_contrib,
            bl_contrib_kt=bl_contrib,
            topo_contrib_kt=topo_contrib,
            confidence=confidence,
            analysis_notes=analysis_notes
        )

        logger.info(f"{self.agent_name} analysis complete: Max wind gust={total_wind:.0f}kt")
        return output

    def _calculate_pressure_gradient_contribution(self, gradient_hpa_100km: float) -> float:
        """Calculate wind contribution from synoptic pressure gradient."""
        # Geostrophic wind approximation: Vg = (1/fρ) * (∂p/∂n)
        # Simplified: ~10 kt per hPa/100km at mid-latitudes
        if gradient_hpa_100km <= 0:
            return 0.0
        return gradient_hpa_100km * 10.0  # 10 kt per hPa/100km

    def _calculate_isallobaric_contribution(self, isallobaric_3h_hpa: float) -> float:
        """Calculate wind contribution from 3-hour isallobaric forcing."""
        # Isallobaric wind: ageostrophic component due to pressure tendency
        # Strong pressure falls (negative values) can accelerate winds
        # Rule of thumb: ~5 kt per hPa/3h fall
        if isallobaric_3h_hpa >= 0:  # Pressure rising or steady - decelerating
            return 0.0
        else:
            # Pressure falling - accelerating effect
            return abs(isallobaric_3h_hpa) * 5.0  # 5 kt per hPa/3h fall

    def _calculate_llj_contribution(self, wind_850mb_kt: float, wind_700mb_kt: float) -> float:
        """Calculate wind contribution from low-level jet (LLJ)."""
        # LLJ typically peaks around 850mb
        # Strong LLJ can mix down to surface, especially at night
        # Use 850mb as primary indicator, 700mb for vertical shear context
        llj_strength = wind_850mb_kt
        
        # Vertical wind shear between 850-700mb can enhance mixing
        shear_850_700 = abs(wind_850mb_kt - wind_700mb_kt)
        shear_factor = min(shear_850_700 / 20.0, 0.5)  # Up to 50% bonus for shear
        
        # Base LLJ contribution: ~60% of LLJ speed can mix down
        base_contribution = llj_strength * 0.6
        enhanced_contribution = base_contribution * (1.0 + shear_factor)
        
        return enhanced_contribution

    def _calculate_boundary_layer_contribution(self, bl_lapse_rate_k_km: float) -> float:
        """Calculate wind contribution from boundary layer processes."""
        # Mixed layer depth and lapse rates affect momentum transfer
        # Steeper lapse rates = better mixing = stronger surface winds
        # Near-adiabatic (9.8 K/km) is optimal for mixing
        if bl_lapse_rate_k_km <= 5.0:  # Very stable - poor mixing
            return 0.0
        elif bl_lapse_rate_k_km >= 9.0:  # Near-adiabatic or superadiabatic
            return 15.0  # Good mixing potential
        else:
            # Linear scaling from 5-9 K/km
            return (bl_lapse_rate_k_km - 5.0) * 3.75  # 0 to 15 kt

    def _calculate_topographical_contribution(self, downslope_potential: float,
                                            topography_factor: float) -> float:
        """Calculate wind contribution from topographical effects."""
        # Downslope winds (katabatic, foehn) and gap winds can accelerate flow
        # Channeling effect in valleys/funnels
        # Combined factor: 0.0 (no effect) to 1.0 (maximum enhancement)
        
        # Downslope potential: gravitational acceleration of air down slopes
        downslope_contrib = downslope_potential * 0.6  # Up to 0.6
        
        # Topography factor: channeling, funneling, barrier jet effects
        topo_contrib = topography_factor * 0.4  # Up to 0.4
        
        return downslope_contrib + topo_contrib  # Total 0.0 to 1.0

    def _calculate_confidence(self, input_data: HAVOCInput) -> float:
        """Calculate confidence based on data completeness and physical consistency."""
        confidence = 0.6  # Base confidence
        
        # Check for presence of key parameters
        key_params = [
            input_data.pressure_gradient_hpa_100km is not None,
            input_data.isallobaric_3h_hpa is not None,
            input_data.wind_850mb_kt is not None,
            input_data.wind_700mb_kt is not None,
            input_data.bl_lapse_rate_k_km is not None,
            input_data.downslope_potential is not None,
            input_data.topography_factor is not None
        ]
        
        key_available = sum(key_params)
        confidence += (key_available / len(key_params)) * 0.3  # Up to 0.3 boost
        
        # Bonus for having wind profile data
        if input_data.wind_925mb_kt is not None:
            confidence += 0.05
            
        # Penalty for implausible combinations
        # Example: Strong pressure gradient but weak winds aloft is questionable
        if (input_data.pressure_gradient_hpa_100km > 5.0 and 
            input_data.wind_850mb_kt < 10 and 
            input_data.wind_700mb_kt < 10):
            confidence -= 0.2  # Strong PGF should correlate with stronger winds aloft
            
        return max(0.0, min(confidence, 1.0))

    def _generate_analysis_notes(self, input_data: HAVOCInput, pressure_grad_contrib: float,
                                isallobaric_contrib: float, llj_contrib: float,
                                bl_contrib: float, topo_contrib: float,
                                mechanical_wind: float, total_wind: float) -> str:
        """Generate human-readable analysis notes."""
        notes = []
        
        # Pressure gradient assessment
        if input_data.pressure_gradient_hpa_100km >= 4.0:
            notes.append(f"Pressure gradient ({input_data.pressure_gradient_hpa_100km:.1f} hPa/100km) is strong - supports strong geostrophic winds")
        elif input_data.pressure_gradient_hpa_100km >= 2.0:
            notes.append(f"Pressure gradient ({input_data.pressure_gradient_hpa_100km:.1f} hPa/100km) is moderate - some geostrophic wind support")
        else:
            notes.append(f"Pressure gradient ({input_data.pressure_gradient_hpa_100km:.1f} hPa/100km) is weak - limited geostrophic wind forcing")
            
        # Isallobaric forcing assessment
        if input_data.isallobaric_3h_hpa <= -2.0:
            notes.append(f"3-hour isallobaric ({input_data.isallobaric_3h_hpa:.1f} hPa) shows strong pressure falls - ageostrophic wind acceleration")
        elif input_data.isallobaric_3h_hpa <= -0.5:
            notes.append(f"3-hour isallobaric ({input_data.isallobaric_3h_hpa:.1f} hPa) shows moderate pressure falls - some wind acceleration")
        elif input_data.isallobaric_3h_hpa >= 0.5:
            notes.append(f"3-hour isallobaric ({input_data.isallobaric_3h_hpa:.1f} hPa) shows pressure rises - wind deceleration likely")
        else:
            notes.append(f"3-hour isallobaric ({input_data.isallobaric_3h_hpa:.1f} hPa) shows steady pressure - minimal isallobaric wind effect")
            
        # Low-level jet assessment
        if input_data.wind_850mb_kt >= 30:
            notes.append(f"850mb wind ({input_data.wind_850mb_kt:.0f}kt) indicates strong low-level jet - good mixing potential to surface")
        elif input_data.wind_850mb_kt >= 15:
            notes.append(f"850mb wind ({input_data.wind_850mb_kt:.0f}kt) indicates moderate low-level jet - some mixing potential")
        else:
            notes.append(f"850mb wind ({input_data.wind_850mb_kt:.0f}kt) indicates weak low-level jet - limited momentum transfer to surface")
            
        # Vertical wind shear assessment (850-700mb)
        shear_850_700 = abs(input_data.wind_850mb_kt - input_data.wind_700mb_kt)
        if shear_850_700 >= 20:
            notes.append(f"850-700mb shear ({shear_850_700:.0f}kt) is strong - enhances vertical mixing and momentum transfer")
        elif shear_850_700 >= 10:
            notes.append(f"850-700mb shear ({shear_850_700:.0f}kt) is moderate - some vertical mixing enhancement")
        else:
            notes.append(f"850-700mb shear ({shear_850_700:.0f}kt) is weak - limited vertical mixing")
            
        # Boundary layer assessment
        if input_data.bl_lapse_rate_k_km >= 8.0:
            notes.append(f"Boundary layer lapse rate ({input_data.bl_lapse_rate_k_km:.1f}K/km) is near-adiabatic - good for vertical mixing")
        elif input_data.bl_lapse_rate_k_km >= 6.0:
            notes.append(f"Boundary layer lapse rate ({input_data.bl_lapse_rate_k_km:.1f}K/km) is moderate - some vertical mixing capability")
        else:
            notes.append(f"Boundary layer lapse rate ({input_data.bl_lapse_rate_k_km:.1f}K/km) is stable - limits vertical momentum transfer")
            
        # Topographical assessment
        topo_effects = []
        if input_data.downslope_potential >= 0.6:
            topo_effects.append("strong downslope potential")
        elif input_data.downslope_potential >= 0.3:
            topo_effects.append("moderate downslope potential")
            
        if input_data.topography_factor >= 0.6:
            topo_effects.append("strong topographical channeling")
        elif input_data.topography_factor >= 0.3:
            topo_effects.append("moderate topographical channeling")
            
        if topo_effects:
            notes.append(f"Topographical effects: {', '.join(topo_effects)} - can accelerate and channel flow")
        else:
            notes.append("Minimal topographical effects for wind acceleration or channeling")
            
        # Wind potential summary
        if total_wind >= 40:
            notes.append(f"SIGNIFICANT WIND POTENTIAL: {total_wind:.0f}kt - damaging non-convective winds possible")
        elif total_wind >= 25:
            notes.append(f"MODERATE WIND POTENTIAL: {total_wind:.0f}kt - strong non-convective winds possible")
        elif total_wind >= 15:
            notes.append(f"LOW-MODERATE WIND POTENTIAL: {total_wind:.0f}kt - gusty non-convective winds possible")
        else:
            notes.append(f"LOW WIND POTENTIAL: {total_wind:.0f}kt - minimal non-convective wind threat")
            
        return "; ".join(notes)

    def get_agent_info(self) -> Dict[str, Any]:
        """Return agent metadata."""
        return {
            "name": self.agent_name,
            "acronym": "H.A.V.O.C.",
            "full_name": "High-Altitude Velocity & Orographic Calculator",
            "threat_domain": self.threat_domain,
            "primary_function": "Non-convective wind analysis focusing on pressure gradients, isallobaric forcing, LLJs, boundary layer, and topographical effects",
            "output_description": "Maximum expected non-convective wind gusts"
        }