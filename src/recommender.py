def recommend_plants(plants, location="", light_needs="", speed_category="", plant_form="", temperature_preference="", flavor_preference="", max_results=5):
    scored = []
    for p in plants:
        score = 0
        reasons = []
        if plant_form and p.get("plant_form") == plant_form:
            score += 30
            reasons.append(f"Matches preferred form: {plant_form}")
        if light_needs and p.get("light_needs") == light_needs:
            score += 25
            reasons.append(f"Suitable for {light_needs} light")
        if speed_category and p.get("speed_category") == speed_category:
            score += 20
            reasons.append(f"Harvest speed: {speed_category}")
        if location and location in p.get("best_location", []):
            score += 15
            reasons.append(f"Works well on {location}")
        if temperature_preference and p.get("temperature_preference") == temperature_preference:
            score += 10
            reasons.append(f"Prefers {temperature_preference} temperatures")
        if flavor_preference:
            tags = [t.lower() for t in p.get("flavor_tags", [])]
            if flavor_preference.lower() in tags:
                score += 10
                reasons.append(f"Flavor note: {flavor_preference}")
        if score == 0:
            score = 5
            reasons.append("General match")
        p_copy = dict(p)
        p_copy["match_percentage"] = min(100, score)
        p_copy["match_reasons"] = reasons
        scored.append(p_copy)
    scored.sort(key=lambda x: x["match_percentage"], reverse=True)
    return scored[:max_results]
