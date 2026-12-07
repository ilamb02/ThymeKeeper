from datetime import date, timedelta

def calculate_harvest_timeline(plant: dict, start_date_str: str, starting_stage: str = "seed", reference_date: date = None):
    base = plant["days_to_harvest_from_seed"]
    adj = plant.get("starting_stage_adjustments", {}).get(starting_stage, 0)
    adjusted = max(1, base + adj)
    start = date.fromisoformat(start_date_str)
    ref = reference_date or date.today()
    days_elapsed = (ref - start).days
    days_remaining = max(0, adjusted - days_elapsed)
    progress = min(100, int((days_elapsed / adjusted) * 100)) if adjusted else 0
    harvest_date = start + timedelta(days=adjusted)
    milestones = [
        {"day_number": 0, "date": start.isoformat(), "label": "Mission started", "completed": days_elapsed >= 0},
        {"day_number": adjusted // 3, "date": (start + timedelta(days=adjusted // 3)).isoformat(), "label": "Early growth check", "completed": days_elapsed >= adjusted // 3},
        {"day_number": adjusted * 2 // 3, "date": (start + timedelta(days=adjusted * 2 // 3)).isoformat(), "label": "Mid growth", "completed": days_elapsed >= adjusted * 2 // 3},
        {"day_number": adjusted, "date": harvest_date.isoformat(), "label": "Harvest window", "completed": days_elapsed >= adjusted},
    ]
    return {
        "adjusted_days_to_harvest": adjusted,
        "days_elapsed": days_elapsed,
        "days_remaining": days_remaining,
        "progress_percent": progress,
        "estimated_harvest_date": harvest_date.isoformat(),
        "is_ready_to_harvest": days_elapsed >= adjusted,
        "stage_adjustment_days": adj,
        "milestones": milestones,
    }

def calculate_next_watering(plant: dict, last_watered_str: str, reference_date: date = None):
    freq = plant.get("watering_frequency_days", 2)
    last = date.fromisoformat(last_watered_str)
    ref = reference_date or date.today()
    next_date = last + timedelta(days=freq)
    days_until = (next_date - ref).days
    if days_until < 0:
        status = "Overdue"
        is_due = True
    elif days_until == 0:
        status = "Due today"
        is_due = True
    else:
        status = f"In {days_until} day(s)"
        is_due = False
    return {
        "next_watering_date": next_date.isoformat(),
        "status": status,
        "is_due_now": is_due,
        "days_until": days_until,
    }
