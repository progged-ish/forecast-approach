"""
M.A.U.L. - Mesocyclone Analysis & Updraft Locator
Specialized sub-agent for tornadogenesis analysis in the V.I.L.E. framework.

Focus Parameters:
- LCL heights (< 1000m = favorable)
- 0-1km bulk shear (> 15-20 knots)
- 0-6km bulk shear (> 40 knots for supercells)
- 0-1km SRH (> 100 m²/s²)
- 0-3km SRH (> 250 m²/s²)
- Significant Tornado Parameter (STP > 1.0)

Output: Tornado probability assessment with EF2+ potential indicator
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class MAULInput:
    """Input data structure for M.A.U.L. analysis."""
    lcl_height_m: float  # LCL height in meters
    bulk_shear_0_1km_kt: float  # 0-1km bulk shear in knots
    bulk_shear_0_6km_kt: float  # 0-6km bulk shear in knots
    srh_0_1km_m2_s2: float  # 0-1km Storm Relative Helicity in m²/s²
    srh_0_3km_m2_s2: float  # 0-3km Storm Relative Helicity in m²/s²
    # Optional parameters for enhanced analysis
    cape_j_kg: Optional[float] = None  # CAPE in J/kg
    cin_j_kg: Optional[float] = None   # CIN in J/kg
    storm_motion_kt: Optional[float] = None  # Storm motion in knots


@dataclass
class MAULOutput:
    """Output data structure from M.A.U.L. analysis."""
    tornado_probability: float  # 0.0 to 1.0
    ef2_plus_potential: bool   # True if EF2+ tornado potential detected
    stp_value: Optional[float] = None  # Significant Tornado Parameter
    analysis_notes: str = ""   # Additional analysis details
    confidence: float = 0.0    # Confidence in the assessment (0.0 to 1.0)


class MAULAgent:
    """
    M.A.U.L. - Mesocyclone Analysis & Updraft Locator
    Specialized agent for tornadogenesis analysis.
    """

    def __init__(self):
        self.agent_name = "M.A.U.L."
        self.threat_domain = "Tornadogenesis"
        logger.info(f"Initialized {self.agent_name} agent")

    def analyze(self, input_data: MAULInput) -> MAULOutput:
        """
        Perform tornadogenesis analysis based on input parameters.

        Args:
            input_data: MAULInput containing atmospheric parameters

        Returns:
            MAULOutput with tornado probability assessment
        """
        logger.debug(f"{self.agent_name} analyzing input: {input_data}")

        # Initialize scoring components
        lcl_score = self._score_lcl_height(input_data.lcl_height_m)
        shear_0_1_score = self._score_0_1km_shear(input_data.bulk_shear_0_1km_kt)
        shear_0_6_score = self._score_0_6km_shear(input_data.bulk_shear_0_6km_kt)
        srh_0_1_score = self._score_srh_0_1km(input_data.srh_0_1km_m2_s2)
        srh_0_3_score = self._score_srh_0_3km(input_data.srh_0_3km_m2_s2)

        # Calculate STP if we have enough data
        stp_value = self._calculate_stp(input_data)
        stp_score = self._score_stp(stp_value) if stp_value is not None else 0.0

        # Combine scores (weighted average)
        weights = {
            'lcl': 0.20,
            'shear_0_1': 0.20,
            'shear_0_6': 0.15,
            'srh_0_1': 0.15,
            'srh_0_3': 0.15,
            'stp': 0.15
        }

        component_scores = {
            'lcl': lcl_score,
            'shear_0_1': shear_0_1_score,
            'shear_0_6': shear_0_6_score,
            'srh_0_1': srh_0_1_score,
            'srh_0_3': srh_0_3_score,
            'stp': stp_score
        }

        # Calculate weighted probability
        tornado_probability = sum(
            component_scores[key] * weights[key] 
            for key in weights.keys()
        )

        # Determine EF2+ potential (simplified heuristic)
        ef2_plus_potential = (
            tornado_probability > 0.6 and
            input_data.bulk_shear_0_6km_kt > 40 and
            input_data.srh_0_1km_m2_s2 > 100
        )

        # Calculate confidence based on data completeness
        confidence = self._calculate_confidence(input_data)

        # Generate analysis notes
        analysis_notes = self._generate_analysis_notes(
            input_data, lcl_score, shear_0_1_score, shear_0_6_score,
            srh_0_1_score, srh_0_3_score, stp_value, stp_score
        )

        output = MAULOutput(
            tornado_probability=min(max(tornado_probability, 0.0), 1.0),
            ef2_plus_potential=ef2_plus_potential,
            stp_value=stp_value,
            analysis_notes=analysis_notes,
            confidence=confidence
        )

        logger.info(f"{self.agent_name} analysis complete: P(tornado)={tornado_probability:.2f}")
        return output

    def _score_lcl_height(self, lcl_height_m: float) -> float:
        """Score LCL height: lower is better for tornadoes."""
        if lcl_height_m <= 500:
            return 1.0
        elif lcl_height_m <= 1000:
            return 1.0 - ((lcl_height_m - 500) / 500) * 0.5  # Linear decrease to 0.5
        else:
            return max(0.0, 0.5 - ((lcl_height_m - 1000) / 1000) * 0.5)  # Further decrease

    def _score_0_1km_shear(self, shear_kt: float) -> float:
        """Score 0-1km bulk shear: 15-20+ knots favorable."""
        if shear_kt >= 20:
            return 1.0
        elif shear_kt >= 15:
            return (shear_kt - 15) / 5  # Linear from 0 to 1
        else:
            return max(0.0, shear_kt / 15)  # Proportional below threshold

    def _score_0_6km_shear(self, shear_kt: float) -> float:
        """Score 0-6km bulk shear: >40 knots favorable for supercells."""
        if shear_kt >= 40:
            return 1.0
        elif shear_kt >= 25:
            return (shear_kt - 25) / 15  # Linear from 0 to 1
        else:
            return max(0.0, shear_kt / 25)  # Proportional below threshold

    def _score_srh_0_1km(self, srh_m2_s2: float) -> float:
        """Score 0-1km SRH: >100 m²/s² favorable."""
        if srh_m2_s2 >= 150:
            return 1.0
        elif srh_m2_s2 >= 100:
            return (srh_m2_s2 - 100) / 50  # Linear from 0 to 1
        else:
            return max(0.0, srh_m2_s2 / 100)  # Proportional below threshold

    def _score_srh_0_3km(self, srh_m2_s2: float) -> float:
        """Score 0-3km SRH: >250 m²/s² favorable."""
        if srh_m2_s2 >= 300:
            return 1.0
        elif srh_m2_s2 >= 250:
            return (srh_m2_s2 - 250) / 50  # Linear from 0 to 1
        else:
            return max(0.0, srh_m2_s2 / 250)  # Proportional below threshold

    def _calculate_stp(self, input_data: MAULInput) -> Optional[float]:
        """
        Calculate Significant Tornado Parameter (STP).
        STP = (CAPE/1000) * ((2000 - LCL)/1500) * (SRH_0_1km/100) * (0-6km Shear/20) * ((200 - 0-1km Shear)/125)
        Note: This is a simplified version - actual STP calculation varies.
        """
        try:
            # Requires CAPE for proper calculation
            if input_data.cape_j_kg is None:
                logger.warning("CAPE data missing for STP calculation")
                return None

            # Simplified STP calculation
            cape_term = min(input_data.cape_j_kg / 1000, 2.0)  # Cap at 2.0
            lcl_term = max(0, (2000 - input_data.lcl_height_m * 3.28)) / 1500  # Convert m to ft
            srh_term = input_data.srh_0_1km_m2_s2 / 100
            shear_term = input_data.bulk_shear_0_6km_kt / 20
            shear_0_1_term = max(0, (20 - input_data.bulk_shear_0_1km_kt)) / 125

            stp = cape_term * lcl_term * srh_term * shear_term * shear_0_1_term
            return max(0.0, stp)  # Ensure non-negative

        except Exception as e:
            logger.error(f"Error calculating STP: {e}")
            return None

    def _score_stp(self, stp_value: Optional[float]) -> float:
        """Score STP: >1.0 indicates significant tornado potential."""
        if stp_value is None:
            return 0.0
        elif stp_value >= 1.0:
            return min(1.0, stp_value / 2.0)  # Cap at 2.0 for scoring
        else:
            return stp_value  # Linear from 0 to 1.0

    def _calculate_confidence(self, input_data: MAULInput) -> float:
        """Calculate confidence based on data completeness and quality."""
        # Start with base confidence
        confidence = 0.7

        # Boost for having all core parameters
        core_params_available = all([
            input_data.lcl_height_m is not None,
            input_data.bulk_shear_0_1km_kt is not None,
            input_data.bulk_shear_0_6km_kt is not None,
            input_data.srh_0_1km_m2_s2 is not None,
            input_data.srh_0_3km_m2_s2 is not None
        ])

        if core_params_available:
            confidence += 0.2

        # Boost for having optional parameters
        optional_params = [input_data.cape_j_kg, input_data.cin_j_kg, input_data.storm_motion_kt]
        available_optional = sum(1 for p in optional_params if p is not None)
        confidence += (available_optional / len(optional_params)) * 0.1

        return min(confidence, 1.0)

    def _generate_analysis_notes(self, input_data: MAULInput, lcl_score: float,
                              shear_0_1_score: float, shear_0_6_score: float,
                              srh_0_1_score: float, srh_0_3_score: float,
                              stp_value: Optional[float], stp_score: float) -> str:
        """Generate human-readable analysis notes."""
        notes = []

        # LCL assessment
        if input_data.lcl_height_m < 500:
            notes.append(f"LCL height ({input_data.lcl_height_m:.0f}m) is very favorable (<500m)")
        elif input_data.lcl_height_m < 1000:
            notes.append(f"LCL height ({input_data.lcl_height_m:.0f}m) is favorable (<1000m)")
        else:
            notes.append(f"LCL height ({input_data.lcl_height_m:.0f}m) is unfavorable (>1000m)")

        # Shear assessments
        if input_data.bulk_shear_0_1km_kt >= 20:
            notes.append(f"0-1km shear ({input_data.bulk_shear_0_1km_kt:.0f}kt) is strong (≥20kt)")
        elif input_data.bulk_shear_0_1km_kt >= 15:
            notes.append(f"0-1km shear ({input_data.bulk_shear_0_1km_kt:.0f}kt) is marginal (15-20kt)")
        else:
            notes.append(f"0-1km shear ({input_data.bulk_shear_0_1km_kt:.0f}kt) is weak (<15kt)")

        if input_data.bulk_shear_0_6km_kt >= 40:
            notes.append(f"0-6km shear ({input_data.bulk_shear_0_6km_kt:.0f}kt) supports supercells (≥40kt)")
        elif input_data.bulk_shear_0_6km_kt >= 25:
            notes.append(f"0-6km shear ({input_data.bulk_shear_0_6km_kt:.0f}kt) is modest (25-40kt)")
        else:
            notes.append(f"0-6km shear ({input_data.bulk_shear_0_6km_kt:.0f}kt) is weak (<25kt)")

        # SRH assessments
        if input_data.srh_0_1km_m2_s2 >= 150:
            notes.append(f"0-1km SRH ({input_data.srh_0_1km_m2_s2:.0f}) is very favorable (≥150)")
        elif input_data.srh_0_1km_m2_s2 >= 100:
            notes.append(f"0-1km SRH ({input_data.srh_0_1km_m2_s2:.0f}) is favorable (100-150)")
        else:
            notes.append(f"0-1km SRH ({input_data.srh_0_1km_m2_s2:.0f}) is weak (<100)")

        if input_data.srh_0_3km_m2_s2 >= 300:
            notes.append(f"0-3km SRH ({input_data.srh_0_3km_m2_s2:.0f}) is very favorable (≥300)")
        elif input_data.srh_0_3km_m2_s2 >= 250:
            notes.append(f"0-3km SRH ({input_data.srh_0_3km_m2_s2:.0f}) is favorable (250-300)")
        else:
            notes.append(f"0-3km SRH ({input_data.srh_0_3km_m2_s2:.0f}) is weak (<250)")

        # STP assessment
        if stp_value is not None:
            if stp_value >= 1.0:
                notes.append(f"STP ({stp_value:.2f}) indicates significant tornado potential (≥1.0)")
            elif stp_value >= 0.5:
                notes.append(f"STP ({stp_value:.2f}) suggests moderate tornado potential (0.5-1.0)")
            else:
                notes.append(f"STP ({stp_value:.2f}) indicates low tornado potential (<0.5)")
        else:
            notes.append("STP calculation not available (missing CAPE data)")

        return "; ".join(notes)

    def get_agent_info(self) -> Dict[str, Any]:
        """Return agent metadata."""
        return {
            "name": self.agent_name,
            "acronym": "M.A.U.L.",
            "full_name": "Mesocyclone Analysis & Updraft Locator",
            "threat_domain": self.threat_domain,
            "primary_function": "Tornadogenesis analysis focusing on LCL heights, shear, SRH, and STP",
            "output_description": "Tornado probability assessment with EF2+ potential indicator"
        }