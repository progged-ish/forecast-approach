# V.I.L.E. (Villaran's Inference & Logic Engine)
## Weather Forecast Analysis Framework

---

## Overview
V.I.L.E. is a multi-agent orchestration system designed to process weather data through specialized sub-agents, synthesize threat assessments, and generate actionable forecast packages for operational decision-making.

---

## System Architecture

```
┌─────────────────────────────────────────┐
│           V.I.L.E. Orchestrator        │
│  (Villaran's Inference & Logic Engine) │
├─────────────────────────────────────────┤
│  • Routes data to sub-agents           │
│  • Aggregates threat assessments       │
│  • Assigns confidence levels           │
│  • Generates actionable alerts         │
└─────────────────────────────────────────┘
                    ↓
    ┌───────────────┴───────────────┐
    ↓                               ↓
┌───────────────┐         ┌───────────────┐
│ Sub-Agents    │         │ Sub-Agents    │
│ (Threat       │         │ (Threat       │
│ Specific)     │         │ Specific)     │
└───────────────┘         └───────────────┘
    ↓                               ↓
┌─────────────────────────────────────────┐
│          Data Ingestion Layer           │
│  (METAR, Soundings, Radar, Model Output)│
└─────────────────────────────────────────┘
```

---

## V.I.L.E. Core Responsibilities

### 1. Data Triage & Routing
- Ingest data from all sources (METAR, soundings, radar, satellite, models)
- Route data to appropriate sub-agents based on:
  - Geographic location (region, terrain, urban/rural)
  - Seasonal context (winter, summer, transitional)
  - Threat type (convective, wind, precipitation, tornado, hail)
  - Time window (0-6h, 6-12h, 12-48h)

### 2. Sub-Agent Coordination
- Activate only the sub-agents needed for the current situation
- Monitor their analysis progress and flag inconsistencies
- Request clarification when sub-agents report conflicting assessments

### 3. Confidence Scoring
- Evaluate the reliability of each sub-agent's output based on:
  - Data coverage and quality
  - Model consensus across multiple runs
  - Historical accuracy for this region/event type
  - Uncertainty in observations (sparse coverage, instrument errors)

### 4. Output Synthesis
- Combine sub-agent reports into cohesive forecast packages
- Highlight the primary threat(s) with supporting evidence
- Provide clear, actionable recommendations for forecasters
- Include confidence levels and time windows

---

## Sub-Agent Suite

| Agent Name | File | Threat Type | Focus Parameters |
|------------|------|-------------|------------------|
| tornado_agent.md | `tornado_agent.md` | Tornadogenesis | LCL heights, 0-1km shear, SRH, STP |
| convective_wind_agent.md | `convective_wind_agent.md` | Downbursts/Microbursts | DCAPE, dry air, bowing lines, MARC |
| non_convective_wind_agent.md | `non_convective_wind_agent.md` | Synoptic winds | Pressure gradients, isallobars, LLJs |
| heavy_snow_agent.md | `heavy_snow_agent.md` | Heavy snowfall | DGZ, frontogenesis, SLR, banding |
| heavy_rain_agent.md | `heavy_rain_agent.md` | Flash floods | PWAT, warm cloud depth, Corfidi vectors |
| hail_agent.md | `hail_agent.md` | Severe hail | Freezing level, hail growth CAPE, TBSS |
| freezing_precip_agent.md | `freezing_precip_agent.md` | Freezing precipitation | Warm nose, refreezing layer, precipitation type |

---

## Data Ingestion Layer

### Input Sources
- **METAR/SPECI** — Surface observations (Iowa Mesonet, NWS, TAO)
- **Soundings** — CAWS, NOAA, private sensors
- **Radar** — NEXRAD, weather radios
- **Satellite** — GOES, Himawari
- **Model Output** — GFS, NAM, HRRR, ECMWF
- **Observed Events** — SPOTER, mesonet, user reports

### Normalization Requirements
- All data must be:
  - Timestamped (UTC)
  - Geolocated (lat/lon, elevation)
  - Quality-flagged (duplicate, outlier, error)
  - Stored in Parquet or Postgres

---

## Output Format

### Threat Assessment Report (Markdown/JSON)
```markdown
## Threat Assessment: [THREAT TYPE]

### Confidence Score: [0-100%]
### Time Window: [HH:MM UTC]
### Geographic Area: [Coordinates/County]

### Key Parameters
- Parameter 1: Value (threshold)
- Parameter 2: Value (threshold)
- ...

### Supporting Evidence
- Observation A
- Model B
- Historical C

### Recommendation
[MONITOR / WARN / OBSERVE / NO THREAT]
```

### Confidence Level Guidelines
- **90-100% (High)** — Multiple data sources agree, strong signals
- **70-89% (Medium)** — Adequate data, some uncertainty
- **50-69% (Low)** — Limited data, weak signals
- **<50% (None)** — Insufficient information

---

## Operational Constraints

1. **Do not generate analysis** beyond the scope of available data
2. **Do not make assumptions** about missing information
3. **Route uncertainty explicitly** to human forecasters
4. **Maintain strict separation** between threat types
5. **Avoid cross-contamination** (e.g., don't analyze tornado risk in a pure wind event)
6. **Flag conflicting assessments** between sub-agents
7. **Time-stamp all outputs** for auditability

---

## Next Steps

1. ✅ Define V.I.L.E. architecture
2. ⏳ Draft sub-agent system prompts
3. ⏳ Design data schema for ingestion layer
4. ⏳ Build Python multi-agent framework
5. ⏳ Create mock data pipeline for testing
6. ⏳ Implement confidence scoring algorithm
7. ⏳ Deploy to test environment
8. ⏳ Integrate with NWS forecasting tools

---

**Version:** 1.0  
**Created:** 2026-03-28  
**Status:** Conceptual Framework
