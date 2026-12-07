# ThymeKeeper

ThymeKeeper is for the person who keeps meaning to grow something but never quite starts. It is a small web app that helps you pick an edible plant that actually fits the space you have—a windowsill that gets a few hours of sun, a counter with a grow light, a shelf, or a pot on the balcony—and then keeps a simple record of that project until you harvest it.

You tell it a little about your light, how soon you want something to eat, and what flavors you like. It suggests plants that match, and you can track the one you choose. No accounts, no extra apps. Just a name the first time you open it, then the home page after that.

It was started by Imani L., who got tired of seed packets that promised “easy” and then stayed in the drawer.


## What you can do with it

**Make a profile.** The first screen asks for your name. That part is required—someone has to take responsibility for the basil. You can also save optional preferences: where you grow, how much light you have, how fast you want a harvest, what kinds of plants you lean toward, and flavor notes. Those preferences stick around and can be changed later. Once the profile exists, the app stops asking and just opens on the home page.

**See the home page.** It gives you a short snapshot: how many plants match your preferences, the fastest harvest among them, how many missions you are currently tracking, and whether any of them are due for water today. 

**Plan a mission.** A form lets you set location, light, desired speed, plant type, and flavor notes. The app ranks plants against those choices. You can start a tracked mission from any of the results if one of them looks like something you might actually grow.

**Browse the plant library.** There is a searchable collection of edible plants—microgreens, herbs, leafy crops, edible flowers, and a few medicinal species. Each entry has basic growing numbers, care notes, harvest tips, and an illustration. You can download any plant card as a Markdown file if you want to keep a copy outside the app.

**Track a mission.** Active missions show days left, a progress bar, watering status, and a log of care notes. If you start from a sprout or seedling instead of seed, the timeline adjusts so you are not waiting for a plant that is already halfway there. You can export any mission as a Markdown report that includes the plan and the notes you added. Finished missions can be deleted when you are done with them.

**Check the sources.** A short page lists the public horticultural references the numbers are drawn from and reminds you that the values are practical averages, not promises. 


## How to run it

From the project folder:

```bash
pip install -r requirements.txt
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. The first screen asks for a name. After you create a profile the app goes to the home page and leaves you alone.


## What is in the folder

- `app.py` — the routes
- `src/` — loading the plant data, scoring recommendations, calculating timelines, care notes, and storing missions
- `data/plants.json` — the plant library
- `data/missions.json` and `data/users.json` — local storage for missions and profiles
- `templates/` — the HTML pages
- `static/css/style.css` — the styles, including the leaf-pattern background
- `static/images/` — the plant illustrations
- `tests/test_app.py` — basic checks so things do not quietly break


## A note on the numbers

Days-to-harvest, watering intervals, and light needs are working averages meant for indoor and container growing. Real results depend on your light, temperature, the specific cultivar, and whether you started from seed, sprout, or seedling. 

Medicinal entries only describe common culinary or tea uses. The app does not give medical advice, and it will not water your plants for you.