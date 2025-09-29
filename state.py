import json
from pathlib import Path
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
from oco.poi import poi  # for type hint only

DATA_FILE = Path("player_data.json")
ARCHIVE_FILE = Path("archived_player_data.json")

@dataclass
class Player:
    """Template for storing player data."""
    discord_id: int = 0  # store the user's Discord ID
    name: str = ""
    location_key: str = ""               # store the POI key
    inventory: List[str] = field(default_factory=list)
    abilities: List[str] = field(default_factory=list)
    # Add more fields later as needed (health, quests, etc.)

# Active players
user_data: Dict[int, Player] = {}

# Archived players
archived_data: Dict[int, Player] = {}

def load_data():
    """Load active player data from JSON into memory."""
    global user_data
    if DATA_FILE.exists():
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            user_data = {int(uid): Player(**pdata) for uid, pdata in raw_data.items()}
    else:
        user_data = {}

    # Load archived players
    global archived_data
    if ARCHIVE_FILE.exists():
        with open(ARCHIVE_FILE, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
            archived_data = {int(uid): Player(**pdata) for uid, pdata in raw_data.items()}
    else:
        archived_data = {}

def save_data():
    """Persist active player data to JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({str(uid): asdict(player) for uid, player in user_data.items()}, f, indent=4)

def save_archived_data():
    """Persist archived player data to JSON."""
    with open(ARCHIVE_FILE, "w", encoding="utf-8") as f:
        json.dump({str(uid): asdict(player) for uid, player in archived_data.items()}, f, indent=4)

def archive_player(uid: int):
    """Move a player from active user_data into archived_data."""
    if uid not in user_data:
        return
    player = user_data[uid]
    archived_data[uid] = player
    del user_data[uid]
    save_data()
    save_archived_data()
