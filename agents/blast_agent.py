"""
B.L.A.S.T. - Boundary Layer Analysis & Squall Tracker
Specialized sub-agent for convective wind analysis in the V.I.L.E. framework.

Focus Parameters:
- Downdraft CAPE (DCAPE) values
- Mid-level dry air entrainment
- Delta-theta-e (surface vs mid-level)
- Low-to-mid level lapse rates
- Environmental flow strength
- Bowing line segments, apex markers
- Rear-Inflow Jets (RIJ)
- Mid-Altitude Radial Convergence (MARC)

Output: Maximum expected convective wind gusts
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging
import math

logger = logging.getLogger(__name__)


@dataclass
class BLASTInput:
    """Input data structure for B.L.A.S.T. analysis."""
    dcape_j_kg: float  # Downdraft CAPE in J/kg
    mid_level_dryair: float  # Mid-level dry air entrainment indicator (0-1 scale)
    delta_theta_e_k: float  # Delta-theta-e (surface vs mid-level) in K
    lml_lapse_rate_k_km: float  # Low-to-mid level lapse rate in K/km
    env_flow_strength_kt: float  # Environmental flow strength in knots
    bowing_segments: int  # Number of bowing line segments detected
    apex_markers: int  # Number of apex markers detected
    rij_present: bool  # Rear-Inflow Jet present
    marc_present: bool  # Mid-Altitude Radial Convergence present
    # Optional parameters
    cape_j_kg: Optional[float] = None  # CAPE for storm sustenance
    cin_j_kg: Optional[float] = None   # CIN
    storm_speed_kt: Optional[float] = None  # Storm motion speed


@dataclass
class BLASTOutput:
    """Output data structure from B.L.A.S.T. analysis."""
    max_wind_gust_kt: float  # Maximum expected convective wind gust in knots
    dcape_contribution_kt: float  # Wind contribution from DCAPE
    dryair_contribution_kt: float  # Wind contribution from dry air
    shear_contribution_kt: float  # Wind contribution from shear/lapse
    struct_contribution_kt: float  # Wind contribution from storm structure
    confidence: float = 0.0    # Confidence in the assessment (0.0 to 1.0)
    analysis_notes: str = ""   # Additional analysis details


class BLASTAgent:
    """
    B.L.A.S.T. - Boundary Layer Analysis & Squall Tracker
    Specialized agent for convective wind (downbursts, microbursts, derechos) analysis.
    """

    def __init__(self):
        self.agent_name = "B.L.A.S.T."
        self.threat_domain = "Convective Wind"
        logger.info(f"Initialized {self.agent_name} agent")

    def analyze(self, input_data: BLASTInput) -> BLASTOutput:
        """
        Perform convective wind analysis based on input parameters.

        Args:
            input_data: BLASTInput containing atmospheric and storm parameters

        Returns:
            BLASTOutput with maximum expected convective wind gusts
        """
        logger.debug(f"{self.agent_name} analyzing input: {input_data}")

        # Calculate individual contributions
        dcape_contrib = self._calculate_dcape_contribution(input_data.dcape_j_kg)
        dryair_contrib = self._calculate_dryair_contribution(input_data.mid_level_dryair)
        delta_theta_contrib = self._calculate_delta_theta_contribution(input_data.delta_theta_e_k)
        lapse_contrib = self._calculate_lapse_contribution(input_data.lml_lapse_rate_k_km)
        flow_contrib = self._calculate_flow_contribution(input_data.env_flow_strength_kt)
        struct_contrib = self._calculate_structure_contribution(
            input_data.bowing_segments,
            input_data.apex_markers,
            input_data.rij_present,
            input_data.marc_present
        )

        # Combine contributions (they can interact non-linearly)
        base_wind = math.sqrt(
            dcape_contrib**2 + 
            dryair_contrib**2 + 
            delta_theta_contrib**2 + 
            lapse_contrib**2 + 
            flow_contrib**2
        )
        
        # Apply structure enhancement (can amplify or organize the wind)
        total_wind = base_wind * (1.0 + struct_contrib * 0.5)  # Up to 50% enhancement
        
        # Apply environmental modifiers
        if input_data.cape_j_kg is not None and input_data.cape_j_kg > 1000:
            # Good CAPE supports storm longevity and wind production
            total_wind *= 1.1
        elif input_data.cape_j_kg is not None and input_data.cape_j_kg < 500:
            # Weak CAPE limits storm duration
            total_wind *= 0.9

        # Calculate confidence based on data quality and consistency
        confidence = self._calculate_confidence(input_data)

        # Generate analysis notes
        analysis_notes = self._generate_analysis_notes(
            input_data, dcape_contrib, dryair_contrib, delta_theta_contrib,
            lapse_contrib, flow_contrib, struct_contrib, base_wind, total_wind
        )

        output = BLASTOutput(
            max_wind_gust_kt=min(max(total_wind, 0.0), 150.0),  # Cap at reasonable maximum
            dcape_contribution_kt=dcape_contrib,
            dryair_contribution_kt=dryair_contrib,
            shear_contribution_kt=delta_theta_contrib + lapse_contrib + flow_contrib,
            struct_contribution_kt=struct_contrib,
            confidence=confidence,
            analysis_notes=analysis_notes
        )

        logger.info(f"{self.agent_name} analysis complete: Max wind gust={total_wind:.0f}kt")
        return output

    def _calculate_dcape_contribution(self, dcape_j_kg: float) -> float:
        """Calculate wind contribution from DCAPE: w ≈ sqrt(2*DCAPE)"""
        # Convert to m/s then to knots: w_ms = sqrt(2 * DCAPE), w_kt = w_ms * 1.944
        if dcape_j_kg <= 0:
            return 0.0
        w_ms = math.sqrt(2 * dcape_j_kg)
        w_kt = w_ms * 1.944
        return w_kt

    def _calculate_dryair_contribution(self, dryair_factor: float) -> float:
        """Calculate wind contribution from mid-level dry air entrainment."""
        # Dry air enhances evaporative cooling and downdraft strength
        # Factor: 0.0 (no dry air) to 1.0 (maximum dry air entrainment)
        # Contribution scales up to ~25 knots for extreme dry air
        return dryair_factor * 25.0

    def _calculate_delta_theta_contribution(self, delta_theta_e_k: float) -> float:
        """Calculate wind contribution from delta-theta-e (surface to mid-level)."""
        # Negative delta-theta-e indicates potential for strong downdrafts
        # More negative = stronger potential downdraft
        if delta_theta_e_k >= 0:
            return 0.0  # No potential if surface is warmer or equal
        else:
            # Scale: -10K = ~10kt, -20K = ~20kt, etc.
            return min(abs(delta_theta_e_k) * 1.0, 30.0)  # Cap at 30kt

    def _calculate_lapse_contribution(self, lml_lapse_rate_k_km: float) -> float:
        """Calculate wind contribution from low-to-mid level lapse rate."""
        # Steeper lapse rates support stronger updrafts/downdrafts
        # Dry adiabatic lapse rate = ~9.8 K/km
        # Values > 8 K/km are steep and supportive
        if lml_lapse_rate_k_km <= 6.0:
            return 0.0  # Too stable
        elif lml_lapse_rate_k_km >= 10.0:
            return 20.0  # Very steep
        else:
            # Linear scaling from 6-10 K/km
            return (lml_lapse_rate_k_km - 6.0) * 5.0  # 0 to 20 kt

    def _calculate_flow_contribution(self, env_flow_strength_kt: float) -> float:
        """Calculate wind contribution from environmental flow strength."""
        # Strong environmental flow can organize and enhance convective winds
        # Especially important for derecho development
        if env_flow_strength_kt <= 10:
            return 0.0  # Weak flow
        elif env_flow_strength_kt >= 30:
            return 15.0  # Strong flow
        else:
            # Linear scaling
            return (env_flow_strength_kt - 10) * 0.75  # 0 to 15 kt

    def _calculate_structure_contribution(self, bowing_segments: int,
                                        apex_markers: int, rij_present: bool,
                                        marc_present: bool) -> float:
        """Calculate wind contribution from storm structure features."""
        # Each feature can contribute to wind organization and enhancement
        score = 0.0
        
        # Bowing segments: each segment suggests organized wind flow
        score += min(bowing_segments * 0.2, 1.0)  # Max 1.0 from segments
        
        # Apex markers: indicate rotating updrafts that can enhance winds
        score += min(apex_markers * 0.15, 0.5)  # Max 0.5 from apex
        
        # Rear-Inflow Jet: significant contributor to surface winds
        if rij_present:
            score += 0.3
            
        # Mid-Altitude Radial Convergence: indicates strong storm inflow
        if marc_present:
            score += 0.2
            
        return min(score, 1.0)  # Cap at 1.0

    def _calculate_confidence(self, input_data: BLASTInput) -> float:
        """Calculate confidence based on data completeness and physical consistency."""
        confidence = 0.6  # Base confidence
        
        # Check for presence of key parameters
        key_params = [
            input_data.dcape_j_kg is not None,
            input_data.mid_level_dryair is not None,
            input_data.delta_theta_e_k is not None,
            input_data.lml_lapse_rate_k_km is not None,
            input_data.env_flow_strength_kt is not None
        ]
        
        key_available = sum(key_params)
        confidence += (key_available / len(key_params)) * 0.3  # Up to 0.3 boost
        
        # Bonus for having storm structure observations
        struct_observed = (
            input_data.bowing_segments > 0 or 
            input_data.apex_markers > 0 or 
            input_data.rij_present or 
            input_data.marc_present
        )
        if struct_observed:
            confidence += 0.1
            
        # Penalty for physically implausible combinations
        # Example: Very high DCAPE but no dry air or lift mechanisms is questionable
        if input_data.dcape_j_kg > 2000 and input_data.mid_level_dryair < 0.3:
            confidence -= 0.2  # High DCAPE usually needs dry air for realization
            
        return max(0.0, min(confidence, 1.0))

    def _generate_analysis_notes(self, input_data: BLASTInput, dcape_contrib: float,
                                dryair_contrib: float, delta_theta_contrib: float,
                                lapse_contrib: float, flow_contrib: float,
                                struct_contrib: float, base_wind: float,
                                total_wind: float) -> str:
        """Generate human-readable analysis notes."""
        notes = []
        
        # DCAPE assessment
        if input_data.dcape_j_kg >= 1500:
            notes.append(f"DCAPE ({input_data.dcape_j_kg:.0f} J/kg) is very high - strong downdraft potential")
        elif input_data.dcape_j_kg >= 1000:
            notes.append(f"DCAPE ({input_data.dcape_j_kg:.0f} J/kg) is moderate - decent downdraft potential")
        elif input_data.dcape_j_kg >= 500:
            notes.append(f"DCAPE ({input_data.dcape_j_kg:.0f} J/kg) is limited - weak downdraft potential")
        else:
            notes.append(f"DCAPE ({input_data.dcape_j_kg:.0f} J/kg) is minimal - negligible downdraft potential")
            
        # Dry air assessment
        if input_data.mid_level_dryair >= 0.7:
            notes.append(f"Mid-level dry air ({input_data.mid_level_dryair:.1f}) is significant - enhances evaporative cooling")
        elif input_data.mid_level_dryair >= 0.4:
            notes.append(f"Mid-level dry air ({input_data.mid_level_dryair:.1f}) is moderate - some evaporative cooling")
        else:
            notes.append(f"Mid-level dry air ({input_data.mid_level_dryair:.1f}) is limited - minimal evaporative cooling enhancement")
            
        # Delta-theta-e assessment
        if input_data.delta_theta_e_k <= -15:
            notes.append(f"Delta-theta-e ({input_data.delta_theta_e_k:.1f}K) is very favorable for strong downdrafts")
        elif input_data.delta_theta_e_k <= -5:
            notes.append(f"Delta-theta-e ({input_data.delta_theta_e_k:.1f}K) is favorable for downdraft development")
        elif input_data.delta_theta_e_k < 0:
            notes.append(f"Delta-theta-e ({input_data.delta_theta_e_k:.1f}K) is slightly negative - limited downdraft potential")
        else:
            notes.append(f"Delta-theta-e ({input_data.delta_theta_e_k:.1f}K) is positive/not favorable - inhibits downdrafts")
            
        # Lapse rate assessment
        if input_data.lml_lapse_rate_k_km >= 9.0:
            notes.append(f"Low-mid lapse rate ({input_data.lml_lapse_rate_k_km:.1f}K/km) is steep - supports strong updrafts/downdrafts")
        elif input_data.lml_lapse_rate_k_km >= 7.0:
            notes.append(f"Low-mid lapse rate ({input_data.lml_lapse_rate_k_km:.1f}K/km) is moderate - some vertical motion support")
        else:
            notes.append(f"Low-mid lapse rate ({input_data.lml_lapse_rate_k_km:.1f}K/km) is stable - limits vertical motion")
            
        # Environmental flow assessment
        if input_data.env_flow_strength_kt >= 25:
            notes.append(f"Environmental flow ({input_data.env_flow_strength_kt:.0f}kt) is strong - can organize and enhance convective winds")
        elif input_data.env_flow_strength_kt >= 15:
            notes.append(f"Environmental flow ({input_data.env_flow_strength_kt:.0f}kt) is moderate - some organizational support")
        else:
            notes.append(f"Environmental flow ({input_data.env_flow_strength_kt:.0f}kt) is weak - limited organizational support for winds")
            
        # Storm structure assessment
        struct_features = []
        if input_data.bowing_segments > 0:
            struct_features.append(f"{input_data.bowing_segments} bowing segment(s)")
        if input_data.apex_markers > 0:
            struct_features.append(f"{input_data.apex_markers} apex marker(s)")
        if input_data.rij_present:
            struct_features.append("Rear-Inflow Jet")
        if input_data.marc_present:
            struct_features.append("Mid-Altitude Radial Convergence")
            
        if struct_features:
            notes.append(f"Storm structure features: {', '.join(struct_features)} - enhances wind organization")
        else:
            notes.append("No significant storm structure features detected for wind organization")
            
        # Wind potential summary
        if total_wind >= 70:
            notes.append(f"HIGH WIND POTENTIAL: {total_wind:.0f}kt - damaging straight-line winds likely")
        elif total_wind >= 50:
            notes.append(f"MODERATE WIND POTENTIAL: {total_wind:.0f}kt - strong winds possible")
        elif total_wind >= 30:
            notes.append(f"LOW-MODERATE WIND POTENTIAL: {total_wind:.0f}kt - gusty winds possible")
        else:
            notes.append(f"LOW WIND POTENTIAL: {total_wind:.0f}kt - minimal straight-line wind threat")
            
        return "; ".join(notes)

    def get_agent_info(self) -> Dict[str, Any]:
        """Return agent metadata."""
        return {
            "name": self.agent_name,
            "acronym": "B.L.A.S.T.",
            "full_name": "Boundary Layer Analysis & Squall Tracker",
            "threat_domain": self.threat_domain,
            "primary_function": "Convective wind analysis focusing on DCAPE, dry air, delta-theta-e, lapse rates, and storm structure",
            "output_description": "Maximum expected convective wind gusts"
        }