"""
S.M.A.S.H. - Severe Meteorological Assessment of Solid Hazards
Specialized sub-agent for severe hail analysis in the V.I.L.E. framework.

Focus Parameters:
- Freezing level height
- Wet-bulb zero height
- CAPE in hail growth zone (-10°C to -30°C)
- Deep suspended high-reflectivity cores (> 65 dBZ)
- Three-Body Scatter Spikes (TBSS)
- Severe Hail Index (SHI)
- Maximum Expected Size of Hail (MESH)

Output: Maximum expected hail size assessment
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging
import math

logger = logging.getLogger(__name__)


@dataclass
class SMASHInput:
    """Input data structure for S.M.A.S.H. analysis."""
    freezing_level_m: float  # Freezing level height in meters
    wet_bulb_zero_m: float  # Wet-bulb zero height in meters
    cape_hgzn_j_kg: float  # CAPE in hail growth zone (-10°C to -30°C) in J/kg
    max_dbz: float  # Maximum radar reflectivity in dBZ
    tbss_present: bool  # Three-Body Scatter Spikes present
    shi_value: float  # Severe Hail Index value
    # Optional parameters
    hail_growth_zone_depth_m: Optional[float] = None  # Depth of hail growth zone
    storm_kt: Optional[float] = None  # Storm motion speed in knots
    inflow_kt: Optional[float] = None  # Inflow speed to storm in knots
    shear_0_6km_kt: Optional[float] = None  # 0-6km bulk shear in knots
    lcl_height_m: Optional[float] = None  # LCL height in meters
    cape_sfc_j_kg: Optional[float] = None  # Surface-based CAPE in J/kg
    cin_j_kg: Optional[float] = None   # Surface-based CIN in J/kg


@dataclass
class SMASHOutput:
    """Output data structure from S.M.A.S.H. analysis."""
    max_hail_size_mm: float  # Maximum expected hail size in mm diameter
    max_hail_size_in: float  # Maximum expected hail size in inches diameter
    cape_hgzn_contribution: float  # Hail growth zone CAPE contribution
    reflectivity_contribution: float  # Radar reflectivity contribution
    tbss_contribution: float  # TBSS contribution
    shi_contribution: float  # Severe Hail Index contribution
    mesh_estimate: float  # Maximum Expected Size of Hail (inches)
    confidence: float = 0.0    # Confidence in the assessment (0.0 to 1.0)
    analysis_notes: str = ""   # Additional analysis details


class SMASHAgent:
    """
    S.M.A.S.H. - Severe Meteorological Assessment of Solid Hazards
    Specialized agent for severe hail analysis.
    """

    def __init__(self):
        self.agent_name = "S.M.A.S.H."
        self.threat_domain = "Severe Hail"
        logger.info(f"Initialized {self.agent_name} agent")

    def analyze(self, input_data: SMASHInput) -> SMASHOutput:
        """
        Perform severe hail analysis based on input parameters.

        Args:
            input_data: SMASHInput containing atmospheric and radar parameters

        Returns:
            SMASHOutput with maximum expected hail size assessment
        """
        logger.debug(f"{self.agent_name} analyzing input: {input_data}")

        # Calculate individual contributions
        cape_hgzn_contrib = self._calculate_cape_hgzn_contribution(
            input_data.cape_hgzn_j_kg
        )
        refl_contrib = self._calculate_reflectivity_contribution(
            input_data.max_dbz
        )
        tbss_contrib = self._calculate_tbss_contribution(
            input_data.tbss_present
        )
        shi_contrib = self._calculate_shi_contribution(
            input_data.shi_value
        )

        # Base hail size from hail growth zone CAPE
        base_hail_size_in = self._calculate_base_hail_size(
            input_data.cape_hgzn_j_kg, input_data.freezing_level_m
        )
        
        # Apply reflectivity enhancement
        refl_enhanced = base_hail_size_in * (1.0 + cape_hgzn_contrib * 0.3)
        
        # Apply TBSS enhancement (indicates strong updraft and hail growth)
        tbss_enhanced = refl_enhanced * (1.0 + tbss_contrib * 0.4)
        
        # Apply SHI enhancement (empirical hail index)
        shi_enhanced = tbss_enhanced * (1.0 + shi_contrib * 0.5)
        
        # Calculate MESH (Maximum Expected Size of Hail)
        mesh_estimate = self._calculate_mesh(
            input_data, base_hail_size_in, cape_hgzn_contrib, 
            refl_contrib, tbss_contrib, shi_contrib
        )
        
        # Use the maximum of the enhanced estimate and MESH
        max_hail_size_in = max(shi_enhanced, mesh_estimate)
        
        # Convert to mm
        max_hail_size_mm = max_hail_size_in * 25.4

        # Calculate confidence
        confidence = self._calculate_confidence(input_data)

        # Generate analysis notes
        analysis_notes = self._generate_analysis_notes(
            input_data, cape_hgzn_contrib, refl_contrib, tbss_contrib, 
            shi_contrib, base_hail_size_in, mesh_estimate, max_hail_size_in
        )

        output = SMASHOutput(
            max_hail_size_mm=max_hail_size_mm,
            max_hail_size_in=max_hail_size_in,
            cape_hgzn_contribution=cape_hgzn_contrib,
            reflectivity_contribution=refl_contrib,
            tbss_contribution=tbss_contrib,
            shi_contribution=shi_contrib,
            mesh_estimate=mesh_estimate,
            confidence=confidence,
            analysis_notes=analysis_notes
        )

        logger.info(f"{self.agent_name} analysis complete: Max hail size={max_hail_size_in:.1f}\"")
        return output

    def _calculate_cape_hgzn_contribution(self, cape_hgzn_j_kg: float) -> float:
        """Calculate CAPE in hail growth zone contribution to hail size."""
        # Hail growth zone CAPE: -10°C to -30°C layer
        # Values > 1000 J/kg in this zone support strong hail growth
        if cape_hgzn_j_kg >= 2000:
            return 1.0
        elif cape_hgzn_j_kg >= 1000:
            return (cape_hgzn_j_kg - 1000) / 1000  # 0 to 1
        else:
            return cape_hgzn_j_kg / 1000  # 0 to 1 (but scaled lower)

    def _calculate_reflectivity_contribution(self, max_dbz: float) -> float:
        """Calculate radar reflectivity contribution to hail size."""
        # Strong correlation between radar reflectivity and hail size
        # 60 dBZ ≈ pea size (0.25"), 65 dBZ ≈ nickel (0.88"), 
        # 70 dBZ ≈ quarter (1.00"), 75 dBZ ≈ golf ball (1.75")
        if max_dbz >= 75:
            return 1.0
        elif max_dbz >= 65:
            return (max_dbz - 65) / 10  # 0 to 1 from 65-75 dBZ
        else:
            return max(0.0, (max_dbz - 60) / 10)  # 0 to 0.5 from 60-65 dBZ

    def _calculate_tbss_contribution(self, tbss_present: bool) -> float:
        """Calculate Three-Body Scatter Spikes contribution."""
        # TBSS indicates large hail and strong updrafts
        return 1.0 if tbss_present else 0.0

    def _calculate_shi_contribution(self, shi_value: float) -> float:
        """Calculate Severe Hail Index contribution."""
        # Severe Hail Index: values > 1.0 indicate significant hail threat
        # Typical range: 0 to 10+
        if shi_value >= 5.0:
            return 1.0
        elif shi_value >= 1.0:
            return (shi_value - 1.0) / 4.0  # 0 to 1 from 1-5
        else:
            return max(0.0, shi_value / 1.0)  # 0 to 1 from 0-1

    def _calculate_base_hail_size(self, cape_hgzn_j_kg: float,
                                 freezing_level_m: float) -> float:
        """Calculate base hail size from hail growth zone CAPE and freezing level."""
        # Higher CAPE in hail growth zone = stronger updrafts = larger hail
        # Lower freezing level = more time for hail to grow = larger hail
        
        # Base size from CAPE (empirical)
        if cape_hgzn_j_kg >= 1500:
            base_from_cape = 1.0  # ~1 inch
        elif cape_hgzn_j_kg >= 1000:
            base_from_cape = 0.5 + (cape_hgzn_j_kg - 1000) / 1000 * 0.5  # 0.5 to 1.0
        elif cape_hgzn_j_kg >= 500:
            base_from_cape = cape_hgzn_j_kg / 1000 * 0.5  # 0 to 0.5
        else:
            base_from_cape = 0.25  # Minimum ~0.25 inch
            
        # Freezing level adjustment: lower freezing level = more growth time
        # Typical freezing level: 3000-4000m
        # Every 500m lower = ~0.25 inch increase in hail size
        fl_adjustment = max(0, (4000 - freezing_level_m) / 500 * 0.25)
        
        return base_from_cape + fl_adjustment

    def _calculate_mesh(self, input_data: SMASHInput,
                       base_size: float, cape_contrib: float,
                       refl_contrib: float, tbss_contrib: float,
                       shi_contrib: float) -> float:
        """Calculate Maximum Expected Size of Hail (MESH)."""
        # MESH combines multiple indicators for a consensus estimate
        
        # Start with base size from hail growth zone CAPE
        mesh = base_size
        
        # Enhance with radar evidence
        if input_data.max_dbz >= 70:
            mesh += 0.5  # Significant enhancement for high DBZ
        elif input_data.max_dbz >= 65:
            mesh += 0.25  # Moderate enhancement
            
        # Enhance with TBSS
        if input_data.tbss_present:
            mesh += 0.75  # TBSS strongly suggests large hail
            
        # Enhance with SHI
        if input_data.shi_value >= 2.0:
            mesh += input_data.shi_value * 0.25  # SHI scaling
            
        # Apply storm motion and inflow modifiers
        # Slower storm motion = more hail growth time
        if input_data.storm_kt is not None and input_data.storm_kt < 15:
            mesh *= 1.2  # 20% increase for slow-moving storms
        elif input_data.storm_kt is not None and input_data.storm_kt > 30:
            mesh *= 0.8  # 20% decrease for fast-moving storms
            
        # Strong inflow supports hail growth
        if input_data.inflow_kt is not None and input_data.inflow_kt > 40:
            mesh *= 1.15  # 15% increase for strong inflow
            
        return mesh

    def _calculate_confidence(self, input_data: SMASHInput) -> float:
        """Calculate confidence based on data completeness and physical consistency."""
        confidence = 0.6  # Base confidence
        
        # Check for presence of key parameters
        key_params = [
            input_data.freezing_level_m is not None,
            input_data.wet_bulb_zero_m is not None,
            input_data.cape_hgzn_j_kg is not None,
            input_data.max_dbz is not None,
            input_data.tbss_present is not None,
            input_data.shi_value is not None
        ]
        
        key_available = sum(key_params)
        confidence += (key_available / len(key_params)) * 0.3  # Up to 0.3 boost
        
        # Bonus for having storm motion and inflow data
        if input_data.storm_kt is not None:
            confidence += 0.05
        if input_data.inflow_kt is not None:
            confidence += 0.05
            
        # Penalty for implausible combinations
        # Example: High CAPE hail growth zone but low freezing level is inconsistent
        # (high CAPE usually correlates with higher freezing levels in warm seasons)
        if input_data.cape_hgzn_j_kg > 1500 and input_data.freezing_level_m < 2500:
            confidence -= 0.15  # Unusually low freezing level for strong hail growth CAPE
            
        # Example: Weak radar signals but high SHI is questionable
        if input_data.max_dbz < 60 and input_data.shi_value > 3.0:
            confidence -= 0.2  # SHI should correlate with radar evidence
            
        return max(0.0, min(confidence, 1.0))

    def _generate_analysis_notes(self, input_data: SMASHInput,
                                cape_hgzn_contrib: float, refl_contrib: float,
                                tbss_contrib: float, shi_contrib: float,
                                base_hail_size_in: float, mesh_estimate: float,
                                max_hail_size_in: float) -> str:
        """Generate human-readable analysis notes."""
        notes = []
        
        # Freezing level assessment
        if input_data.freezing_level_m <= 2500:
            notes.append(f"Freezing level ({input_data.freezing_level_m:.0f}m) is low - excellent hail growth time")
        elif input_data.freezing_level_m <= 3500:
            notes.append(f"Freezing level ({input_data.freezing_level_m:.0f}m) is moderate - adequate hail growth time")
        else:
            notes.append(f"Freezing level ({input_data.freezing_level_m:.0f}m) is high - limited hail growth time")
            
        # Wet-bulb zero assessment (important for hail melting)
        wb_zero_diff = input_data.wet_bulb_zero_m - input_data.freezing_level_m
        if wb_zero_diff <= 500:
            notes.append(f"Wet-bulb zero ({input_data.wet_bulb_zero_m:.0f}m) near freezing level - minimal melting below cloud")
        elif wb_zero_diff <= 1500:
            notes.append(f"Wet-bulb zero ({input_data.wet_bulb_zero_m:.0f}m) moderately above freezing - some melting possible")
        else:
            notes.append(f"Wet-bulb zero ({input_data.wet_bulb_zero_m:.0f}m) high above freezing - significant melting likely")
            
        # Hail growth zone CAPE assessment
        if input_data.cape_hgzn_j_kg >= 2000:
            notes.append(f"Hail growth zone CAPE ({input_data.cape_hgzn_j_kg:.0f} J/kg) is very high - strong updrafts for hail growth")
        elif input_data.cape_hgzn_j_kg >= 1000:
            notes.append(f"Hail growth zone CAPE ({input_data.cape_hgzn_j_kg:.0f} J/kg) is high - good updrafts for hail growth")
        elif input_data.cape_hgzn_j_kg >= 500:
            notes.append(f"Hail growth zone CAPE ({input_data.cape_hgzn_j_kg:.0f} J/kg) is moderate - modest updrafts for hail growth")
        else:
            notes.append(f"Hail growth zone CAPE ({input_data.cape_hgzn_j_kg:.0f} J/kg) is low - weak updrafts limit hail growth")
            
        # Radar reflectivity assessment
        if input_data.max_dbz >= 70:
            notes.append(f"Max DBZ ({input_data.max_dbz:.0f}) indicates very large hail possible (>1.00 inch)")
        elif input_data.max_dbz >= 65:
            notes.append(f"Max DBZ ({input_data.max_dbz:.0f}) indicates large hail possible (0.88-1.00 inch)")
        elif input_data.max_dbz >= 60:
            notes.append(f"Max DBZ ({input_data.max_dbz:.0f}) indicates moderate hail possible (0.25-0.88 inch)")
        else:
            notes.append(f"Max DBZ ({input_data.max_dbz:.0f}) indicates limited hail signal (<0.25 inch)")
            
        # TBSS assessment
        if input_data.tbss_present:
            notes.append("Three-Body Scatter Spikes (TBSS) present - indicates large hail and strong updrafts")
        else:
            notes.append("No Three-Body Scatter Spikes (TBSS) detected")
            
        # SHI assessment
        if input_data.shi_value >= 3.0:
            notes.append(f"Severe Hail Index ({input_data.shi_value:.2f}) indicates significant hail threat")
        elif input_data.shi_value >= 1.0:
            notes.append(f"Severe Hail Index ({input_data.shi_value:.2f}) indicates marginal hail threat")
        else:
            notes.append(f"Severe Hail Index ({input_data.shi_value:.2f}) indicates minimal hail threat")
            
        # Hail size assessment
        hail_size_in = max_hail_size_in
        if hail_size_in >= 2.0:
            notes.append(f"EXPECTED HAIL SIZE: {hail_size_in:.1f} inch (50+ mm) - very large hail, significant damage possible")
        elif hail_size_in >= 1.5:
            notes.append(f"EXPECTED HAIL SIZE: {hail_size_in:.1f} inch (38+ mm) - large hail, damaging to property")
        elif hail_size_in >= 1.0:
            notes.append(f"EXPECTED HAIL SIZE: {hail_size_in:.1f} inch (25+ mm) - severe hail threshold reached")
        elif hail_size_in >= 0.75:
            notes.append(f"EXPECTED HAIL SIZE: {hail_size_in:.1f} inch (19+ mm) - significant hail, possible damage")
        elif hail_size_in >= 0.50:
            notes.append(f"EXPECTED HAIL SIZE: {hail_size_in:.1f} inch (13+ mm) - marginal severe hail")
        else:
            notes.append(f"EXPECTED HAIL SIZE: {hail_size_in:.1f} inch (<13 mm) - mostly non-severe hail")
            
        # MESH comparison
        if mesh_estimate > base_hail_size_in * 1.5:
            notes.append(f"MESH estimate ({mesh_estimate:.2f} inch) significantly exceeds base size - strong radar/SSI support")
        elif mesh_estimate > base_hail_size_in:
            notes.append(f"MESH estimate ({mesh_estimate:.2f} inch) moderately exceeds base size - good consensus")
        else:
            notes.append(f"MESH estimate ({mesh_estimate:.2f} inch) similar to or less than base size - CAPE-driven estimate")
            
        return "; ".join(notes)

    def get_agent_info(self) -> Dict[str, Any]:
        """Return agent metadata."""
        return {
            "name": self.agent_name,
            "acronym": "S.M.A.S.H.",
            "full_name": "Severe Meteorological Assessment of Solid Hazards",
            "threat_domain": self.threat_domain,
            "primary_function": "Severe hail analysis focusing on hail growth zone CAPE, radar reflectivity, TBSS, SHI, and MESH",
            "output_description": "Maximum expected hail size assessment"
        }