#!/usr/bin/env python3
"""
VILE Dashboard - Real-time monitoring of V.I.L.E. system
Clean, working implementation
"""

import os
import json
import time
import threading
from datetime import datetime
from flask import Flask, render_template, jsonify
import re

app = Flask(__name__)

# Configuration
NAM_PATH = "/mnt/d/weather_data/nam_grib2/"
METAR_PATH = "/home/progged-ish/metar-automation/data/parsed/"
LOG_PATH = "/home/progged-ish/logs/vile_daily.log"
PROJECT_PATH = "/home/progged-ish/projects/forecast_approach"

# Global status cache
status_cache = {
    'nam': {'status': 'initializing', 'files': []},
    'metar': {'status': 'initializing'},
    'agents': {},
    'logs': ['Dashboard starting...'],
    'last_updated': None
}

# Agent definitions
AGENTS_INFO = {
    "MAUL": {"threat_type": "Tornado", "agent_class": "MAULAgent"},
    "BLAST": {"threat_type": "Convective Wind", "agent_class": "BLASTAgent"},
    "HAVOC": {"threat_type": "Non-Convective Wind", "agent_class": "HAVOCAgent"},
    "BLIGHT": {"threat_type": "Heavy Snow", "agent_class": "BLIGHTAgent"},
    "DROWN": {"threat_type": "Flash Flood", "agent_class": "DROWNAgent"},
    "SMASH": {"threat_type": "Hail", "agent_class": "SMASHAgent"},
    "GLAZE": {"threat_type": "Freezing Precip", "agent_class": "GLAZEAgent"}
}

