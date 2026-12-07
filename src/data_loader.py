import json
from pathlib import Path
from typing import Optional

DEFAULT_PLANTS_PATH = Path(__file__).parent.parent / "data" / "plants.json"
DEFAULT_USERS_PATH = Path(__file__).parent.parent / "data" / "users.json"

def load_plants(path: Optional[Path] = None):
    p = path or DEFAULT_PLANTS_PATH
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

def get_plant_by_id(plant_id: str, path: Optional[Path] = None):
    plants = load_plants(path)
    for plant in plants:
        if plant["id"] == plant_id:
            return plant
    return None

def filter_plants_by_query(plants, query: str = "", plant_form: str = "", light_needs: str = "", speed_category: str = ""):
    result = plants
    if plant_form:
        result = [p for p in result if p.get("plant_form") == plant_form]
    if light_needs:
        result = [p for p in result if p.get("light_needs") == light_needs]
    if speed_category:
        result = [p for p in result if p.get("speed_category") == speed_category]
    if query:
        q = query.lower()
        result = [p for p in result if q in p.get("common_name", "").lower()
                  or q in p.get("scientific_name", "").lower()
                  or any(q in tag.lower() for tag in p.get("flavor_tags", []))
                  or q in p.get("short_description", "").lower()
                  or q in p.get("notes", "").lower()]
    return result
