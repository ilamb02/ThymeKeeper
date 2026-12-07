# ThymeKeeper

ThymeKeeper is a small web tool for planning and following through on starter gardens. It focuses on plants that can be grown in ordinary indoor or container spaces—windowsills, counters with grow lights, shelves, or small outdoor spots. The idea is to help someone pick a plant that fits their light, time, and taste, then keep a simple record of that growing project until harvest.

The app is built with FastAPI and Jinja2 templates. All plant data is stored locally in a JSON file, and the interface is plain HTML and CSS so it runs in any modern browser without extra front-end frameworks.


## What it does

**Grower profiles.** On first visit the app asks for a name before anything else can be used. Preferences for location, light, harvest speed, plant type, temperature, and flavor notes can be saved with the profile. Those preferences are optional and can be changed later. Once a profile exists, later visits go straight to the home page.

**Home page.** Shows a short overview of the current profile’s situation: how many plants match the saved preferences, the fastest harvest time among those matches, the number of active missions, and a reminder if any mission is due for water today.

**Mission planner.** A form lets you set growing location, light availability, desired harvest speed, plant form, and flavor notes. The recommender scores plants against those choices and returns a ranked list. You can launch a tracked mission from any result.

**Plant library.** A searchable, filterable collection of edible plants covering microgreens, herbs, leafy crops, edible flowers, and medicinal species. Each entry includes basic cultivation numbers, care notes, harvest tips, and a botanical illustration. Individual plant cards can be downloaded as Markdown.

**Mission tracking.** Active missions show days remaining, a progress bar, watering status, and a log of care notes. Starting stage (seed, sprout, or seedling) adjusts the timeline. Each mission can be exported as a Markdown report that includes the plan and the care log. Missions can be deleted when finished.

**Sources.** A short page notes that the numbers are approximate averages drawn from general horticultural knowledge and traditional cultivation practice.


## Running it

From the project folder:

```bash
pip install -r requirements.txt
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Then open http://127.0.0.1:8000 in a browser. The first screen will ask for a name. After the profile is created the app opens on the home page.


## Layout

- `app.py` — routes and request handling
- `src/` — data loading, recommendation scoring, timeline math, care notes, and mission storage
- `data/plants.json` — the plant library
- `data/missions.json` and `data/users.json` — local storage for missions and profiles
- `templates/` — HTML pages
- `static/css/style.css` — styles, including the leaf-pattern background
- `static/images/` — plant illustrations
- `tests/test_app.py` — basic route and logic checks


## Notes

Plant counts, harvest days, and watering intervals are practical averages meant for indoor and container growing. Real results depend on light, temperature, cultivar, and starting stage. The app does not give medical advice; medicinal entries only describe common culinary or tea uses.

All plant text and illustrations in this project were written or drawn for ThymeKeeper. The project was started by Imani L.