def update_nam_status():
    """Update NAM download status with detailed file listing including download durations, expected files, and downloader status"""
    # Import datetime at function level to ensure it's available throughout
    from datetime import datetime, timedelta
    try:
        if not os.path.exists(NAM_PATH):
            status_cache['nam'] = {
                'status': 'error',
                'message': 'NAM directory not accessible',
                'files': [],
                'expected_files': [],
                'missing_files': [],
                'downloader_status': {
                    'smart_downloader_running': False,
                    'download_script_running': False,
                    'last_run': None,
                    'last_status': 'unknown',
                    'current_cycle': None,
                    'target_cycle': None
                }
            }
            return
        
        # Get all GRIB2 files
        nam_files = [f for f in os.listdir(NAM_PATH) if f.endswith('.grib2')]
        
        # Generate expected file list for the latest available cycle
        # We'll determine the latest cycle from existing files or check AWS
        expected_files = []
        missing_files = []
        
        if nam_files:
            # Extract date and cycle from existing files
            sample_file = nam_files[0]
            time_match = re.search(r'\.t(\d{2})z\.', sample_file)
            date_match = re.search(r'nam\.(\d{8})', sample_file)
            
            file_date = date_match.group(1) if date_match else None
            forecast_hour_cycle = time_match.group(1) if time_match else None
            
            if file_date and forecast_hour_cycle:
                # Generate expected files for 00-84h every 3 hours
                for fhr in range(0, 85, 3):
                    fhr_str = f'{fhr:02d}'
                    expected_filename = f'nam.{file_date}.t{forecast_hour_cycle}z.conusnest.hiresf{fhr_str}.tm00.grib2'
                    expected_files.append(expected_filename)
        else:
            # No files exist, check what's available on AWS
            try:
                import subprocess
                
                def url_exists(url):
                    try:
                        result = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '--connect-timeout', '10', '--max-time', '30', url], capture_output=True, text=True, timeout=35)
                        return result.stdout.strip() == '200'
                    except:
                        return False
                
                def get_latest_cycle():
                    now = datetime.utcnow()
                    today = now.strftime("%Y%m%d")
                    
                    # Check cycles in order: 18, 12, 06, 00 (most recent first)
                    for cycle in [18, 12, 6, 0]:
                        cycle_str = f"{cycle:02d}"
                        url = f"https://noaa-nam-pds.s3.amazonaws.com/nam.{today}/nam.t{cycle_str}z.conusnest.hiresf00.tm00.grib2"
                        if url_exists(url):
                            return today, cycle_str
                    
                    # Check yesterday 18Z
                    yesterday = (now - timedelta(days=1)).strftime("%Y%m%d")
                    url = f"https://noaa-nam-pds.s3.amazonaws.com/nam.{yesterday}/nam.t18z.conusnest.hiresf00.tm00.grib2"
                    if url_exists(url):
                        return yesterday, "18"
                    
                    return None, None
                
                aws_date, aws_cycle = get_latest_cycle()
                if aws_date and aws_cycle:
                    # Generate expected files for the latest AWS cycle
                    for fhr in range(0, 85, 3):
                        fhr_str = f'{fhr:02d}'
                        expected_filename = f'nam.{aws_date}.t{aws_cycle}z.conusnest.hiresf{fhr_str}.tm00.grib2'
                        expected_files.append(expected_filename)
            except Exception:
                # Fallback: generate generic expected format
                today = datetime.utcnow().strftime("%Y%m%d")
                for cycle in [18, 12, 6, 0]:
                    for fhr in range(0, 85, 3):
                        fhr_str = f'{fhr:02d}'
                        cycle_str = f'{cycle:02d}'
                        expected_filename = f'nam.{today}.t{cycle_str}z.conusnest.hiresf{fhr_str}.tm00.grib2'
                        expected_files.append(expected_filename)
                    if expected_files:  # Only need one cycle
                        break
        
        # Determine missing files
        existing_filenames = set(nam_files)
        missing_files = [f for f in expected_files if f not in existing_filenames]
        
        # Build detailed file list with download duration info
        file_details = []
        for filename in nam_files:
            filepath = os.path.join(NAM_PATH, filename)
            stat = os.stat(filepath)
            
            # Parse timestamp from filename
            time_match = re.search(r'\.t(\d{2})z\.', filename)
            date_match = re.search(r'nam\.(\d{8})', filename)
            
            forecast_hour = None
            file_date = None
            if time_match:
                forecast_hour = int(time_match.group(1))
            if date_match:
                file_date = date_match.group(1)
            
            download_time = datetime.fromtimestamp(stat.st_mtime)
            age_minutes = (datetime.now() - download_time).total_seconds() / 60
            
            # Calculate estimated download duration based on file size (rough estimate)
            # NAM files typically download at 5-15 MB/s depending on connection
            file_size_mb = stat.st_size / (1024*1024)
            estimated_duration_minutes = file_size_mb / 10.0  # Assume 10 MB/s average
            
            file_details.append({
                'filename': filename,
                'file_size_mb': round(file_size_mb, 2),
                'download_time': download_time.isoformat(),
                'forecast_hour': forecast_hour,
                'file_date': file_date,
                'age_minutes': round(age_minutes, 1),
                'age_hours': round(age_minutes / 60, 1),
                'estimated_download_duration_min': round(estimated_duration_minutes, 1)
            })
        
        # Sort by forecast hour (ascending) then by download time (descending)
        file_details.sort(key=lambda x: (
            x['forecast_hour'] if x['forecast_hour'] is not None else 999,
            -x['age_minutes']
        ))
        
        # Calculate completion percentage
        total_expected = len(expected_files) if expected_files else 29
        completion_percentage = round((len(nam_files) / total_expected) * 100, 1) if total_expected > 0 else 0
        
        # Get downloader status
        downloader_status = get_nam_downloader_status()
        
        status_cache['nam'] = {
            'status': 'success' if len(nam_files) > 0 else 'no_files',
            'message': f'{len(nam_files)}/{total_expected} files available ({completion_percentage}%)',
            'files': file_details,
            'expected_files': expected_files,
            'missing_files': missing_files,
            'total_files': len(nam_files),
            'total_expected': total_expected,
            'completion_percentage': completion_percentage,
            'total_size_mb': round(sum(f['file_size_mb'] for f in file_details), 2),
            'downloader_status': downloader_status
        }
    except Exception as e:
        status_cache['nam'] = {
            'status': 'error',
            'message': str(e),
            'files': [],
            'expected_files': [],
            'missing_files': [],
            'downloader_status': {
                'smart_downloader_running': False,
                'download_script_running': False,
                'last_run': None,
                'last_status': 'error',
                'current_cycle': None,
                'target_cycle': None,
                'error': str(e)
            }
        }
