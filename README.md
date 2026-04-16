# Forecast Approach Project
## V.I.L.E. (Villaran's Inference & Logic Engine) Framework

A production-ready, modular Python implementation of the V.I.L.E. multi-agent weather threat analysis framework.

### Overview

V.I.L.E. is a sophisticated weather forecast analysis system that processes meteorological data through specialized sub-agents, synthesizes threat assessments, and generates actionable forecast packages for operational decision-making.

This project contains the complete implementation of:
- **V.I.L.E. Master Orchestrator** (`vile_orchestrator.py`) - Main orchestration engine
- **Seven Specialized Sub-Agents** (`agents/` directory) - Each focused on a specific weather threat type
- **Data Models and Interfaces** - Standardized input/output structures
- **Requirements and Documentation** - Setup and usage instructions

### Project Structure

```
forecast_approach/
├── vile_orchestrator.py          # Main V.I.L.E. orchestrator
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── agents/                       # Specialized sub-agents package
│   ├── __init__.py               # Package initialization
│   ├── maul_agent.py             # M.A.U.L. - Tornadogenesis analysis
│   ├── blast_agent.py            # B.L.A.S.T. - Convective wind analysis
│   ├── havoc_agent.py            # H.A.V.O.C. - Non-convective wind analysis
│   ├── blight_agent.py           # B.L.I.G.H.T. - Heavy snowfall analysis
│   ├── drown_agent.py            # D.R.O.W.N. - Flash flood analysis
│   ├── smash_agent.py            # S.M.A.S.H. - Severe hail analysis
│   └── glaze_agent.py            # G.L.A.Z.E. - Freezing precipitation analysis
└── documentation/                # Original V.I.L.E. design documents
    ├── VILE_structure.md         # System architecture
    ├── VILE_sub_agents.md        # Sub-agent registry and details
    ├── VILE_master_system_prompt.md # Master orchestrator prompt
    ├── VILE_data_extraction_README.md # Data ingestion guidelines
    ├── VILE_KSAF_51kt_analysis.txt   # Example analysis
    └── VILE_KSAF_virga_bomb_analysis.txt # Example analysis
```

### Sub-Agent Suite

| Agent | Acronym | Threat Type | Primary Function |
|-------|---------|-------------|------------------|
| M.A.U.L. | Mesocyclone Analysis & Updraft Locator | Tornadogenesis | LCL heights, 0-1km shear, SRH, STP |
| B.L.A.S.T. | Boundary Layer Analysis & Squall Tracker | Convective Wind | DCAPE, dry air, bowing lines, MARC |
| H.A.V.O.C. | High-Altitude Velocity & Orographic Calculator | Non-Convective Wind | Pressure gradients, isallobars, LLJs |
| B.L.I.G.H.T. | Blizzard Logic & Ice Gathering Heuristic Tracker | Heavy Snowfall | DGZ, frontogenesis, SLR, banding |
| D.R.O.W.N. | Deluge Reconnaissance & Observational Warning Network | Flash Flood | PWAT, warm cloud depth, Corfidi vectors |
| S.M.A.S.H. | Severe Meteorological Assessment of Solid Hazards | Severe Hail | Freezing level, hail growth CAPE, TBSS |
| G.L.A.Z.E. | Geospatial Logic for Accretion Zones & Environments | Freezing Precipitation | Warm nose, refreezing layer, precipitation type |

### Key Features

1. **Modular Design** - Each threat type handled by specialized sub-agent
2. **Confidence Scoring** - Quantitative uncertainty assessment for all outputs
3. **Data Agnostic** - Works with METAR, soundings, radar, satellite, model data
4. **Operational Constraints** - Built-in safeguards against over-analysis
5. **Conflict Resolution** - Mechanisms to handle conflicting agent assessments
6. **Actionable Outputs** - Clear recommendations with confidence levels

### Installation

```bash
# Clone or copy this project directory
cd forecast_approach

# Install dependencies
pip install -r requirements.txt

# Verify installation
python -c "from agents import MAULAgent, BLASTAgent; print('V.I.L.E. agents loaded successfully')"
```

### Usage

#### Basic Orchestrator Usage

```python
from vile_orchestrator import VILEOrchestrator, VILEAnalysisRequest
import json

# Create orchestrator
orchestrator = VILEOrchestrator()

# Define analysis request
request = VILEAnalysisRequest(
    location="KSGF (Springfield, MO)",
    timestamp="2026-04-01T18:00:00Z",
    threat_types=["tornado", "hail", "flash_flood"],
    data_sources={
        "metar": "KSGF METAR observations",
        "soundings": "KSGF upper air data", 
        "radar": "LSX NEXRAD Level II",
        "models": "HRRR, GFS, NAM model output"
    },
    confidence_threshold=0.4
)

# Run analysis
result = orchestrator.analyze(request)

# Access results
print(f"Status: {result.status}")
print(f"Threats assessed: {len(result.threat_assessments)}")
print(f"Overall confidence: {result.overall_confidence:.2f}")

# Get synthesized report
report = result.synthesized_report
print(json.dumps(report, indent=2))
```

#### Individual Agent Usage

