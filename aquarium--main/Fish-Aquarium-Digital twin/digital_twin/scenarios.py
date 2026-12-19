def simulate_scenario(
    fish_count,
    feeding_frequency,
    filtration
):

    # Starting values
    ammonia = 0.10
    nitrite = 0.05
    nitrate = 10.0
    water_quality = 100

    # ----------------------------
    # Effect of Fish
    # ----------------------------

    if fish_count > 3:
        extra_fish = fish_count - 3
        ammonia += extra_fish * 0.08

    # ----------------------------
    # Effect of Feeding
    # ----------------------------

    if feeding_frequency == "High":
        ammonia += 0.15
    elif feeding_frequency == "Low":
        ammonia -= 0.03

    # ----------------------------
    # Effect of Filtration
    # ----------------------------

    if filtration == "Good":
        ammonia -= 0.05
        nitrite -= 0.02

    elif filtration == "Poor":
        ammonia += 0.10
        nitrite += 0.05

    # Keep values valid
    ammonia = max(0, ammonia)
    nitrite = max(0, nitrite)

    # ----------------------------
    # Nitrogen Cycle
    # ----------------------------

    converted = ammonia * 0.15
    ammonia -= converted
    nitrite += converted

    converted2 = nitrite * 0.10
    nitrite -= converted2
    nitrate += converted2

    # ----------------------------
    # Water Quality
    # ----------------------------

    water_quality -= ammonia * 50
    water_quality -= nitrite * 20
    water_quality -= nitrate * 0.15

    water_quality = max(0, min(100, water_quality))

    return {
        "ammonia": round(ammonia, 2),
        "nitrite": round(nitrite, 2),
        "nitrate": round(nitrate, 2),
        "water_quality": round(water_quality, 1)
    }