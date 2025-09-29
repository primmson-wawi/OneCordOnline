from dataclasses import dataclass
from typing import Dict, List

# Aliases map: alias (lowercase) -> official location key
LOCATION_ALIASES_RAW = {
    "foosha": "foosha_village",
    "fv": "foosha_village",
    "foosha village": "foosha_village",
    "foosha_village": "foosha_village",

    "midway": "midway_forest",
    "mf": "midway_forest",
    "midway forest": "midway_forest",
    "midway_forest": "midway_forest",

    "colubo": "mt_colubo",
    "col": "mt_colubo",
    "mtcolubo": "mt_colubo",
    "mt_colubo": "mt_colubo",
}

# Ensure all aliases are lowercase
LOCATION_ALIASES = {k.lower(): v for k, v in LOCATION_ALIASES_RAW.items()}

@dataclass
class poi:
    name: str
    channel_id: int       # Discord channel ID associated with the location
    description: str
    exits: List[str]      # List of location keys you can go to from here
    is_safe_zone: bool = False  # Optional flags

# Dictionary of POIs
POIS_RAW: Dict[str, poi] = {
    "foosha_village": poi(
        name="Foosha Village",
        channel_id=1421616610833203291,
        description="A small village with a few quiet homes and a well.",
        exits=["midway_forest"],
        is_safe_zone=True
    ),
    "midway_forest": poi(
        name="Midway Forest",
        channel_id=1421616645234757642,
        description="A dark, dense forest filled with strange sounds.",
        exits=["foosha_village", "mt_colubo"],
    ),
    "mt_colubo": poi(
        name="Mt Colubo",
        channel_id=1421616766324572240,
        description="Rocky mountains stretch high into the sky.",
        exits=["midway_forest"]
    ),
}

# Make POIs dictionary keys lowercase (for consistent lookup)
pois: Dict[str, poi] = {k.lower(): v for k, v in POIS_RAW.items()}
