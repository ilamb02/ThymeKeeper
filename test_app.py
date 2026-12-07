
from __future__ import annotations

from datetime import date
import json
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from app import app
from src.care import build_care_plan, format_log_entry
from src.data_loader import (
    DEFAULT_PLANTS_PATH,
    filter_plants_by_query,
    get_plant_by_id,
    load_plants,
)
from src.mission import add_mission_log, create_mission, export_mission_markdown
from src.recommender import recommend_plants
from src.timeline import calculate_harvest_timeline, calculate_next_watering


@pytest.fixture()
def isolated_missions_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # Isolated Missions File
    temp_missions = tmp_path / "missions.json"
    temp_missions.write_text("[]", encoding="utf-8")
    # Ensure state attributes exist before monkeypatching
    if not hasattr(app.state, "plants_path"):
        app.state.plants_path = DEFAULT_PLANTS_PATH
    if not hasattr(app.state, "missions_path"):
        app.state.missions_path = temp_missions
    if not hasattr(app.state, "users_path"):
        from src.data_loader import DEFAULT_USERS_PATH
        app.state.users_path = DEFAULT_USERS_PATH
    monkeypatch.setattr(app.state, "plants_path", DEFAULT_PLANTS_PATH)
    monkeypatch.setattr(app.state, "missions_path", temp_missions)
    return temp_missions


@pytest.fixture()
def client(isolated_missions_file: Path) -> TestClient:
    # Client
    return TestClient(app)


def test_load_and_filter_plants() -> None:
    plants = load_plants()
    assert len(plants) >= 12

    broccoli = get_plant_by_id("broccoli-microgreens")
    assert broccoli is not None
    assert broccoli["plant_form"] == "microgreen"
    assert get_plant_by_id("unknown-species") is None

    microgreens = filter_plants_by_query(plants, plant_form="microgreen")
    assert len(microgreens) >= 3
    assert all(p["plant_form"] == "microgreen" for p in microgreens)

    peppery = filter_plants_by_query(plants, query="peppery")
    assert any(p["id"] == "radish-microgreens" for p in peppery)


def test_recommender_scoring_and_ranking() -> None:
    plants = load_plants()
    matches = recommend_plants(
        plants=plants,
        location="windowsill",
        light_needs="medium",
        speed_category="ultra_fast",
        plant_form="microgreen",
        max_results=5,
    )
    assert len(matches) == 5
    assert matches[0]["plant_form"] == "microgreen"
    assert matches[0]["match_percentage"] >= matches[-1]["match_percentage"]
    assert len(matches[0]["match_reasons"]) >= 1


def test_timeline_stage_adjustments_and_watering() -> None:
    basil = get_plant_by_id("genovese-basil")
    assert basil is not None

    seed_tl = calculate_harvest_timeline(
        plant=basil,
        start_date_str="2026-12-01",
        starting_stage="seed",
        reference_date=date(2026, 12, 8),
    )
    seedling_tl = calculate_harvest_timeline(
        plant=basil,
        start_date_str="2026-12-01",
        starting_stage="seedling",
        reference_date=date(2026, 12, 8),
    )

    assert seed_tl["adjusted_days_to_harvest"] == 42
    assert seedling_tl["adjusted_days_to_harvest"] == 24
    assert seedling_tl["adjusted_days_to_harvest"] < seed_tl["adjusted_days_to_harvest"]
    assert seed_tl["days_elapsed"] == 7

    watering = calculate_next_watering(
        plant=basil,
        last_watered_str="2026-12-05",
        reference_date=date(2026, 12, 8),
    )
    assert watering["is_due_now"] is True
    assert watering["status"] == "Overdue"


def test_care_and_mission_markdown_export(tmp_path: Path) -> None:
    missions_file = tmp_path / "missions.json"
    missions_file.write_text("[]", encoding="utf-8")

    radish = get_plant_by_id("radish-microgreens")
    assert radish is not None

    care = build_care_plan(radish, starting_stage="sprouted_seed")
    assert "bottom-watering" in care["stage_focus"].lower()

    entry = format_log_entry("Watered", "Bottom-watered 100ml")
    assert entry["action"] == "Watered"

    mission = create_mission(
        plant=radish,
        mission_name="Red Radish Sprint",
        grower_name="Alex",
        location="windowsill",
        starting_stage="seed",
        start_date="2026-12-01",
        notes="Testing tray drainage.",
        missions_path=missions_file,
    )
    updated = add_mission_log(
        mission_id=mission["mission_id"],
        action="Observation",
        note="Bright purple stems appearing.",
        missions_path=missions_file,
    )
    assert updated is not None
    assert len(updated["logs"]) == 2

    md = export_mission_markdown(updated, radish)
    assert "# Mission Plan: Red Radish Sprint" in md
    assert "Bright purple stems appearing." in md
    assert "Rambo Purple Radish Microgreens" in md


def test_core_html_routes(client: TestClient) -> None:
    res_home = client.get("/")
    assert res_home.status_code == 200
    assert "ThymeKeeper" in res_home.text

    res_plan = client.get("/plan")
    assert res_plan.status_code == 200
    assert "Configure Your Grow Mission" in res_plan.text

    res_results = client.post(
        "/results",
        data={
            "location": "windowsill",
            "light_needs": "medium",
            "speed_category": "ultra_fast",
            "plant_form": "microgreen",
            "starting_stage": "seed",
            "start_date": "2026-12-05",
        },
    )
    assert res_results.status_code == 200
    assert "Recommended Mission Matches" in res_results.text

    res_browse = client.get("/browse?plant_form=edible_flower")
    assert res_browse.status_code == 200
    assert "Nasturtium" in res_browse.text

    res_detail = client.get("/plant/nasturtium")
    assert res_detail.status_code == 200
    assert "Tropaeolum majus" in res_detail.text

    res_missing = client.get("/plant/does-not-exist")
    assert res_missing.status_code == 404


def test_mission_workflow_create_log_and_download(client: TestClient) -> None:
    create_resp = client.post(
        "/mission/create",
        data={
            "plant_id": "arugula",
            "mission_name": "Peppery Salad Box",
            "grower_name": "Taylor",
            "location": "windowsill",
            "starting_stage": "seed",
            "start_date": "2026-12-05",
            "notes": "Window planter box",
        },
        follow_redirects=False,
    )
    assert create_resp.status_code == 303
    mission_url = create_resp.headers["location"]
    assert mission_url.startswith("/mission/msn-arugula-")

    mission_page = client.get(mission_url)
    assert mission_page.status_code == 200
    assert "Peppery Salad Box" in mission_page.text

    log_resp = client.post(
        f"{mission_url}/log",
        data={"action": "Watered", "note": "Light misting across surface"},
        follow_redirects=False,
    )
    assert log_resp.status_code == 303

    missions_list = client.get("/missions")
    assert missions_list.status_code == 200
    assert "Peppery Salad Box" in missions_list.text

    download_resp = client.get(f"{mission_url}/download")
    assert download_resp.status_code == 200
    assert "text/markdown" in download_resp.headers["content-type"]
    assert "# Mission Plan: Peppery Salad Box" in download_resp.text
    assert "Light misting across surface" in download_resp.text
