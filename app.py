from fastapi import FastAPI, Request, Form, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import Optional
from datetime import date, datetime
import json
from pathlib import Path

from src.data_loader import load_plants, get_plant_by_id, filter_plants_by_query
from src.recommender import recommend_plants
from src.timeline import calculate_harvest_timeline, calculate_next_watering
from src.care import build_care_plan
from src.mission import create_mission, load_missions, get_mission, add_mission_log, export_mission_markdown

app = FastAPI(title="ThymeKeeper")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def humanize(value):
    if not value:
        return ""
    return str(value).replace("_", " ").title()

templates.env.filters["humanize"] = humanize

# Simple in-memory users for demo (persisted to data/users.json)
USERS_PATH = Path("data/users.json")
if not USERS_PATH.exists():
    USERS_PATH.write_text("[]")

def load_users():
    return json.loads(USERS_PATH.read_text() or "[]")

def save_users(users):
    USERS_PATH.write_text(json.dumps(users, indent=2))

def get_current_user(user_id: Optional[str] = None):
    if not user_id:
        return None
    for u in load_users():
        if u.get("user_id") == user_id:
            return u
    return None

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, user_id: Optional[str] = Cookie(None)):
    plants = load_plants()
    missions = load_missions()
    current_user = get_current_user(user_id)

    # Personalize featured plants and fastest average based on user preferences
    prefs = (current_user or {}).get("preferences") or {}
    preferred_form = prefs.get("plant_form") or ""
    preferred_speed = prefs.get("speed_category") or ""
    preferred_light = prefs.get("light_needs") or ""

    # Filter candidates by preference when set
    candidates = plants
    if preferred_form:
        candidates = [p for p in candidates if p.get("plant_form") == preferred_form]
    if preferred_speed:
        candidates = [p for p in candidates if p.get("speed_category") == preferred_speed]
    if preferred_light:
        candidates = [p for p in candidates if p.get("light_needs") == preferred_light]
    if not candidates:
        candidates = plants  # fall back if filters remove everything

    featured = sorted(candidates, key=lambda p: p.get("days_to_harvest_from_seed", 999))[:6]

    # Personalized stats
    personalized = bool(preferred_form or preferred_speed or preferred_light)
    plant_count = len(candidates) if personalized else len(plants)
    harvest_days = [p.get("days_to_harvest_from_seed") for p in candidates if isinstance(p.get("days_to_harvest_from_seed"), (int, float))]
    if harvest_days:
        fastest_avg = min(harvest_days)
        fastest_label = f"{fastest_avg} days"
    else:
        fastest_avg = 7
        fastest_label = "7–10 days"

    forms = sorted({p.get("plant_form") for p in (candidates if personalized else plants) if p.get("plant_form")})
    category_count = len(forms)

    # Count missions needing water today
    from src.timeline import calculate_next_watering
    from datetime import date
    due_today = 0
    for m in missions:
        plant = next((p for p in plants if p["id"] == m.get("plant_id")), None)
        if plant:
            w = calculate_next_watering(plant, m.get("last_watered") or m.get("start_date", ""), date.today())
            if w.get("is_due_now"):
                due_today += 1

    return templates.TemplateResponse(request, "index.html", {
        "request": request,
        "total_plants": plant_count,
        "personalized": personalized,
        "active_missions_count": len(missions),
        "featured_plants": featured,
        "current_user": current_user,
        "fastest_label": fastest_label,
        "category_count": category_count,
        "preferred_form": preferred_form,
        "preferred_speed": preferred_speed,
        "due_today": due_today,
    })

@app.get("/plan", response_class=HTMLResponse)
async def plan_form(request: Request, user_id: Optional[str] = Cookie(None)):
    return templates.TemplateResponse(request, "plan.html", {
        "request": request,
        "today": date.today().isoformat(),
        "current_user": get_current_user(user_id),
    })

@app.post("/results", response_class=HTMLResponse)
async def results(
    request: Request,
    location: str = Form(""),
    light_needs: str = Form(""),
    speed_category: str = Form(""),
    plant_form: str = Form(""),
    temperature_preference: str = Form(""),
    flavor_preference: str = Form(""),
    starting_stage: str = Form("seed"),
    start_date: str = Form(""),
    use_preferences: Optional[str] = Form(None),
    user_id: Optional[str] = Cookie(None),
):
    plants = load_plants()
    current = get_current_user(user_id)
    if use_preferences == "yes" and current and current.get("preferences"):
        prefs = current["preferences"]
        location = prefs.get("location", location)
        light_needs = prefs.get("light_needs", light_needs)
        speed_category = prefs.get("speed_category", speed_category)
        plant_form = prefs.get("plant_form", plant_form)
        temperature_preference = prefs.get("temperature_preference", temperature_preference)
        flavor_preference = prefs.get("flavor_preference", flavor_preference)
    recs = recommend_plants(
        plants, location, light_needs, speed_category, plant_form,
        temperature_preference, flavor_preference, max_results=8
    )
    for r in recs:
        tl = calculate_harvest_timeline(r, start_date or date.today().isoformat(), starting_stage)
        r["timeline_preview"] = tl
    return templates.TemplateResponse(request, "results.html", {
        "request": request,
        "recommendations": recs,
        "filters": {
            "location": location,
            "starting_stage": starting_stage,
            "start_date": start_date or date.today().isoformat(),
        },
        "current_user": current,
    })

