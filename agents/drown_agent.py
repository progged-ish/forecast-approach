"""
D.R.O.W.N. - Deluge Reconnaissance & Observational Warning Network
Specialized sub-agent for flash flood / heavy rain analysis in the V.I.L.E. framework.

Focus Parameters:
- Precipitable Water (PWAT) anomalies (> 150% of normal)
- Warm cloud depth (LCL to freezing level > 3000m)
- Up/shear and down/shear Corfidi vectors
- Mesoscale Convective System (MCS) cell training
- Low-level jets intersecting boundary features

Output: Flash flood threat assessment with cell training warnings
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging
import math

logger = logging.getLogger(__name__)


@dataclass
class DROWNInput:
    """Input data structure for D.R.O.W.N. analysis."""
    pwat_mm: float  # Precipitable Water in mm
    pwat_anomaly_pct: float  # PWAT anomaly percentage (>100% = above normal)
    lcl_height_m: float  # Lifting Condensation Level height in meters
    freezing_level_m: float  # Freezing level height in meters
    warm_cloud_depth_m: float  # Warm cloud depth (LCL to freezing level) in meters
    # Corfidi vectors (up/shear and down/shear components)
    up_shear_corfidi_u_kt: float  # Up/shear Corfidi U-component in knots
    up_shear_corfidi_v_kt: float  # Up/shear Corfidi V-component in knots
    down_shear_corfidi_u_kt: float  # Down/shear Corfidi U-component in knots
    down_shear_corfidi_v_kt: float  # Down/shear Corfidi V-component in knots
    mcs_training_potential: float  # MCS cell training potential (0-1 scale)
    llj_kt: float  # Low-level jet speed in knots
    llj_boundary_intersection: float  # LLJ intersecting boundary features (0-1 scale)
    # Optional parameters
    cape_j_kg: Optional[float] = None  # Convective Available Potential Energy
    cin_j_kg: Optional[float] = None   # Convective Inhibition
    storm_motion_kt: Optional[float] = None  # Storm motion speed
    precip_efficiency: Optional[float] = None  # Precipitation efficiency
    boundary_strength: Optional[float] = None  # Frontal/boundary strength
    soil_moisture_pct: Optional[float] = None  # Soil moisture percentage


@dataclass
class DROWNOutput:
    """Output data structure from D.R.O.W.N. analysis."""
    flash_flood_threat: float  # Flash flood threat level (0.0 to 1.0)
    max_rain_rate_mm_hr: float  # Maximum expected rainfall rate in mm/hr
    pwat_contribution: float  # PWAT contribution to threat
    warm_cloud_contribution: float  # Warm cloud depth contribution
    corfidi_contribution: float  # Corfidi vector contribution
    mcs_training_contribution: float  # MCS cell training contribution
    llj_contribution: float  # Low-level jet contribution
    confidence: float = 0.0    # Confidence in the assessment (0.0 to 1.0)
    analysis_notes: str = ""   # Additional analysis details


class DROWNAgent:
    """
    D.R.O.W.N. - Deluge Reconnaissance & Observational Warning Network
    Specialized agent for flash flood and heavy rain analysis.
    """

    def __init__(self):
        self.agent_name = "D.R.O.W.N."
        self.threat_domain = "Flash Flood / Heavy Rain"
        logger.info(f"Initialized {self.agent_name} agent")

    def analyze(self, input_data: DROWNInput) -> DROWNOutput:
        """
        Perform flash flood / heavy rain analysis based on input parameters.

        Args:
            input_data: DROWNInput containing atmospheric and hydrological parameters

        Returns:
            DROWNOutput with flash flood threat assessment
        """
        logger.debug(f"{self.agent_name} analyzing input: {input_data}")

        # Calculate individual contributions
        pwat_contrib = self._calculate_pwat_contribution(
            input_data.pwat_mm, input_data.pwat_anomaly_pct
        )
        warm_cloud_contrib = self._calculate_warm_cloud_contribution(
            input_data.warm_cloud_depth_m
        )
        corfidi_contrib = self._calculate_corfidi_contribution(
            input_data.up_shear_corfidi_u_kt, input_data.up_shear_corfidi_v_kt,
            input_data.down_shear_corfidi_u_kt, input_data.down_shear_corfidi_v_kt
        )
        mcs_training_contrib = self._calculate_mcs_training_contribution(
            input_data.mcs_training_potential
        )
        llj_contrib = self._calculate_llj_contribution(
            input_data.llj_kt, input_data.llj_boundary_intersection
        )

        # Base flash flood threat from moisture and instability
        base_threat = self._calculate_base_threat(
            pwat_contrib, warm_cloud_contrib, input_data.cape_j_kg
        )
        
        # Apply organization and training enhancements
        organized_threat = base_threat * (1.0 + corfidi_contrib * 0.4)
        training_enhanced = organized_threat * (1.0 + mcs_training_contrib * 0.5)
        llj_enhanced = training_enhanced * (1.0 + llj_contrib * 0.3)
        
        # Apply boundary and efficiency modifiers
        final_threat = llj_enhanced
        if input_data.boundary_strength is not None:
            final_threat *= (1.0 + input_data.boundary_strength * 0.2)
        if input_data.precip_efficiency is not None:
            final_threat *= input_data.precip_efficiency  # Scale by efficiency
            
        # Convert threat to rain rate
        max_rain_rate_mm_hr = self._threat_to_rain_rate(final_threat, input_data.pwat_mm)

        # Calculate confidence
        confidence = self._calculate_confidence(input_data)

        # Generate analysis notes
        analysis_notes = self._generate_analysis_notes(
            input_data, pwat_contrib, warm_cloud_contrib, corfidi_contrib,
            mcs_training_contrib, llj_contrib, final_threat, max_rain_rate_mm_hr
        )

        output = DROWNOutput(
            flash_flood_threat=min(max(final_threat, 0.0), 1.0),
            max_rain_rate_mm_hr=max_rain_rate_mm_hr,
            pwat_contribution=pwat_contrib,
            warm_cloud_contribution=warm_cloud_contrib,
            corfidi_contribution=corfidi_contrib,
            mcs_training_contribution=mcs_training_contrib,
            llj_contribution=llj_contrib,
            confidence=confidence,
            analysis_notes=analysis_notes
        )

        logger.info(f"{self.agent_name} analysis complete: Flash flood threat={final_threat:.2f}")
        return output

    def _calculate_pwat_contribution(self, pwat_mm: float, pwat_anomaly_pct: float) -> float:
        """Calculate PWAT contribution to flash flood threat."""
        # PWAT climatology varies by location/season, but generally:
        # < 20 mm = very dry, 20-30 mm = moderate, 30-40 mm = moist, > 40 mm = very moist
        # Anomaly % shows deviation from normal
        
        # Base PWAT moisture contribution
        if pwat_mm >= 50:
            pwat_base = 1.0  # Very high moisture
        elif pwat_mm >= 40:
            pwat_base = 0.8  # High moisture
        elif pwat_mm >= 30:
            pwat_base = 0.6  # Moderate moisture
        elif pwat_mm >= 20:
            pwat_base = 0.4  # Low moisture
        else:
            pwat_base = 0.2  # Very low moisture
            
        # Anomaly enhancement
        if pwat_anomaly_pct >= 200:  # 200%+ of normal
            anomaly_factor = 1.0
        elif pwat_anomaly_pct >= 150:  # 150%+ of normal (threshold from spec)
            anomaly_factor = 0.7 + (pwat_anomaly_pct - 150) / 100 * 0.3  # 0.7 to 1.0
        elif pwat_anomaly_pct >= 100:  # Normal to 150%
            anomaly_factor = 0.4 + (pwat_anomaly_pct - 100) / 50 * 0.3  # 0.4 to 0.7
        else:  # Below normal
            anomaly_factor = pwat_anomaly_pct / 100 * 0.4  # 0 to 0.4
            
        return pwat_base * anomaly_factor

    def _calculate_warm_cloud_contribution(self, warm_cloud_depth_m: float) -> float:
        """Calculate warm cloud depth contribution to flash flood threat."""
        # Warm cloud depth = LCL to freezing level
        # Greater depth = more time for droplet growth and collision-coalescence
        # Threshold from spec: > 3000m is favorable for heavy rain
        
        if warm_cloud_depth_m >= 4000:
            return 1.0  # Very deep warm cloud
        elif warm_cloud_depth_m >= 3000:
            return 0.6 + (warm_cloud_depth_m - 3000) / 1000 * 0.4  # 0.6 to 1.0
        elif warm_cloud_depth_m >= 2000:
            return 0.3 + (warm_cloud_depth_m - 2000) / 1000 * 0.3  # 0.3 to 0.6
        elif warm_cloud_depth_m >= 1000:
            return warm_cloud_depth_m / 2000 * 0.3  # 0 to 0.3
        else:
            return 0.0  # Very shallow warm cloud

    def _calculate_corfidi_contribution(self, up_u: float, up_v: float,
                                      down_u: float, down_v: float) -> float:
        """Calculate Corfidi vector contribution to flash flood threat."""
        # Corfidi vectors indicate MCS propagation and training potential
        # Up/shear vector: relates to storm inflow and updraft strength
        # Down/shear vector: relates to storm outflow and cold pool dynamics
        
        # Calculate vector magnitudes
        up_shear_mag = math.sqrt(up_u**2 + up_v**2)
        down_shear_mag = math.sqrt(down_u**2 + down_v**2)
        
        # Up/shear contribution: stronger inflow = better storm sustenance
        # Typical values: 10-30 kt significant
        if up_shear_mag >= 25:
            up_contrib = 1.0
        elif up_shear_mag >= 15:
            up_contrib = (up_shear_mag - 15) / 10 * 0.7 + 0.3  # 0.3 to 1.0
        else:
            up_contrib = up_shear_mag / 15 * 0.3  # 0 to 0.3
            
        # Down/shear contribution: strong outflow can lead to training if inflow matches
        # But too strong outflow undercuts storms; too weak doesn't support organization
        # Optimal around 15-25 kt
        if 15 <= down_shear_mag <= 25:
            down_contrib = 1.0
        elif down_shear_mag < 15:
            down_contrib = down_shear_mag / 15 * 0.8  # Increases with strength
        else:  # > 25 kt
            down_contrib = max(0.5, 25.0 / down_shear_mag)  # Decreases if too strong
            
        # Combined contribution (both need to be favorable for training)
        return min(up_contrib, down_contrib)  # Limited by the weaker component

    def _calculate_mcs_training_contribution(self, mcs_training_potential: float) -> float:
        """Calculate MCS cell training contribution to flash flood threat."""
        # MCS training = repeated storm cell initiation over same area
        # Directly proportional to flash flood threat
        return max(0.0, min(mcs_training_potential, 1.0))

    def _calculate_llj_contribution(self, llj_kt: float,
                                  llj_boundary_intersection: float) -> float:
        """Calculate low-level jet contribution to flash flood threat."""
        # LLJ provides moisture and low-level convergence
        # LLJ intersecting boundaries enhances lift and storm initiation
        
        # LLJ strength contribution
        if llj_kt >= 50:
            llj_strength = 1.0
        elif llj_kt >= 30:
            llj_strength = 0.6 + (llj_kt - 30) / 20 * 0.4  # 0.6 to 1.0
        elif llj_kt >= 15:
            llj_strength = llj_kt / 25 * 0.6  # 0 to 0.6
        else:
            llj_strength = 0.0  # Weak LLJ
            
        # Boundary intersection enhancement
        intersection_factor = llj_boundary_intersection  # 0-1 scale
        
        return llj_strength * intersection_factor

    def _calculate_base_threat(self, pwat_contrib: float,
                              warm_cloud_contrib: float,
                              cape_optional: Optional[float]) -> float:
        """Calculate base flash flood threat from moisture and instability."""
        # Start with moisture contributions
        base_threat = (pwat_contrib * 0.6) + (warm_cloud_contrib * 0.4)
        
        # Enhance with CAPE if available (instability for storm initiation)
        if cape_optional is not None:
            if cape_optional >= 2000:
                cape_factor = 1.0
            elif cape_optional >= 1000:
                cape_factor = 0.5 + (cape_optional - 1000) / 1000 * 0.5  # 0.5 to 1.0
            elif cape_optional >= 500:
                cape_factor = cape_optional / 1000 * 0.5  # 0 to 0.5
            else:
                cape_factor = 0.0
                
            # Blend CAPE factor in (moisture is primary, instability secondary)
            base_threat = base_threat * 0.7 + cape_factor * 0.3
            
        return base_threat

    def _threat_to_rain_rate(self, threat_level: float, pwat_mm: float) -> float:
        """Convert flash flood threat level to expected maximum rain rate."""
        # Empirical relationship: higher PWAT + higher threat = higher rain rates
        # Base rate from PWAT: ~1 mm/hr per mm PWAT for efficient processes
        base_rate = pwat_mm * 0.01  # 1% conversion efficiency base
        
        # Threat enhancement: efficient processes can reach 20-50% of PWAT per hour
        max_efficiency = 0.5  # 50% of PWAT convertible to rain per hour in extreme cases
        enhanced_rate = pwat_mm * max_efficiency * threat_level
        
        # Combine base and threat-enhanced rates
        return base_rate + enhanced_rate

    def _calculate_confidence(self, input_data: DROWNInput) -> float:
        """Calculate confidence based on data completeness and physical consistency."""
        confidence = 0.6  # Base confidence
        
        # Check for presence of key parameters
        key_params = [
            input_data.pwat_mm is not None,
            input_data.pwat_anomaly_pct is not None,
            input_data.lcl_height_m is not None,
            input_data.freezing_level_m is not None,
            input_data.warm_cloud_depth_m is not None,
            all(v is not None for v in [
                input_data.up_shear_corfidi_u_kt, input_data.up_shear_corfidi_v_kt,
                input_data.down_shear_corfidi_u_kt, input_data.down_shear_corfidi_v_kt
            ]),
            input_data.mcs_training_potential is not None,
            input_data.llj_kt is not None,
            input_data.llj_boundary_intersection is not None
        ]
        
        key_available = sum(key_params)
        confidence += (key_available / len(key_params)) * 0.3  # Up to 0.3 boost
        
        # Bonus for having storm motion and precip efficiency
        if input_data.storm_motion_kt is not None:
            confidence += 0.05
        if input_data.precip_efficiency is not None:
            confidence += 0.05
            
        # Penalty for implausible combinations
        # Example: High PWAT but shallow warm cloud is questionable for heavy rain
        if input_data.pwat_mm > 40 and input_data.warm_cloud_depth_m < 1500:
            confidence -= 0.2  # Need warm cloud depth for efficient precipitation
            
        # Example: Strong LLJ but no boundary intersection for focusing
        if input_data.llj_kt > 40 and input_data.llj_boundary_intersection < 0.3:
            confidence -= 0.15  # LLJ needs boundaries to focus moisture flux
            
        return max(0.0, min(confidence, 1.0))

    def _generate_analysis_notes(self, input_data: DROWNInput, pwat_contrib: float,
                                warm_cloud_contrib: float, corfidi_contrib: float,
                                mcs_training_contrib: float, llj_contrib: float,
                                final_threat: float, max_rain_rate_mm_hr: float) -> str:
        """Generate human-readable analysis notes."""
        notes = []
        
        # PWAT assessment
        if input_data.pwat_mm >= 50:
            notes.append(f"PWAT ({input_data.pwat_mm:.0f} mm) is very high - excellent moisture availability")
        elif input_data.pwat_mm >= 40:
            notes.append(f"PWAT ({input_data.pwat_mm:.0f} mm) is high - good moisture availability")
        elif input_data.pwat_mm >= 30:
            notes.append(f"PWAT ({input_data.pwat_mm:.0f} mm) is moderate - adequate moisture")
        else:
            notes.append(f"PWAT ({input_data.pwat_mm:.0f} mm) is low - limited moisture availability")
            
        if input_data.pwat_anomaly_pct >= 200:
            notes.append(f"PWAT anomaly ({input_data.pwat_anomaly_pct:.0f}%) is extremely high - well above normal")
        elif input_data.pwat_anomaly_pct >= 150:
            notes.append(f"PWAT anomaly ({input_data.pwat_anomaly_pct:.0f}%) is high - {input_data.pwat_anomaly_pct:.0f}% of normal")
        elif input_data.pwat_anomaly_pct >= 100:
            notes.append(f"PWAT anomaly ({input_data.pwat_anomaly_pct:.0f}%) is near normal - {input_data.pwat_anomaly_pct:.0f}% of normal")
        else:
            notes.append(f"PWAT anomaly ({input_data.pwat_anomaly_pct:.0f}%) is low - below normal moisture")
            
        # Warm cloud depth assessment
        if input_data.warm_cloud_depth_m >= 4000:
            notes.append(f"Warm cloud depth ({input_data.warm_cloud_depth_m:.0f}m) is very deep - excellent for droplet growth")
        elif input_data.warm_cloud_depth_m >= 3000:
            notes.append(f"Warm cloud depth ({input_data.warm_cloud_depth_m:.0f}m) is favorable (>3000m) - good collision-coalescence")
        elif input_data.warm_cloud_depth_m >= 2000:
            notes.append(f"Warm cloud depth ({input_data.warm_cloud_depth_m:.0f}m) is moderate - some warm rain processes")
        else:
            notes.append(f"Warm cloud depth ({input_data.warm_cloud_depth_m:.0f}m) is shallow - limited warm rain growth")
            
        # Corfidi vectors assessment
        up_shear_mag = math.sqrt(input_data.up_shear_corfidi_u_kt**2 + input_data.up_shear_corfidi_v_kt**2)
        down_shear_mag = math.sqrt(input_data.down_shear_corfidi_u_kt**2 + input_data.down_shear_corfidi_v_kt**2)
        
        if up_shear_mag >= 20 and down_shear_mag >= 15:
            notes.append(f"Corfidi vectors favorable: Up/shear {up_shear_mag:.0f}kt, Down/shear {down_shear_mag:.0f}kt - supports MCS training")
        elif up_shear_mag >= 15:
            notes.append(f"Up/shear Corfidi ({up_shear_mag:.0f}kt) adequate for storm inflow")
        else:
            notes.append(f"Up/shear Corfidi ({up_shear_mag:.0f}kt) weak - limited storm inflow support")
            
        if down_shear_mag >= 20:
            notes.append(f"Down/shear Corfidi ({down_shear_mag:.0f}kt) strong - potential for robust cold pool")
        elif down_shear_mag >= 10:
            notes.append(f"Down/shear Corfidi ({down_shear_mag:.0f}kt) moderate - some cold pool development")
        else:
            notes.append(f"Down/shear Corfidi ({down_shear_mag:.0f}kt) weak - limited cold pool")
            
        # MCS training assessment
        if input_data.mcs_training_potential >= 0.7:
            notes.append(f"MCS training potential ({input_data.mcs_training_potential:.2f}) is high - repeated cell initiation likely")
        elif input_data.mcs_training_potential >= 0.4:
            notes.append(f"MCS training potential ({input_data.mcs_training_potential:.2f}) is moderate - some training possible")
        else:
            notes.append(f"MCS training potential ({input_data.mcs_training_potential:.2f}) is low - minimal training expected")
            
        # LLJ assessment
        if input_data.llj_kt >= 40:
            notes.append(f"LLJ ({input_data.llj_kt:.0f}kt) is strong - excellent moisture transport")
        elif input_data.llj_kt >= 25:
            notes.append(f"LLJ ({input_data.llj_kt:.0f}kt) is moderate - decent moisture transport")
        elif input_data.llj_kt >= 15:
            notes.append(f"LLJ ({input_data.llj_kt:.0f}kt) is weak - limited moisture transport")
        else:
            notes.append(f"LLJ ({input_data.llj_kt:.0f}kt) is very weak - minimal moisture contribution")
            
        if input_data.llj_boundary_intersection >= 0.7:
            notes.append(f"LLJ-boundary intersection ({input_data.llj_boundary_intersection:.2f}) is strong - focused lift and storm initiation")
        elif input_data.llj_boundary_intersection >= 0.4:
            notes.append(f"LLJ-boundary intersection ({input_data.llj_boundary_intersection:.2f}) is moderate - some focused lift")
        else:
            notes.append(f"LLJ-boundary intersection ({input_data.llj_boundary_intersection:.2f}) is weak - LLJ not well focused on boundaries")
            
        # Flash flood threat assessment
        if final_threat >= 0.8:
            notes.append(f"FLASH FLOOD THREAT: HIGH ({final_threat:.2f}) - dangerous flooding likely")
        elif final_threat >= 0.5:
            notes.append(f"FLASH FLOOD THREAT: MODERATE ({final_threat:.2f}) - flooding possible")
        elif final_threat >= 0.3:
            notes.append(f"FLASH FLOOD THREAT: LOW ({final_threat:.2f}) - isolated flooding possible")
        else:
            notes.append(f"FLASH FLOOD THREAT: MINIMAL ({final_threat:.2f}) - flooding unlikely")
            
        # Rain rate assessment
        if max_rain_rate_mm_hr >= 50:
            notes.append(f"EXTREME RAIN RATE: {max_rain_rate_mm_hr:.0f} mm/hr possible - catastrophic flooding potential")
        elif max_rain_rate_mm_hr >= 25:
            notes.append(f"HEAVY RAIN RATE: {max_rain_rate_mm_hr:.0f} mm/hr possible - dangerous flooding")
        elif max_rain_rate_mm_hr >= 10:
            notes.append(f"MODERATE RAIN RATE: {max_rain_rate_mm_hr:.0f} mm/hr possible - nuisance flooding")
        else:
            notes.append(f"LIGHT RAIN RATE: {max_rain_rate_mm_hr:.0f} mm/hr possible - minimal flooding threat")
            
        return "; ".join(notes)

    def get_agent_info(self) -> Dict[str, Any]:
        """Return agent metadata."""
        return {
            "name": self.agent_name,
            "acronym": "D.R.O.W.N.",
            "full_name": "Deluge Reconnaissance & Observational Warning Network",
            "threat_domain": self.threat_domain,
            "primary_function": "Flash flood and heavy rain analysis focusing on PWAT, warm cloud depth, Corfidi vectors, MCS training, and LLJ-boundary interactions",
            "output_description": "Flash flood threat assessment with cell training warnings"
        }