```python
from agents import MAULAgent, BLASTAgent
from agents.maul_agent import MAULInput

# Create specific agent
maul_agent = MAULAgent()

# Prepare agent-specific input
maul_input = MAULInput(
    lcl_height_m=800.0,
    bulk_shear_0_1km_kt=18.0,
    bulk_shear_0_6km_kt=45.0,
    srh_0_1km_m2_s2=120.0,
    srh_0_3km_m2_s2=280.0,
    cape_j_kg=1500.0
)

# Run analysis
result = maul_agent.analyze(maul_input)
print(f"Tornado probability: {result.tornado_probability:.2f}")
print(f"EF2+ potential: {result.ef2_plus_potential}")
print(f"Analysis notes: {result.analysis_notes}")
```

### Data Requirements

Each sub-agent requires specific atmospheric parameters:

**M.A.U.L. (Tornado)**:
- LCL height (m)
- 0-1km and 0-6km bulk shear (kt)
- 0-1km and 0-3km SRH (m²/s²)
- Optional: CAPE, CIN, storm motion

**B.L.A.S.T. (Convective Wind)**:
- DCAPE (J/kg)
- Mid-level dry air entrainment (0-1)
- Delta-theta-e (K)
- Low-mid level lapse rate (K/km)
- Environmental flow strength (kt)
- Storm structure indicators (bowing segments, apex markers, RIJ, MARC)

**H.A.V.O.C. (Non-Convective Wind)**:
- Pressure gradient (hPa/100km)
- 3-hour isallobaric forcing (hPa)
- 850mb and 700mb wind speeds (kt)
- Boundary layer lapse rate (K/km)
- Downslope/gap potential (0-1)
- Topographical factor (0-1)

**B.L.I.G.H.T. (Heavy Snow)**:
- DGZ temperature min/max (°C)
- 500mb vertical velocity (Pa/s)
- 850-700mb and 700-500mb frontogenesis (K/100km/3h)
- EPV for CSI (PVU)
- Warm nose max temp (°C)
- Surface temperature (°C)
- Surface cold layer depth and min temp
- Optional: Precipitation rate, wind speed, moisture depth

**D.R.O.W.N. (Flash Flood)**:
- Precipitable Water (mm)
- PWAT anomaly (%)
- LCL height (m)
- Freezing level (m)
- Warm cloud depth (m)
- Corfidi vector components (kt)
- MCS training potential (0-1)
- LLJ speed (kt) and boundary intersection (0-1)
- Optional: CAPE, CIN, storm motion, precipitation efficiency, boundary strength, soil moisture

**S.M.A.S.H. (Hail)**:
- Freezing level height (m)
- Wet-bulb zero height (m)
- Hail growth zone CAPE (-10°C to -30°C) (J/kg)
- Maximum radar reflectivity (dBZ)
- TBSS presence (boolean)
- Severe Hail Index value
- Optional: Hail growth zone depth, storm motion, inflow, 0-6km shear, LCL, surface CAPE/CIN

**G.L.A.Z.E. (Freezing Precip)**:
- Warm nose max temperature (°C) and depth (m)
- Surface temperature (°C)
- Surface cold layer depth (m) and min temperature (°C)
- Cloud base and top heights (m)
- Optional: Precipitation rate (mm/hr), wind speed (kt), wet-bulb zero height (m), inversion strength

### Output Format

All agents return standardized output objects containing:
- Primary assessment value (probability, rate, size, etc.)
- Contributing factor breakdowns
- Confidence score (0.0 to 1.0)
- Human-readable analysis notes
- Machine-readable assessment data

The orchestrator synthesizes multiple agent outputs into:
- Individual threat assessments
- Primary threat identification
- Threat breakdown by type
- Actionable recommendations
- Overall confidence assessment

### Operational Constraints (Built-In)

1. **Scope Limitation** - Agents only analyze their designated threat type
2. **No Assumptions** - Missing data results in reduced confidence, not fabrication
3. **Uncertainty Routing** - Low confidence assessments flagged for human review
4. **Threat Separation** - Strict separation between threat types
5. **Cross-Contamination Prevention** - Agents don't analyze outside their domain
6. **Conflict Flagging** - Conflicting assessments between agents are highlighted
7. **Time Stamping** - All outputs include analysis timestamps

### Next Steps / Enhancement Opportunities

1. **Data Ingestion Layer** - Implement automated METAR, sounding, radar, and model data retrieval
2. **Enhanced Confidence Algorithms** - More sophisticated uncertainty quantification
3. **Temporal Analysis** - Trend analysis and threat evolution tracking
4. **Spatial Analysis** - Geographic threat mapping and interpolation
5. **Machine Learning Integration** - Train models on historical outcomes
6. **API Interface** - REST/FastAPI endpoint for external system integration
7. **Dashboard Integration** - Connect to existing weather forecasting workstations
8. **Ensemble Methods** - Multiple model runs for improved confidence
9. **Verification System** - Track forecast accuracy over time
10. **Alerting System** - Automated watch/warning generation based on thresholds

### Example Analyses

See the documentation directory for example analyses:
- `VILE_KSAF_51kt_analysis.txt` - Straight-line wind threat assessment
- `VILE_KSAF_virga_bomb_analysis.txt` - Virga-induced microburst analysis

### License

MIT License - Feel free to modify and extend for your own operational forecasting needs.

### Credits

Based on the V.I.L.E. (Villaran's Inference & Logic Engine) framework concept.
Specialized agents designed for operational weather threat analysis.