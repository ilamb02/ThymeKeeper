# ThymeKeeper

Starter gardens for every space. A FastAPI + Jinja2 web app that helps you plan, launch, and track indoor and container growing missions for microgreens, herbs, leafy crops, edible flowers, and medicinal plants.

## Features
- Smart recommender based on location, light, speed, and flavor
- Full plant compendium with 160+ edible plants
- Mission tracking with watering alerts and care logs
- Grower profiles with saved preferences
- Downloadable mission plans (Markdown)

## Run
```bash
pip install -r requirements.txt
uvicorn app:app --reload
```
Open http://127.0.0.1:8000

## Data
Plant data lives in `data/plants.json`. Images are in `static/images/`.