def get_nam_downloader_status():
    """Get status of the NAM downloader processes"""
    status = {
        'smart_downloader_running': False,
        'download_script_running': False,
        'last_run': None,
        'last_status': 'unknown',
        'current_cycle': None,
        'target_cycle': None
    }
    
    # Check for running processes
    try:
        import subprocess
        # Check for smart downloader
        result = subprocess.run(['pgrep', '-f', 'nam_smart_downloader.py'], 
                              capture_output=True, text=True)
        if result.stdout.strip():
            status['smart_downloader_running'] = True
            
        # Check for download script
        result = subprocess.run(['pgrep', '-f', 'download_nam.sh'], 
                              capture_output=True, text=True)
        if result.stdout.strip():
            status['download_script_running'] = True
    except:
        pass
    
    # Check last run from smart downloader log
    log_file = '/home/progged-ish/metar-automation/logs/nam_smart_downloader.log'
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r') as f:
                lines = f.readlines()
                if lines:
                    last_line = lines[-1].strip()
                    if 'Started' in last_line:
                        # Extract timestamp
                        if '[' in last_line and ']' in last_line:
                            timestamp_str = last_line[1:last_line.index(']')]
                            status['last_run'] = timestamp_str
                            status['last_status'] = 'started'
                    elif 'Finished' in last_line:
                        if '[' in last_line and ']' in last_line:
                            timestamp_str = last_line[1:last_line.index(']')]
                            status['last_run'] = timestamp_str
                            if 'SUCCESS' in last_line or 'successfully' in last_line.lower():
                                status['last_status'] = 'success'
                            elif 'FAILED' in last_line or 'failed' in last_line.lower():
                                status['last_status'] = 'failed'
                            else:
                                status['last_status'] = 'finished'
                    elif 'UP-TO-DATE' in last_line:
                        if '[' in last_line and ']' in last_line:
                            timestamp_str = last_line[1:last_line.index(']')]
                            status['last_run'] = timestamp_str
                            status['last_status'] = 'up_to_date'
        except:
            pass
    
    # Check nam download log for more recent info
    nam_log_file = '/home/progged-ish/metar-automation/logs/nam_download.log'
    if os.path.exists(nam_log_file):
        try:
            with open(nam_log_file, 'r') as f:
                lines = f.readlines()
                # Look for recent entries
                for line in reversed(lines[-20:]):  # Last 20 lines
                    if 'Starting NAM 84-hour suite download process' in line:
                        if '[' in line and ']' in line:
                            timestamp_str = line[1:line.index(']')]
                            status['last_run'] = timestamp_str
                            status['last_status'] = 'downloading'
                            # Try to extract target cycle
                            if 'Target NAM cycle:' in line:
                                cycle_part = line.split('Target NAM cycle:')[1].strip()
                                status['target_cycle'] = cycle_part.split()[0] if cycle_part else None
                        break
                    elif 'Download summary:' in line:
                        if '[' in line and ']' in line:
                            timestamp_str = line[1:line.index(']')]
                            status['last_run'] = timestamp_str
                            status['last_status'] = 'completed'
                            # Extract success count
                            if 'Download summary:' in line:
                                summary_part = line.split('Download summary:')[1].strip()
                                status['last_summary'] = summary_part
                        break
        except:
            pass
    
    return status

