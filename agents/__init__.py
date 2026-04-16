"""
V.I.L.E. Sub-Agents Package
Contains specialized weather threat analysis agents for the V.I.L.E. framework.

Agents:
- MAULAgent: Mesocyclone Analysis & Updraft Locator (Tornadogenesis)
- BLASTAgent: Boundary Layer Analysis & Squall Tracker (Convective Wind)
- HAVOCAgent: High-Altitude Velocity & Orographic Calculator (Non-Convective Wind)
- BLIGHTAgent: Blizzard Logic & Ice Gathering Heuristic Tracker (Heavy Snowfall)
- DROWNAgent: Deluge Reconnaissance & Observational Warning Network (Flash Flood)
- SMASHAgent: Severe Meteorological Assessment of Solid Hazards (Severe Hail)
- GLAZEAgent: Geospatial Logic for Accretion Zones & Environments (Freezing Precipitation)
"""

from .maul_agent import MAULAgent
from .blast_agent import BLASTAgent
from .havoc_agent import HAVOCAgent
from .blight_agent import BLIGHTAgent
from .drown_agent import DROWNAgent
from .smash_agent import SMASHAgent
from .glaze_agent import GLAZEAgent

__all__ = [
    "MAULAgent",
    "BLASTAgent", 
    "HAVOCAgent",
    "BLIGHTAgent",
    "DROWNAgent",
    "SMASHAgent",
    "GLAZEAgent"
]