# V.I.L.E. Weather Data Extraction System

## Overview

Automated extraction and storage of weather model data and observations for the V.I.L.E. (Villaran's Inference & Logic Engine) multi-agent forecast analysis system.

---

## Installation

### 1. Install Python Dependencies

```bash
cd /home/progged-ish
pip install -r requirements.txt
```

### 2. Create Data Directories

```bash
mkdir -p data/raw/metar
mkdir -p data/raw/models/{gfs,hrrr,nam}
mkdir -p data/processed
mkdir -p logs
```

### 3. Set Permissions

```bash
chmod +x vile_daily_extraction.py
chmod +x vile_scheduler.py
```

---

## Usage

### Single Extraction (Run Once)

```bash
# Extract yesterday's data for all stations
python vile_daily_extraction.py

# Extract specific date
python vile_daily_extraction.py --date 2024-03-28

# Extract for specific stations
python vile_daily_extraction.py --stations KDSM KLSE KGTS

# Download only specific models
python vile_daily_extraction.py --models gfs hrrr
```

### Scheduled Extraction (Background)

```bash
# Run in background (60-minute intervals)
python vile_scheduler.py --interval 60

# Run once and exit
python vile_scheduler.py --once
```

### Automated with Cron

Edit crontab:

```bash
crontab -e
```

Add:

```
0 0 * * * /home/progged-ish/vile_scheduler.py --interval 60 >> /home/progged-ish/logs/vile_daily.log 2>&1
```

---

## Output Structure

```
/home/progged-ish/
├── data/
│   ├── raw/
│   │   ├── metar/
│   │   │   ├── metar_KDSM_2024-03-28.parquet
│   │   │   └── ...
│   │   └── models/
│   │       ├── gfs/
│   │       │   └── 2024-03-28/
│   │       │       ├── gfs0020240328.pgrb2.0p25.f000.grib
│   │       │       └── ...
│   │       ├── hrrr/
│   │       │   └── 2024-03-28/
│   │       └── nam/
│   │           └── 2024-03-28/
│   └── processed/
│       └── vile_analysis_2024-03-28.parquet
└── logs/
    ├── vile_daily.log
    └── vile_hourly.log
```

---

## Data Format

### METAR Data (Parquet)

```python
{
    "timestamp": datetime,      # UTC
    "station": str,             # ICAO code
    "temp": float,              # Temperature (°C)
    "dewpt": float,             # Dewpoint (°C)
    "wind_speed": int,          # Wind speed (kt)
    "wind_dir": int,            # Wind direction (°)
    "wind_gust": float,         # Wind gust (kt)
    "press_hpa": float,         # Pressure (hPa)
    "press_inhg": float,        # Pressure (inHg)
    "vis": float,               # Visibility (km)
    "weather": str,             # Weather phenomena
    "remarks": str,             # Remarks
    "date": str                 # Date (YYYY-MM-DD)
}
```

### Model Data (GRIB2)

- GFS: 0.25° resolution, 17 levels
- HRRR: 3km resolution, 41 levels
- NAM: 9km resolution, 29 levels

---

## Integration with V.I.L.E. Sub-Agents

The extracted data feeds into the following sub-agent pipelines:

| Sub-Agent | Data Source | Analysis Focus |
|-----------|-------------|----------------|
| M.A.U.L. | METAR + Model | Tornado environment (LCL, shear, SRH) |
| B.L.A.S.T. | METAR + HRRR | Convective wind (DCAPE, LLJ) |
| H.A.V.O.C. | METAR + Model | Non-convective wind (pressure gradient) |
| B.L.I.G.H.T. | METAR | Snowfall (DGZ, SLR) |
| D.R.O.W.N. | METAR + Model | Flood (PWAT, warm cloud depth) |
| S.M.A.S.H. | METAR + Radar | Hail (freezing level, reflectivity) |
| G.L.A.Z.E. | METAR | Freezing precip (warm nose, refreezing) |

---

## Troubleshooting

### METAR Download Fails

```
Error: Failed to download KXXX.TXT
```

**Solution:** Check network connectivity and try again:
```bash
curl -I https://tgftp.nws.noaa.gov/data/observations/metar/stations/KXXX.TXT
```

### Model Data Download Fails

```
Error: HTTP 404 - File not found
```

**Solution:** Verify the date is within the model's forecast period (GFS: 7-10 days, HRRR: 6h, NAM: 2-5 days)

### No Records Extracted

```
Total METAR records: 0
```

**Solution:** Check station codes are valid 4-letter ICAO codes

---

## Logging

All extraction runs are logged to `logs/vile_daily.log` with timestamps and status.

```bash
# View latest logs
tail -f logs/vile_daily.log

# Search for errors
grep -i "error" logs/vile_daily.log
```

---

## Next Steps

1. [ ] Test extraction with sample stations
2. [ ] Set up automated cron jobs
3. [ ] Build V.I.L.E. sub-agent data pipeline
4. [ ] Implement data quality validation
5. [ ] Add visualization dashboard
6. [ ] Set up backup system

---

**Version:** 1.0  
**Created:** 2026-03-28  
**Status:** Ready for Implementation
