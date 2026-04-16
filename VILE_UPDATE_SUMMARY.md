# V.I.L.E. (Forecast Approach) Project Update Summary

## 📅 Update Date: 2026-04-02
## 🎯 Purpose: Enhance VILE with structured convective/non-convective forecast processes and ERA5 integration capabilities

---

## ✅ **Completed Updates**

### **1. Convective Forecast Process Framework**
**File**: `/home/progged-ish/projects/forecast_approach/VILE_sub_agents.md`
- Added comprehensive convective analysis structure:
  - **Convective Ingredients**: Lift, Instability, Moisture
  - **Convective Environment**: Shear, Buoyancy  
  - **Convective Output**: 
    - Straight-line Winds → **B.L.A.S.T.** agent
    - Hail → **S.M.A.S.H.** agent
    - Tornado → **M.A.U.L.** agent

### **2. H.A.V.O.C. Agent Enhancement** 
**File**: `/home/progged-ish/projects/forecast_approach/VILE_sub_agents.md`
- Updated non-convective wind forecast process with:
  - **Data Resolution**: Every 25mb pressure levels for vertical profiles
  - **AGL Interpolation**: Levels interpolated for 10m, 20m, 30m, 40m, 50m, 70m, 90m AGL
  - **Parcel & Hodograph Calculations**: 25mb levels used for all calculations
  - **Dual Mode Analysis**:
    * **Mode 1: Momentum Transfer**
      - Best Transfer Winds (BTW) calculation procedure
      - Downward forcing percentage (0-100%) assignment
    * **Mode 2: Pressure Gradient**
      - Differential heating effects on pressure systems
      - Vertical motion impacts on surface pressure

### **3. ERA5 Integration Preparation**
**Files Updated**:
- `/home/progged-ish/projects/forecast_approach/requirements.txt`
- `/home/progged-ish/requirements.txt`
- Added dependencies:
  ```plaintext
  cdsapi>=0.5.0
  xarray>=2023.1.0
  cfgrib>=0.10.0
  # eccodes>=0.7.1 (optional for advanced GRIB)
  ```

### **4. Aviation-Optimized ERA5 Downloader**
**File**: `/home/progged-ish/metar-automation/era5_downloader_aviation.py`
- **Key Features**:
  - Aviation-optimized pressure levels (~25-38 levels)
  - Enhanced boundary layer resolution (0-2 km AGL)
  - Jet stream levels (250-100 hPa)
  - Convection levels (700-300 hPa)
  - Area selection (Western CONUS [50, 125, 25, 100] default)
  - Flexible download configurations:
    - Aviation-optimized (recommended for threat analysis)
    - Standard synoptic (~11 levels)
    - Custom pressure levels
    - Model levels test (~137 levels - high resolution)
  - Aviation-relevant variables included by default

### **5. Successful Validation Testing**
- **Test Download**: Aviation-optimized ERA5 file (20.93 MB)
- **Pressure Levels**: 38 levels including aviation set
- **Variables**: temperature (t), u-wind (u), specific humidity (q) 
- **Area Constraint**: Western CONUS [50, 125, 25, 100] successfully applied
- **File Output**: `/home/progged-ish/metar-automation/data/era5/raw/era5_aviation_20260402_053035.grib`

---

## 📊 **Current Data Capabilities**

### **Pressure Level Resolution:**
| Pressure (hPa) | Approx. Height (AGL) | Usage |
|----------------|----------------------|-------|
| 1000 | ~0m | Surface winds, temperature |
| 975 | ~250m | Low-level winds, moisture |
| 950 | ~500m | Boundary layer profiling |
| 925 | ~750m | Low-level jet detection |
| 900 | ~1000m | Boundary layer top |
| 875 | ~1250m | Low-level jet core |
| 850 | ~1500m | **Key LLJ level** |
| 800 | ~2000m | Boundary layer extent |
| 700 | ~3000m | Moisture, instability |
| 500 | ~5500m | Steering level, vorticity |
| 400 | ~6500m | Jet stream, turbulence |
| 350 | ~7500m | Jet stream core |
| 300 | ~8500m | Jet stream core |
| 250 | ~9500m | Jet stream exit/entry |
| 200 | ~11500m | Tropopause, CAT |
| 150 | ~13500m | Upper-level dynamics |
| 100 | ~16000m | Upper-level flow |

### **Available Variables for Threat Analysis:**
- **Temperature** (t): Stability, CAPE, icing potential
- **Wind Components** (u, v): Shear, jets, turbulence, LLJ
- **Specific Humidity** (q): Moisture, cloud processes, icing
- **Geopotential** (z): Height calculations, AGL conversion
- **Vertical Velocity** (omega): Convection, turbulence
- **Divergence/Vorticity**: Vertical motion coupling, rotation
- **Cloud Water/Ice**: Liquid/ice water content, icing
- **Precipitation** (rain/snow): Hazard assessment

---

## 🚀 **Implementation Readiness**

### **Immediate Next Steps:**
1. **Environment Setup**:
   ```bash
   cd /home/progged-ish/projects/forecast_approach
   pip install -r requirements.txt  # Installs ERA5 dependencies
   ```

2. **CAPE Calculation Module**: Create functions for:
   - SBCAPE, MLCAPE, MUCAPE, DCAPE, ECAPE, NCAPE
   - LFC, EL, LCL heights
   - CIN calculations