@app.get("/browse", response_class=HTMLResponse)
async def browse(request: Request, q: str = "", plant_form: str = "", light_needs: str = "", speed_category: str = "", user_id: Optional[str] = Cookie(None)):
    plants = load_plants()
    filtered = filter_plants_by_query(plants, q, plant_form, light_needs, speed_category)
    return templates.TemplateResponse(request, "browse.html", {
        "request": request,
        "plants": filtered,
        "total_count": len(plants),
        "q": q,
        "plant_form": plant_form,
        "light_needs": light_needs,
        "speed_category": speed_category,
        "current_user": get_current_user(user_id),
    })

@app.get("/plant/{plant_id}", response_class=HTMLResponse)
async def plant_detail(request: Request, plant_id: str, user_id: Optional[str] = Cookie(None)):
    plant = get_plant_by_id(plant_id)
    if not plant:
        return HTMLResponse("Plant not found", status_code=404)
    stage_previews = {}
    for stage in ["seed", "sprouted_seed", "seedling", "established_plant"]:
        tl = calculate_harvest_timeline(plant, date.today().isoformat(), stage)
        stage_previews[stage] = tl
    return templates.TemplateResponse(request, "plant_detail.html", {
        "request": request,
        "plant": plant,
        "stage_previews": stage_previews,
        "today": date.today().isoformat(),
        "current_user": get_current_user(user_id),
    })

@app.post("/mission/create")
async def create_mission_endpoint(
    plant_id: str = Form(...),
    mission_name: str = Form(...),
    grower_name: str = Form(""),
    location: str = Form(""),
    starting_stage: str = Form("seed"),
    start_date: str = Form(""),
    notes: str = Form(""),
):
    plant = get_plant_by_id(plant_id)
    if not plant:
        return HTMLResponse("Plant not found", status_code=404)
    mission = create_mission(
        plant, mission_name, grower_name or "Grower", location,
        starting_stage, start_date or date.today().isoformat(), notes
    )
    return RedirectResponse(f"/mission/{mission['mission_id']}", status_code=303)

@app.get("/mission/{mission_id}", response_class=HTMLResponse)
async def mission_view(request: Request, mission_id: str, user_id: Optional[str] = Cookie(None)):
    mission = get_mission(mission_id)
    if not mission:
        return HTMLResponse("Mission not found", status_code=404)
    plant = get_plant_by_id(mission["plant_id"])
    timeline = calculate_harvest_timeline(plant, mission["start_date"], mission["starting_stage"])
    watering = calculate_next_watering(plant, mission.get("last_watered", mission["start_date"]))
    care_plan = build_care_plan(plant, mission["starting_stage"])
    return templates.TemplateResponse(request, "mission.html", {
        "request": request,
        "mission": mission,
        "plant": plant,
        "timeline": timeline,
        "watering": watering,
        "care_plan": care_plan,
        "current_user": get_current_user(user_id),
    })

@app.post("/mission/{mission_id}/log")
async def log_action(mission_id: str, action: str = Form(...), note: str = Form("")):
    add_mission_log(mission_id, action, note)
    return RedirectResponse(f"/mission/{mission_id}", status_code=303)

@app.get("/mission/{mission_id}/download")
async def download_mission(mission_id: str):
    mission = get_mission(mission_id)
    if not mission:
        return HTMLResponse("Not found", status_code=404)
    plant = get_plant_by_id(mission["plant_id"])
    md = export_mission_markdown(mission, plant)
    return PlainTextResponse(md, media_type="text/markdown", headers={
        "Content-Disposition": f'attachment; filename="{mission["mission_name"].replace(" ", "_")}.md"'
    })

