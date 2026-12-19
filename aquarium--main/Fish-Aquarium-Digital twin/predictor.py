def predict(current, history):

    prediction = []

    # ----------------------------
    # Ammonia Trend
    # ----------------------------

    if len(history) >= 3:

        ammonia_values = [
            item["ammonia"]
            for item in history[-3:]
        ]

        if ammonia_values[0] < ammonia_values[1] < ammonia_values[2]:
            prediction.append({
                "level": "warning",
                "message": "⚠ Ammonia is continuously increasing. Possible ammonia spike ahead."
            })

    # ----------------------------
    # Nitrite Trend
    # ----------------------------

    if len(history) >= 3:

        nitrite_values = [
            item["nitrite"]
            for item in history[-3:]
        ]

        if nitrite_values[0] < nitrite_values[1] < nitrite_values[2]:
            prediction.append({
                "level": "warning",
                "message": "⚠ Nitrite is increasing. Monitor the nitrogen cycle."
            })

    # ----------------------------
    # Water Quality Trend
    # ----------------------------

    if len(history) >= 3:

        quality_values = [
            item["water_quality"]
            for item in history[-3:]
        ]

        if quality_values[0] > quality_values[1] > quality_values[2]:
            prediction.append({
                "level": "warning",
                "message": "⚠ Water quality is continuously decreasing."
            })

    # ----------------------------
    # Current Ammonia
    # ----------------------------

    if current["ammonia"] > 0.4:
        prediction.append({
            "level": "warning",
            "message": "☣ Ammonia level is already high."
        })

    # ----------------------------
    # Current Oxygen
    # ----------------------------

    if current["oxygen"] < 5.5:
        prediction.append({
            "level": "warning",
            "message": "💧 Oxygen level is decreasing."
        })

    # ----------------------------
    # Healthy Condition
    # ----------------------------

    if len(prediction) == 0:
        prediction.append({
            "level": "good",
            "message": "✅ Aquarium is stable. No immediate prediction alerts."
        })

    return prediction