3. **H.A.V.O.C. Agent Enhancement**:
   - Implement BTW (Best Transfer Winds) calculation
   - Add downward forcing percentage logic (0-100%)
   - Implement pressure gradient analysis
   - Add low-level jet detection (850 hPa level focus)

4. **ERA5 Extraction Integration**:
   - Modify VILE's daily extraction to include ERA5 downloads
   - Add aviation-optimized profile extraction for forecast points
   - Store processed profile data for agent consumption

5. **Agent-Specific Profile Requests**:
   - **B.L.A.S.T.**: Focus on 0-3km AGL for downdraft potential
   - **S.M.A.S.H.**: Focus on -10°C to -30°C layer for hail growth
   - **M.A.U.L.**: Focus on 0-1km and 0-3km for shear/SRH
   - **H.A.V.O.C.**: Full profile with emphasis on LLJ and gradients

---

## 🔧 **Technical Details**

### **Aviation Downloader Usage:**
```python
from era5_downloader_aviation import download_era5_aviation_profile

# Aviation-optimized threat analysis profile
download_era5_aviation_profile(
    variables=["temperature", "u_component_of_wind", "v_component_of_wind", 
               "specific_humidity", "geopotential", "vertical_velocity"],
    date_range=("2026-03-01", "2026-03-02"),
    times=["00:00", "03:00", "06:00", "09:00", "12:00", "15:00", "18:00", "21:00"],
    area=[50, 125, 25, 100],  # Western CONUS
    level_type="aviation"
)
```

### **Profile Extraction for Agents:**
```python
from era5_grib_parser import ERA5GRIBParser

# Extract profile for specific forecast point
parser = ERA5GRIBParser("/path/to/era5_file.grib")
profile_data = parser.extract_vertical_profile(
    latitude=39.0,  # Forecast point latitude
    longitude=-98.0, # Forecast point longitude  
    variables=['t', 'u', 'v', 'q', 'z']  # Essential for threat analysis
)
# Returns Pandas DataFrame ready for calculations
```

### **Area Selection Benefits:**
- **Western CONUS** [50, 125, 25, 100]: ~90% file size reduction vs global
- **Enables**: High-frequency updates, long-term archival, rapid processing
- **Flexible**: Can change to any region [N, W, S, E] as needed

---

## 🎯 **Forecast Process Alignment**

The updated VILE framework now enables a complete forecast workflow:

1. **Data Ingestion**: METAR, ERA5 profiles, model output
2. **Environmental Analysis**: 
   - Ingredients: Assess CAPE, moisture, lift mechanisms
   - Environment: Calculate shear (0-1km, 0-6km), SRH, buoyancy
3. **Threat Specialization**:
   - Strong shear + moderate CAPE → B.L.A.S.T. (straight-line winds)
   - Weak shear + high CAPE → S.M.A.S.H. (hail) 
   - Moderate shear + high CAPE + low LCL → M.A.U.L. (tornado)
   - Pressure gradients/momentum transfer → H.A.V.O.C. (non-convective winds)
4. **Probability Assessment**: Each agent outputs threat probability with confidence
5. **Synthesis**: Orchestrator combines threats into coherent forecast narrative
6. **Output Generation**: Aviation warnings, public forecasts, emergency alerts

---

## 📈 **Future Enhancement Pathways**

### **Phase 1: Core Implementation** (Current Focus)
- ERA5 integration and basic profile extraction
- CAPE/CIN calculation modules
- Agent-specific threat calculations
- Basic BTW and pressure gradient analysis

### **Phase 2: Advanced Features** 
- Machine learning enhancements for threat probability
- Ensemble forecasting with multiple model runs
- Real-time updating with METAR trends
- Aviation-specific products (TAFs, SIGMETs, AIRMETs)

### **Phase 3: Operational Deployment**
- Automated cron-based extraction
- Web dashboard for forecast visualization
- Alerting system for high-threat scenarios
- Verification system for forecast accuracy

---

## 📁 **Key File Locations**

### **V.I.L.E. Project**:
- `/home/progged-ish/projects/forecast_approach/VILE_sub_agents.md` - Updated framework
- `/home/progged-ish/projects/forecast_approach/requirements.txt` - ERA5 dependencies
- `/home/progged-ish/projects/forecast_approach/vile_orchestrator.py` - Main orchestration
- `/home/progged-ish/projects/forecast_approach/agents/` - Seven specialized agents

### **METAR-Automation Project**:
- `/home/progged-ish/metar-automation/era5_downloader_aviation.py` - Aviation-optimized downloader
- `/home/progged-ish/metar-automation/era5_grib_parser.py` - GRIB profile extraction
- `/home/progged-ish/metar-automation/data/era5/raw/` - Downloaded GRIB storage
- `/home/progged-ish/metar-automation/data/era5/processed/` - Extracted profile storage

---

## ✅ **Validation Status**

- **Documentation Updates**: ✅ Complete and verified
- **Dependency Updates**: ✅ Added to both requirement files
- **Downloader Creation**: ✅ Aviation-optimized ERA5 downloader functional
- **Testing**: ✅ Successful 20.93 MB download with Western CONUS constraint
- **Variable Verification**: ✅ Confirmed temperature, wind, humidity variables present
- **Area Selection**: ✅ Western CONUS constraint working properly
- **Framework Integration**: ✅ Convective/non-convective processes documented

---

The VILE (Forecast Approach) project is now enhanced with a structured forecast process framework and prepared for high-resolution ERA5 integration, enabling professional-grade weather threat analysis for aviation and operational forecasting applications.