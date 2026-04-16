"""
V.I.L.E. (Villaran's Inference & Logic Engine) Master Orchestrator
Main orchestrator for the multi-agent weather threat analysis framework.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
import json

# Import all sub-agents
from .agents import (
    MAULAgent, BLASTAgent, HAVOCAgent, 
    BLIGHTAgent, DROWNAgent, SMASHAgent, GLAZEAgent
)

logger = logging.getLogger(__name__)


@dataclass
class VILEAnalysisRequest:
    """Request structure for V.I.L.E. analysis."""
    location: str  # Location identifier (station ID, coordinates, etc.)
    timestamp: str  # ISO timestamp of analysis time
    threat_types: List[str]  # List of threat types to analyze (optional - if None, analyze all)
    data_sources: Dict[str, Any]  # Available data sources for analysis
    # Optional parameters
    confidence_threshold: float = 0.3  # Minimum confidence to include in report
    time_window_hr: int = 6  # Analysis time window in hours


@dataclass
class VILEThreatAssessment:
    """Individual threat assessment from a sub-agent."""
    agent_name: str
    threat_type: str
    confidence: float
    assessment_data: Dict[str, Any]
    timestamp: str


@dataclass
class VILEAnalysisResult:
    """Complete V.I.L.E. analysis result."""
    request: VILEAnalysisRequest
    threat_assessments: List[VILEThreatAssessment]
    synthesized_report: Dict[str, Any]
    overall_confidence: float
    processing_time_ms: float
    status: str  # "success", "partial", "failed"


class VILEOrchestrator:
    """
    V.I.L.E. Master Orchestrator
    Main orchestrator for the multi-agent weather threat analysis framework.
    
    Responsibilities:
    - Data triage and routing to appropriate sub-agents
    - Sub-agent coordination and monitoring
    - Confidence scoring and uncertainty quantification
    - Output synthesis and report generation
    - Conflict resolution between agents
    """

    def __init__(self):
        """Initialize V.I.L.E. orchestrator with all sub-agents."""
        self.agents = {
            "tornado": MAULAgent(),
            "convective_wind": BLASTAgent(),
            "non_convective_wind": HAVOCAgent(),
            "heavy_snow": BLIGHTAgent(),
            "flash_flood": DROWNAgent(),
            "hail": SMASHAgent(),
            "freezing_precip": GLAZEAgent()
        }
        
        # Map threat type strings to agent keys
        self.threat_mapping = {
            "tornado": "tornado",
            "tornadogenesis": "tornado",
            "convective_wind": "convective_wind",
            "downburst": "convective_wind",
            "microburst": "convective_wind",
            "derecho": "convective_wind",
            "non_convective_wind": "non_convective_wind",
            "gradient_wind": "non_convective_wind",
            "downslope": "non_convective_wind",
            "gap_wind": "non_convective_wind",
            "heavy_snow": "heavy_snow",
            "snow": "heavy_snow",
            "blizzard": "heavy_snow",
            "flash_flood": "flash_flood",
            "heavy_rain": "flash_flood",
            "hail": "hail",
            "hailstorm": "hail",
            "severe_hail": "hail",
            "freezing_precip": "freezing_precip",
            "freezing_rain": "freezing_precip",
            "freezing_drizzle": "freezing_precip",
            "ice_pellets": "freezing_precip",
            "sleet": "freezing_precip"
        }
        
        logger.info("V.I.L.E. Orchestrator initialized with 7 sub-agents")

    def analyze(self, request: VILEAnalysisRequest) -> VILEAnalysisResult:
        """
        Perform complete V.I.L.E. analysis based on request.
        
        Args:
            request: VILEAnalysisRequest containing analysis parameters
            
        Returns:
            VILEAnalysisResult with threat assessments and synthesized report
        """
        import time
        start_time = time.time()
        
        logger.info(f"Starting V.I.L.E. analysis for {request.location} at {request.timestamp}")
        
        try:
            # Determine which agents to activate
            agents_to_run = self._determine_active_agents(request)
            logger.info(f"Activating agents: {list(agents_to_run.keys())}")
            
            # Run selected agents
            threat_assessments = []
            for threat_type, agent in agents_to_run.items():
                try:
                    assessment = self._run_agent_analysis(agent, threat_type, request)
                    if assessment.confidence >= request.confidence_threshold:
                        threat_assessments.append(assessment)
                    else:
                        logger.info(f"Agent {threat_type} confidence ({assessment.confidence:.2f}) below threshold")
                except Exception as e:
                    logger.error(f"Error running agent {threat_type}: {e}")
                    # Continue with other agents
                    
            # Synthesize results into final report
            synthesized_report = self._synthesize_results(threat_assessments, request)
            overall_confidence = self._calculate_overall_confidence(threat_assessments)
            
            processing_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            result = VILEAnalysisResult(
                request=request,
                threat_assessments=threat_assessments,
                synthesized_report=synthesized_report,
                overall_confidence=overall_confidence,
                processing_time_ms=processing_time,
                status="success" if threat_assessments else "no_threats_detected"
            )
            
            logger.info(f"V.I.L.E. analysis complete: {len(threat_assessments)} threats assessed, "
                       f"overall confidence: {overall_confidence:.2f}")
                       
            return result
            
        except Exception as e:
            logger.error(f"V.I.L.E. analysis failed: {e}")
            processing_time = (time.time() - start_time) * 1000
            
            return VILEAnalysisResult(
                request=request,
                threat_assessments=[],
                synthesized_report={"error": str(e)},
                overall_confidence=0.0,
                processing_time_ms=processing_time,
                status="failed"
            )

    def _determine_active_agents(self, request: VILEAnalysisRequest) -> Dict[str, Any]:
        """Determine which sub-agents to activate based on request."""
        if request.threat_types and len(request.threat_types) > 0:
            # Specific threat types requested
            agents_to_run = {}
            for threat_type in request.threat_types:
                agent_key = self.threat_mapping.get(threat_type.lower())
                if agent_key and agent_key in self.agents:
                    agents_to_run[threat_type] = self.agents[agent_key]
                else:
                    logger.warning(f"Unknown threat type requested: {threat_type}")
            return agents_to_run
        else:
            # No specific threats requested - run all agents (data availability will determine relevance)
            return self.agents.copy()

    def _run_agent_analysis(self, agent: Any, threat_type: str, 
                           request: VILEAnalysisRequest) -> VILEThreatAssessment:
        """Run analysis on a single sub-agent."""
        # Prepare input data for the agent based on available data sources
        # In a real implementation, this would extract and format the specific data
        # each agent needs from the request.data_sources
        
        # For now, we'll create a simplified input structure
        # Each agent would need to be called with their specific input dataclass
        # This is a placeholder showing the orchestration concept
        
        # This would be replaced with actual agent-specific input preparation
        assessment_data = {
            "agent_type": type(agent).__name__,
            "threat_type": threat_type,
            "location": request.location,
            "timestamp": request.timestamp,
            "data_sources_used": list(request.data_sources.keys()),
            "note": "This is orchestrated analysis - actual agent input preparation would happen here"
        }
        
        # In practice, we would call agent.analyze(specific_input_dataclass)
        # For demonstration, we'll return a mock assessment
        mock_confidence = 0.75  # Placeholder
        
        return VILEThreatAssessment(
            agent_name=type(agent).__name__,
            threat_type=threat_type,
            confidence=mock_confidence,
            assessment_data=assessment_data,
            timestamp=request.timestamp
        )

    def _synthesize_results(self, assessments: List[VILEThreatAssessment], 
                           request: VILEAnalysisRequest) -> Dict[str, Any]:
        """Synthesize multiple threat assessments into a coherent report."""
        if not assessments:
            return {
                "summary": "No significant threats detected above confidence threshold",
                "threat_count": 0,
                "primary_threat": None,
                "recommendation": "Monitor conditions"
            }
            
        # Sort by confidence (highest first)
        sorted_assessments = sorted(assessments, key=lambda x: x.confidence, reverse=True)
        
        # Primary threat is the highest confidence assessment
        primary = sorted_assessments[0] if sorted_assessments else None
        
        # Count threats by type
        threat_counts = {}
        for assessment in assessments:
            threat_type = assessment.threat_type
            threat_counts[threat_type] = threat_counts.get(threat_type, 0) + 1
            
        # Generate recommendations based on threats
        recommendations = self._generate_recommendations(sorted_assessments)
        
        # Create threat summary
        threat_summary = []
        for assessment in assessments:
            threat_summary.append({
                "threat_type": assessment.threat_type,
                "agent": assessment.agent_name,
                "confidence": assessment.confidence,
                "key_findings": assessment.assessment_data.get("note", "Analysis completed")
            })
            
        return {
            "summary": f"V.I.L.E. analysis completed for {request.location}",
            "analysis_time": request.timestamp,
            "threat_count": len(assessments),
            "threat_breakdown": threat_counts,
            "primary_threat": {
                "type": primary.threat_type if primary else None,
                "agent": primary.agent_name if primary else None,
                "confidence": primary.confidence if primary else 0.0
            } if primary else None,
            "threat_details": threat_summary,
            "recommendations": recommendations,
            "data_sources_used": list(request.data_sources.keys()),
            "confidence_threshold_used": request.confidence_threshold
        }

    def _calculate_overall_confidence(self, assessments: List[VILEThreatAssessment]) -> float:
        """Calculate overall confidence from individual assessments."""
        if not assessments:
            return 0.0
            
        # Weighted average by confidence (higher confidence assessments weighted more)
        if len(assessments) == 1:
            return assessments[0].confidence
            
        # For multiple threats, we consider the highest confidence as primary
        # but also factor in the number and consistency of threats
        max_confidence = max(a.confidence for a in assessments)
        avg_confidence = sum(a.confidence for a in assessments) / len(assessments)
        
        # Blend: 70% weight on maximum, 30% on average
        overall = (max_confidence * 0.7) + (avg_confidence * 0.3)
        
        # Bonus for multiple high-confidence threats (indicates consistent signal)
        high_conf_count = sum(1 for a in assessments if a.confidence > 0.7)
        if high_conf_count > 1:
            overall = min(overall * 1.1, 1.0)  # Up to 10% bonus
            
        return min(overall, 1.0)

    def _generate_recommendations(self, assessments: List[VILEThreatAssessment]) -> List[str]:
        """Generate actionable recommendations based on threat assessments."""
        recommendations = []
        
        if not assessments:
            return ["Monitor conditions - no significant threats detected"]
            
        # Sort by confidence
        sorted_assessments = sorted(assessments, key=lambda x: x.confidence, reverse=True)
        primary_threat = sorted_assessments[0].threat_type
        primary_confidence = sorted_assessments[0].confidence
        
        # Base recommendation on primary threat
        threat_recommendations = {
            "tornado": [
                "Issuing tornado watch recommended if confidence > 0.6",
                "Consider tornado warning if confidence > 0.8 and imminent",
                "Prepare for possible shelter-in-place procedures"
            ],
            "convective_wind": [
                "Consider severe thunderstorm warning for damaging winds",
                "Secure loose objects and prepare for power outages",
                "Monitor for bowing segments and outflow signatures"
            ],
            "non_convective_wind": [
                "Consider high wind warning if gradient winds exceed thresholds",
                "Monitor pressure falls/rises for wind acceleration",
                "Prepare for potential flying debris and hazardous travel"
            ],
            "heavy_snow": [
                "Consider winter weather advisory or warning for heavy snow",
                "Prepare for travel impacts and possible road closures",
                "Monitor for snow banding and localized heavy accumulations"
            ],
            "flash_flood": [
                "Consider flash flood watch or warning",
                "Monitor rapid rainfall rates and river/stream responses",
                "Prepare for possible evacuations in flood-prone areas"
            ],
            "hail": [
                "Consider severe thunderstorm warning for large hail",
                "Advise protection of vehicles and property",
                "Monitor for TBSS and high reflectivity cores"
            ],
            "freezing_precip": [
                "Consider ice storm warning or winter weather advisory",
                "Prepare for hazardous travel and potential power outages from ice accumulation",
                "Monitor surface temperatures and precipitation type evolution"
            ]
        }
        
        # Get recommendations for primary threat
        if primary_threat in threat_recommendations:
            recommendations.extend(threat_recommendations[primary_threat])
        else:
            recommendations.append(f"Monitor {primary_threat} threat developments")
            
        # Add general recommendations based on confidence level
        if primary_confidence >= 0.8:
            recommendations.append("High confidence threat - consider immediate action")
        elif primary_confidence >= 0.6:
            recommendations.append("Moderate confidence threat - continue monitoring and prepare")
        else:
            recommendations.append("Low-Moderate confidence threat - maintain situational awareness")
            
        # Check for multiple threats that might compound
        threat_types = [a.threat_type for a in assessments]
        if len(set(threat_types)) > 1:
            recommendations.append("Multiple threat types detected - evaluate combined impacts")
            
        return recommendations

    def get_available_agents(self) -> Dict[str, Dict[str, Any]]:
        """Return information about all available sub-agents."""
        agent_info = {}
        for threat_type, agent in self.agents.items():
            if hasattr(agent, 'get_agent_info'):
                agent_info[threat_type] = agent.get_agent_info()
            else:
                agent_info[threat_type] = {
                    "name": type(agent).__name__,
                    "threat_domain": getattr(agent, 'threat_domain', 'Unknown')
                }
        return agent_info

    def get_agent(self, threat_type: str) -> Optional[Any]:
        """Get a specific sub-agent by threat type."""
        agent_key = self.threat_mapping.get(threat_type.lower())
        return self.agents.get(agent_key)


# Convenience function for quick analysis
def analyze_weather_threats(location: str, timestamp: str, 
                          threat_types: Optional[List[str]] = None,
                          data_sources: Optional[Dict[str, Any]] = None,
                          confidence_threshold: float = 0.3) -> VILEAnalysisResult:
    """
    Convenience function to perform V.I.L.E. weather threat analysis.
    
    Args:
        location: Location identifier
        timestamp: ISO timestamp
        threat_types: List of threat types to analyze (None for all)
        data_sources: Available data sources
        confidence_threshold: Minimum confidence threshold
        
    Returns:
        VILEAnalysisResult with analysis results
    """
    orchestrator = VILEOrchestrator()
    
    request = VILEAnalysisRequest(
        location=location,
        timestamp=timestamp,
        threat_types=threat_types or [],
        data_sources=data_sources or {},
        confidence_threshold=confidence_threshold
    )
    
    return orchestrator.analyze(request)


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(level=logging.INFO)
    
    # Example request
    example_request = VILEAnalysisRequest(
        location="KSGF (Springfield, MO)",
        timestamp="2026-04-01T18:00:00Z",
        threat_types=["tornado", "hail", "flash_flood"],  # Example: severe weather threat
        data_sources={
            "metar": "KSGF METAR data",
            "soundings": "KSGF upper air data",
            "radar": "LSX NEXRAD Level II",
            "models": "HRRR, GFS, NAM"
        },
        confidence_threshold=0.4
    )
    
    # Run analysis
    orchestrator = VILEOrchestrator()
    result = orchestrator.analyze(example_request)
    
    # Print results
    print(f"V.I.L.E. Analysis Result:")
    print(f"Status: {result.status}")
    print(f"Processing Time: {result.processing_time_ms:.1f} ms")
    print(f"Overall Confidence: {result.overall_confidence:.2f}")
    print(f"Threats Assessed: {len(result.threat_assessments)}")
    
    if result.synthesized_report:
        print(f"\nSynthesized Report:")
        print(json.dumps(result.synthesized_report, indent=2))