def update_metar_status():
    """Update METAR download status"""
    try:
        if not os.path.exists(METAR_PATH):
            status_cache['metar'] = {
                'status': 'error',
                'message': 'METAR directory not accessible'
            }
            return
        
        # Look for PARQUET files (processed METAR data)
        metar_files = [f for f in os.listdir(METAR_PATH) if f.endswith('.parquet') and f.startswith('parsed_metar')]
        if not metar_files:
            status_cache['metar'] = {
                'status': 'no_files',
                'message': 'No METAR PARQUET files found'
            }
            return
        
        # Get latest file
        latest_file = max(metar_files, key=lambda f: os.path.getmtime(os.path.join(METAR_PATH, f)))
        latest_path = os.path.join(METAR_PATH, latest_file)
        stat = os.stat(latest_path)
        
        # Try to extract date from filename
        date_match = re.search(r'(\d{4}-\d{2}-\d{2})', latest_file)
        file_date = date_match.group(1) if date_match else 'unknown'
        
        update_time = datetime.fromtimestamp(stat.st_mtime)
        age_minutes = (datetime.now() - update_time).total_seconds() / 60
        
        # Get file size in MB
        file_size_mb = round(stat.st_size / (1024*1024), 2)
        
        status_cache['metar'] = {
            'status': 'success',
            'latest_file': latest_file,
            'file_date': file_date,
            'update_time': update_time.isoformat(),
            'file_size_mb': file_size_mb,
            'age_minutes': round(age_minutes, 1),
            'age_hours': round(age_minutes / 60, 1),
            'record_count': estimate_record_count(latest_path)  # Helper function to estimate records
        }
    except Exception as e:
        status_cache['metar'] = {
            'status': 'error',
            'message': str(e)
        }

def estimate_record_count(filepath):
    """Estimate record count in PARQUET file (simple approximation based on size)"""
    try:
        # Rough estimate: ~100 bytes per record for METAR data
        size = os.path.getsize(filepath)
        estimated_records = size // 100
        return max(estimated_records, 0)
    except:
        return 0

def update_agent_status():
    """Update VILE agent status"""
    agent_status = {}
    
    # Initialize all agents with default status
    for agent_key, info in AGENTS_INFO.items():
        agent_status[agent_key] = {
            "threat_type": info["threat_type"],
            "agent_class": info["agent_class"],
            "last_run": None,
            "status": "idle",
            "confidence": 0.0,
            "locations_processed": [],
            "last_assessment": None
        }
    
    # Try to extract info from logs if available
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH, 'r') as f:
                lines = f.readlines()
                # Look for recent entries related to each agent
                for agent_key, info in AGENTS_INFO.items():
                    # Check last 100 lines for this agent
                    for line in reversed(lines[-100:]):
                        if agent_key in line or info["agent_class"] in line:
                            if "SUCCESS" in line or "success" in line.lower():
                                agent_status[agent_key]["status"] = "success"
                            elif "ERROR" in line or "error" in line.lower():
                                agent_status[agent_key]["status"] = "error"
                            elif "RUNNING" in line or "running" in line.lower():
                                agent_status[agent_key]["status"] = "running"
                            
                            # Extract timestamp if possible
                            timestamp_match = re.search(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', line)
                            if timestamp_match:
                                agent_status[agent_key]["last_run"] = timestamp_match.group(1)
                            break
        except Exception as e:
            # Keep default status if log reading fails
            pass
    
    status_cache['agents'] = agent_status

def update_logs():
    """Update recent log entries"""
    try:
        if os.path.exists(LOG_PATH):
            with open(LOG_PATH, 'r') as f:
                lines = f.readlines()
                # Get last 20 lines
                status_cache['logs'] = [line.strip() for line in lines[-20:]]
        else:
            status_cache['logs'] = ["Log file not found: " + LOG_PATH]
    except Exception as e:
        status_cache['logs'] = [f"Error reading logs: {str(e)}"]

def background_updater():
    """Background thread to update status periodically"""
    while True:
        try:
            update_nam_status()
            update_metar_status()
            update_agent_status()
            update_logs()
            status_cache['last_updated'] = datetime.now().isoformat()
            time.sleep(10)  # Update every 10 seconds
        except Exception as e:
            print(f"Error in background updater: {e}")
            time.sleep(30)  # Wait longer on error

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/status')
def api_status():
    """API endpoint for status data"""
    return jsonify({
        'nam': status_cache.get('nam', {}),
        'metar': status_cache.get('metar', {}),
        'agents': status_cache.get('agents', {}),
        'logs': status_cache.get('logs', []),
        'last_updated': status_cache.get('last_updated')
    })

@app.route('/api/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    # Start background updater thread
    updater_thread = threading.Thread(target=background_updater, daemon=True)
    updater_thread.start()
    
    # Run Flask app
    print("Starting VILE Dashboard...")
    print("Access at: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)