@app.get("/plant/{plant_id}/download")
async def download_plant(plant_id: str):
    plant = get_plant_by_id(plant_id)
    if not plant:
        return HTMLResponse("Not found", status_code=404)
    lines = [
        f"# {plant.get('common_name', plant_id)}",
        f"*{plant.get('scientific_name', '')}*",
        "",
        plant.get("short_description", ""),
        "",
        f"**Form:** {plant.get('plant_form', '').replace('_', ' ').title()}",
        f"**Days to harvest (from seed):** {plant.get('days_to_harvest_from_seed', '—')}",
        f"**Light:** {plant.get('light_needs', '').replace('_', ' ').title()}",
        f"**Temperature:** {plant.get('temperature_preference', '').title()}",
        f"**Watering:** every {plant.get('watering_frequency_days', '—')} days",
        f"**Calories per cup:** {plant.get('calories_per_cup', '—')}",
        "",
        "**Care notes**",
        plant.get("general_care_instructions", ""),
        "",
        "**Harvest tips**",
        plant.get("harvest_tips", ""),
        "",
        "*Exported from ThymeKeeper*",
    ]
    md = "\n".join(str(x) for x in lines if x is not None)
    return PlainTextResponse(md, media_type="text/markdown", headers={
        "Content-Disposition": f'attachment; filename="plant-{plant_id}.md"'
    })

@app.post("/mission/{mission_id}/delete")
async def delete_mission(mission_id: str):
    missions = load_missions()
    missions = [m for m in missions if m["mission_id"] != mission_id]
    Path("data/missions.json").write_text(json.dumps(missions, indent=2))
    return RedirectResponse("/missions", status_code=303)

@app.get("/missions", response_class=HTMLResponse)
async def missions_list(request: Request, user_id: Optional[str] = Cookie(None)):
    missions = load_missions()
    views = []
    for m in missions:
        plant = get_plant_by_id(m["plant_id"])
        if not plant:
            continue
        timeline = calculate_harvest_timeline(plant, m["start_date"], m["starting_stage"])
        watering = calculate_next_watering(plant, m.get("last_watered", m["start_date"]))
        views.append({"mission": m, "plant": plant, "timeline": timeline, "watering": watering})
    return templates.TemplateResponse(request, "missions.html", {
        "request": request,
        "mission_views": views,
        "current_user": get_current_user(user_id),
    })

@app.get("/sources", response_class=HTMLResponse)
async def sources(request: Request, user_id: Optional[str] = Cookie(None)):
    plants = load_plants()
    return templates.TemplateResponse(request, "sources.html", {
        "request": request,
        "plants": plants,
        "current_user": get_current_user(user_id),
    })

@app.get("/profile", response_class=HTMLResponse)
async def profile(request: Request, user_id: Optional[str] = Cookie(None)):
    return templates.TemplateResponse(request, "profile.html", {
        "request": request,
        "current_user": get_current_user(user_id),
        "all_users": load_users(),
    })

@app.post("/profile/create")
async def create_profile(
    name: str = Form(...),
    location: str = Form(""),
    light_needs: str = Form(""),
    speed_category: str = Form(""),
    plant_form: str = Form(""),
    temperature_preference: str = Form(""),
    flavor_preference: list = Form([]),
    skip_prefs: Optional[str] = Form(None),
):
    users = load_users()
    uid = f"usr-{len(users)+1}"
    prefs = {}
    if skip_prefs != "yes":
        prefs = {
            "location": location,
            "light_needs": light_needs,
            "speed_category": speed_category,
            "plant_form": plant_form,
            "temperature_preference": temperature_preference,
            "flavor_preference": ",".join(flavor_preference) if flavor_preference else "",
        }
    users.append({
        "user_id": uid,
        "name": name,
        "created_date": date.today().isoformat(),
        "preferences": prefs,
    })
    save_users(users)
    resp = RedirectResponse("/", status_code=303)
    resp.set_cookie("user_id", uid)
    return resp

@app.post("/profile/update")
async def update_profile(
    location: str = Form(""),
    light_needs: str = Form(""),
    speed_category: str = Form(""),
    plant_form: str = Form(""),
    temperature_preference: str = Form(""),
    flavor_preference: list = Form([]),
    user_id: Optional[str] = Cookie(None),
):
    users = load_users()
    for u in users:
        if u.get("user_id") == user_id:
            u["preferences"] = {
                "location": location,
                "light_needs": light_needs,
                "speed_category": speed_category,
                "plant_form": plant_form,
                "temperature_preference": temperature_preference,
                "flavor_preference": ",".join(flavor_preference) if flavor_preference else "",
            }
            break
    save_users(users)
    return RedirectResponse("/profile", status_code=303)

@app.post("/profile/select")
async def select_profile(user_id: str = Form(...)):
    resp = RedirectResponse("/", status_code=303)
    resp.set_cookie("user_id", user_id)
    return resp
