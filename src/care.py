def build_care_plan(plant: dict, starting_stage: str = "seed"):
    stage_focus = {
        "seed": "Keep medium evenly moist and warm during germination.",
        "sprouted_seed": "Provide light and switch toward bottom-watering once stems elongate.",
        "seedling": "Maintain consistent moisture and begin light feeding if needed.",
        "established_plant": "Water when top soil dries and harvest regularly to encourage growth.",
    }.get(starting_stage, "Follow standard care for this plant.")
    return {
        "stage_focus": stage_focus,
        "watering_notes": plant.get("watering_notes", ""),
        "fertilizer": plant.get("fertilizer", ""),
        "instructions": plant.get("general_care_instructions", []),
        "harvest_tips": plant.get("harvest_tips", []),
    }

def format_log_entry(action: str, note: str):
    from datetime import datetime
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "action": action,
        "note": note,
    }
