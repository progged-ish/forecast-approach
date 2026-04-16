# V.I.L.E. Sub-Agent Registry
## Villaran's Inference & Logic Engine

---

## Master Orchestrator
- **System:** V.I.L.E. (Villaran's Inference & Logic Engine)
- **Role:** Master orchestration, data triage, confidence scoring, output synthesis
- **Authority:** All sub-agents report to V.I.L.E. for task assignment and output validation
- **File:** `VILE_master_system_prompt.md`

---

## V.I.L.E. Convective Forecast Process
V.I.L.E. employs a structured convective forecast methodology that analyzes the three key components of convection:

### **1. Convective Ingredients** (Do we have the ingredients for convection?)
- **Lift**: Mechanisms that initiate upward motion (fronts, outflow boundaries, terrain, vorticity maxima)
- **Instability**: Measure of atmospheric potential energy (CAPE, LI, K-index)
- **Moisture**: Low-level water vapor availability (mixing ratio, precipitable water, dewpoint depression)

### **2. Convective Environment** (What type of convection are we dealing with?)
- **Shear**: Wind vector changes with height (bulk shear, storm-relative helicity, hodograph shape)
- **Buoyancy**: Vertical acceleration potential (CAPE magnitude, parcel profiles, negative area)

### **3. Convective Output** (What can we expect?)
- **Winds**: Straight-line wind threats → **B.L.A.S.T.** agent
- **Hail**: Solid precipitation threats → **S.M.A.S.H.** agent  
- **Tornado**: Rotational wind threats → **M.A.U.L.** agent

---

## Sub-Agent Suite

| Agent | Acronym | Threat Domain | Primary Function |
|-------|---------|---------------|------------------|
| 1 | **M.A.U.L.** | Mesocyclone Analysis & Updraft Locator | Tornadogenesis | LCL heights, 0-1km shear, SRH, STP |
| 2 | **B.L.A.S.T.** | Boundary Layer Analysis & Squall Tracker | Convective Wind | DCAPE, dry air, bowing lines, MARC |
| 3 | **H.A.V.O.C.** | High-Altitude Velocity & Orographic Calculator | Non-Convective Wind | Pressure gradients, isallobars, LLJs |
| 4 | **B.L.I.G.H.T.** | Blizzard Logic & Ice Gathering Heuristic Tracker | Heavy Snowfall | DGZ, frontogenesis, SLR, banding |
| 5 | **D.R.O.W.N.** | Deluge Reconnaissance & Observational Warning Network | Flash Flood | PWAT, warm cloud depth, Corfidi vectors |
| 6 | **S.M.A.S.H.** | Severe Meteorological Assessment of Solid Hazards | Severe Hail | Freezing level, hail growth CAPE, TBSS |
| 7 | **G.L.A.Z.E.** | Geospatial Logic for Accretion Zones & Environments | Freezing Precipitation | Warm nose, refreezing, ice crystals |

---

## Sub-Agent Details

### 1. M.A.U.L. — Mesocyclone Analysis & Updraft Locator
**Threat:** Tornadoes  
**Analysis Focus:**
- LCL heights (< 1000m = favorable)
- 0-1km bulk shear (> 15-20 knots)
- 0-6km bulk shear (> 40 knots for supercells)
- 0-1km SRH (> 100 m²/s²)
- 0-3km SRH (> 250 m²/s²)
- Significant Tornado Parameter (STP > 1.0)

**Output:** Tornado probability assessment with EF2+ potential indicator

### 2. B.L.A.S.T. — Boundary Layer Analysis & Squall Tracker
**Threat:** Convective Wind (Downbursts, Microbursts, Derechos)
**Analysis Focus:**
- Downdraft CAPE (DCAPE) values
- Mid-level dry air entrainment
- Delta-theta-e (surface vs mid-level)
- Low-to-mid level lapse rates
- Environmental flow strength
- Bowing line segments, apex markers

**Output:** Downburst probability with wind speed potential

### 3. H.A.V.O.C. — High-Altitude Velocity & Orographic Calculator
**Threat:** Non-Convective Wind (Clear Air Turbulence, Jet Streaks, Mountain Waves)
**Analysis Focus:**
- Pressure gradient strength
- Isallobaric tendencies (pressure changes)
- Low-level jet (LLJ) strength and veering
- Mountain wave parameters (Froude number, wave breaking)
- Turbulence indicators (Richardson number, vertical wind shear)
- Non-Convective Wind Forecast Process:
  - **Data Resolution:** Every 25mb pressure levels for vertical profiles
  - **AGL Interpolation:** Levels interpolated for 1000ft, 2000ft, 3000ft, 4000ft, 5000ft, 7000ft, 9000ft AGL
     *(Note: Weather shorthand '010,020,030' etc. refers to thousands of feet AGL)*
  - **Parcel & Hodograph Calculations:** 25mb levels used for all parcel calculations and hodograph analysis
  - **Dual Mode Analysis:**
    * **Mode 1: Momentum Transfer**
      - Driving Parameters: Winds aloft, Stability/Instability, Downward forcing
      - Process: "Best Transfer Winds" (BTW) calculation
        - Check winds at every level in lower 5,000 feet + 7000 and 9000 AGL
        - Calculate lapse rate from surface to each height
        - Divide lapse rate by 9.8°C/km to get BTW at that height
        - Assign percentage downward forcing (0% for none/lift, 100% for strong convergence aloft)
        - 0% BTW = average of BTWs, 100% BTW = maximum BTW as expected wind
    * **Mode 2: Pressure Gradient**
      - Driving Parameters: Differential heating, Vertical motion
      - Differential heating: Surface heating differences impacting high/low pressure systems
      - Vertical motion: Synoptic system divergence aloft reducing surface mass/pressure

**Output:** Non-convective wind speed and turbulence potential

### 4. B.L.I.G.H.T. — Blizzard Logic & Ice Gathering Heuristic Tracker
**Threat:** Heavy Snowfall
**Analysis Focus:**
- Delta-Z (DGZ: -10°C to -20°C layer depth)
- Frontogenesis functions
- Snow-to-liquid ratio (SLR) temperature dependence
- Banding indicators (theta-e ridge, deformation zones)
- Moisture availability at dendritic growth zone

**Output:** Snowfall accumulation rate and intensity potential

### 5. D.R.O.W.N. — Deluge Reconnaissance & Observational Warning Network
**Threat:** Flash Flood
**Analysis Focus:**
- Precipitable Water (PWAT) anomalies
- Warm cloud depth (collision-coalescence efficiency)
- Corfidi vectors (MCS movement prediction)
- Rainfall efficiency indicators
- Storm training potential (boundary overlap)

**Output:** Flash flood threat level and rainfall accumulation potential

### 6. S.M.A.S.H. — Severe Meteorological Assessment of Solid Hazards
**Threat:** Severe Hail
**Analysis Focus:**
- Freezing level height
- Hail growth CAPE (between -10°C and -30°C)
- Thunderstorm Bethe-Slater-Skaggs (TBSS) parameter
- Updraft strength and storm persistence
- Vertical wind shear organization

**Output:** Hail size probability distribution and kinetic energy

### 7. G.L.A.Z.E. — Geospatial Logic for Accretion Zones & Environments
**Threat:** Freezing Precipitation
**Analysis Focus:**
- Warm nose depth and intensity (inversion strength)
- Refreezing layer depth below warm nose
- Ice crystal concentration and aggregation efficiency
- Surface wet-bulb temperature
- Precipitation type transition zones

**Output:** Freezing precipitation type and accumulation potential

---

## Data Requirements for Sub-Agents

### **Essential Atmospheric Parameters:**
- **Temperature Profile**: High-resolution vertical temperature data
- **Moisture Profile**: Specific humidity, dewpoint, mixing ratio
- **Wind Profile**: U/V components, wind speed and direction
- **Pressure/Height**: Geopotential or pressure levels for vertical coordinates
- **Surface Parameters**: CAPE, CIN, LCL, LFCC, precipitable water

### **Recommended Data Sources:**
- **ERA5 Reanalysis**: High-resolution vertical profiles (optimized for aviation hazards)
- **Model Output**: HRRR, RAP, NAM for high-frequency updates
- **Observations**: METAR, soundings, profilers, radar/VAD winds
- **Derived Parameters**: Bulk shear, SRH, CAPE/CIN, LCL, PWAT

### **Vertical Resolution Requirements:**
- **Boundary Layer (0-2 km AGL)**: Enhanced resolution for low-level shear, moisture, temperature
- **Mid-Levels (2-6 km AGL)**: Standard resolution for instability, moisture flux
- **Upper Levels (6-12 km AGL)**: Jet stream and tropopause features
- **Minimum**: 25 levels with emphasis on 0-3 km AGL for convective processes

---

## Analysis Workflow

1. **Data Ingestion**: METAR, model output, and observational data collected
2. **Parameter Derivation**: Calculate instability (CAPE/CIN), shear (bulk/SRH), moisture (PWAT/mixing ratio)
3. **Regional Assessment**: Identify regions with sufficient convective ingredients
4. **Environmental Characterization**: Determine shear/buoyancy balance for convective mode
5. **Threat Specialization**: Route to appropriate sub-agent based on expected output
6. **Probability Assessment**: Each sub-agent produces threat probability with confidence
7. **Synthesis**: Orchestrator combines threats into coherent forecast narrative
8. **Output Generation**: Actionable alerts, aviation products, and public forecasts

---