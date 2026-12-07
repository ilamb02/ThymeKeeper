import json
import uuid
from pathlib import Path
from datetime import datetime

def _load(path: Path):
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def _save(path: Path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def create_mission(plant, mission_name, grower_name, location, starting_stage, start_date, notes="", missions_path: Path = None):
    path = missions_path or Path("data/missions.json")
    missions = _load(path)
    mid = f"msn-{plant['id']}-{uuid.uuid4().hex[:6]}"
    mission = {
        "mission_id": mid,
        "plant_id": plant["id"],
        "mission_name": mission_name,
        "grower_name": grower_name,
        "location": location,
        "starting_stage": starting_stage,
        "start_date": start_date,
        "notes": notes,
        "logs": [{"timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"), "action": "Started", "note": notes or "Mission launched"}],
        "last_watered": start_date,
    }
    missions.append(mission)
    _save(path, missions)
    return mission

def load_missions(path: Path = None):
    p = path or Path("data/missions.json")
    return _load(p)

def get_mission(mission_id, path: Path = None):
    for m in load_missions(path):
        if m["mission_id"] == mission_id:
            return m
    return None

def add_mission_log(mission_id, action, note, missions_path: Path = None):
    path = missions_path or Path("data/missions.json")
    missions = _load(path)
    for m in missions:
        if m["mission_id"] == mission_id:
            m["logs"].append({"timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"), "action": action, "note": note})
            if action in ("Watered", "Misted"):
                m["last_watered"] = datetime.now().strftime("%Y-%m-%d")
            _save(path, missions)
            return m
    return None

def export_mission_markdown(mission, plant):
    lines = [
        f"# Mission Plan: {mission['mission_name']}",
        "",
        f"**Plant:** {plant['common_name']} ({plant['scientific_name']})",
        f"**Grower:** {mission['grower_name']}",
        f"**Location:** {mission['location']}",
        f"**Starting Stage:** {mission['starting_stage']}",
        f"**Start Date:** {mission['start_date']}",
        "",
        "## Care Notes",
        plant.get("watering_notes", ""),
        plant.get("fertilizer", ""),
        "",
        "## Activity Log",
    ]
    for entry in mission.get("logs", []):
        lines.append(f"- {entry['timestamp']} • {entry['action']}: {entry['note']}")
    return "\n".join(lines)
