import random
import time
import json
from pathlib import Path
# ==========================================
# Fish Aquarium Digital Twin v2.0
# Simulation Engine
# ==========================================

MAX_HISTORY = 30
IDEAL_TEMP = 26.0
IDEAL_PH = 7.2
IDEAL_OXYGEN = 7.0


PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "aquarium_data.json"
CONTROL_FILE = PROJECT_DIR / "simulation_control.json"

# ==========================================
# Fish Class
# ==========================================

class Fish:

    def __init__(self, name):

        self.name = name
        self.health = 100
        self.hunger = 0
        self.age = 0
        self.speed = "Normal"
        self.fin_movement = "Normal"
        self.feeding_pattern = "Normal"
        self.disease_risk = "Low"

    def update(self, oxygen, ammonia, temperature, ph, feeding):

        self.age += 1

        # ----------------------------
        # Hunger
        # ----------------------------

        if feeding:
            self.hunger = max(0, self.hunger - 35)
        else:
            self.hunger = min(100, self.hunger + 6)

        if feeding:
            self.feeding_pattern = "Active"
        elif self.hunger > 70:
            self.feeding_pattern = "Hungry"
        else:
            self.feeding_pattern = "Normal"
        # ----------------------------
        # Hunger affects health
        # ----------------------------

        if self.hunger > 70:
            self.health -= 1

        # ----------------------------
        # Oxygen Effect
        # ----------------------------
        
        if oxygen < 5:
            self.speed = "Slow"
            self.health -= 2
        elif oxygen < 6:
            self.speed = "Moderate"
            self.health -= 1
        else:
            self.speed = "Normal"

        # ----------------------------
        # Fin Movement
        # ----------------------------

        if self.health < 50:
            self.fin_movement = "Low"
        elif self.speed == "Slow":
            self.fin_movement = "Low"
        else:
            self.fin_movement = "Normal"

        # ----------------------------
        # Ammonia Effect
        # ----------------------------

        if ammonia > 0.5:
            self.health -= 2

        # ----------------------------
        # Temperature Effect
        # ----------------------------

        if temperature < 24 or temperature > 29:
            self.health -= 1

        # ----------------------------
        # pH Effect
        # ----------------------------

        if ph < 6.8 or ph > 7.8:
            self.health -= 1

        # ----------------------------
        # Healthy Recovery
        # ----------------------------

        if (
            oxygen >= 7
            and ammonia < 0.2
            and self.hunger < 40
            and 24 <= temperature <= 28
        ):
            self.health += 1

        self.health = max(0, min(100, self.health))

        # ----------------------------
        # Disease Risk
        # ----------------------------

        if self.health >= 80:
            self.disease_risk = "Low"
        elif self.health >= 50:
            self.disease_risk = "Medium"
        else:
            self.disease_risk = "High"


# ==========================================
# Aquarium Class
# ==========================================

class Aquarium:

    def __init__(self):

        self.day = 1
        self.cycle = 0

        self.temperature = 26.0
        self.ph = 7.2
        self.oxygen = 7.0

        self.ammonia = 0.10
        self.nitrite = 0.05
        self.nitrate = 10.0

        self.water_quality = 100
        self.disease_risk = "Low"

        self.history = []

        self.fish = [
            Fish("Goldfish 1"),
            Fish("Goldfish 2"),
            Fish("Goldfish 3")
        ]

    # ======================================

    def simulate_environment(self):

        self.cycle += 1

        if self.cycle % 20 == 0:
            self.day += 1

        feeding = (self.cycle % 5 == 0)

        # ----------------------------
        # Temperature
        # ----------------------------

        self.temperature += random.uniform(-0.2, 0.2)
        self.temperature = max(24, min(29, self.temperature))

        # ----------------------------
        # pH
        # ----------------------------

        self.ph += random.uniform(-0.02, 0.02)
        self.ph = max(6.5, min(8.0, self.ph))

        # ----------------------------
        # Feeding
        # ----------------------------

        if feeding:
            self.ammonia += 0.08

        # ----------------------------
        # Nitrogen Cycle
        # ----------------------------

        converted = self.ammonia * 0.15
        self.ammonia -= converted
        self.nitrite += converted

        converted2 = self.nitrite * 0.10
        self.nitrite -= converted2
        self.nitrate += converted2

        # ----------------------------
        # Oxygen
        # ----------------------------
        self.oxygen = 8 - ((self.temperature - 24) * 0.3)

        # ----------------------------
        # Water Quality
        # ----------------------------

        quality = 100

        quality -= self.ammonia * 50
        quality -= self.nitrite * 20
        quality -= self.nitrate * 0.15
        if self.oxygen < 7:
            quality -= (7 - self.oxygen) * 10

        if self.ph < 6.8:
            quality -= (6.8 - self.ph) * 20

        elif self.ph > 7.8:
            quality -= (self.ph - 7.8) * 20

        if self.temperature < 24:
            quality -= (24 - self.temperature) * 5

        elif self.temperature > 28:
            quality -= (self.temperature - 28) * 5

        self.water_quality = max(0, min(100, quality))

        # ----------------------------
        # Virus Risk
        # ----------------------------

        if self.water_quality >= 85 and self.ammonia < 0.2:
            self.disease_risk = "Low"

        elif self.water_quality >= 70:
            self.disease_risk = "Medium"

        else:
            self.disease_risk = "High"

        # ----------------------------
        # Update Fish
        # ----------------------------

        for fish in self.fish:

            fish.update(
                self.oxygen,
                self.ammonia,
                self.temperature,
                self.ph,
                feeding
            )
        # ----------------------------
        # Console Output
        # ----------------------------

        print("\n" + "=" * 60)
        print("        FISH AQUARIUM DIGITAL TWIN")
        print("=" * 60)

        print(f"Day            : {self.day}")
        print(f"Temperature    : {self.temperature:.1f} °C")
        print(f"pH             : {self.ph:.2f}")
        print(f"Oxygen         : {self.oxygen:.2f} mg/L")
        print(f"Ammonia        : {self.ammonia:.2f} ppm")
        print(f"Nitrite        : {self.nitrite:.2f} ppm")
        print(f"Nitrate        : {self.nitrate:.2f} ppm")
        print(f"Water Quality  : {self.water_quality:.1f}%")
        print(f"Disease Risk   : {self.disease_risk}")
        print(f"Fish Fed       : {feeding}")

        print("\nFish Status")

        total_health = 0

        for fish in self.fish:

            total_health += fish.health

            print("-" * 40)
            print("Name          :", fish.name)
            print("Age           :", fish.age)
            print("Health        :", fish.health)
            print("Hunger        :", fish.hunger)
            print("Swimming      :", fish.speed)
            print("Fin Movement  :", fish.fin_movement)
            print("Feeding       :", fish.feeding_pattern)
            print("Disease Risk  :", fish.disease_risk)

        average_health = round(
            sum(f.health for f in self.fish) / len(self.fish),
            1
        )

        # ----------------------------
        # Save Current Reading
        # ----------------------------

        record = {
            "day": self.day,
            "temperature": round(self.temperature, 1),
            "ph": round(self.ph, 2),
            "oxygen": round(self.oxygen, 2),
            "ammonia": round(self.ammonia, 2),
            "nitrite": round(self.nitrite, 2),
            "nitrate": round(self.nitrate, 2),
            "water_quality": round(self.water_quality, 1),
            "disease_risk": self.disease_risk,
            "feeding": feeding
        }

        self.history.append(record)

        if len(self.history) > MAX_HISTORY:
            self.history.pop(0)

        # ----------------------------
        # Fish JSON
        # ----------------------------

        fish_data = []

        healthy_fish = 0

        for fish in self.fish:

            if fish.health >= 80:
                healthy_fish += 1

            fish_data.append({
                "name": fish.name,
                "age": fish.age,
                "health": fish.health,
                "hunger": fish.hunger,
                "speed": fish.speed,
                "fin_movement": fish.fin_movement,
                "feeding_pattern": fish.feeding_pattern,
                "disease_risk": fish.disease_risk
            })

        # ----------------------------
        # Summary
        # ----------------------------

        summary = {
            "fish_count": len(self.fish),
            "healthy_fish": healthy_fish,
            "average_health": average_health,
            "water_quality": round(self.water_quality, 1),
            "disease_risk": self.disease_risk
        }

        # ----------------------------
        # Complete JSON
        # ----------------------------

        data = {
            "current": record,
            "history": self.history,
            "fish": fish_data,
            "summary": summary
        }

        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)


# ==========================================
# Main
# ==========================================

def main():

    aquarium = Aquarium()

    print("=" * 60)
    print("🐠 Fish Aquarium Digital Twin Started")
    print("=" * 60)

    while True:

        # Read the Start/Pause control written by the Streamlit dashboard.
        # If the control file is missing or invalid, keep the simulation running.
        try:
            with open(CONTROL_FILE, "r", encoding="utf-8") as control_file:
                control = json.load(control_file)
            simulation_running = control.get("running", True)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            simulation_running = True

        if simulation_running:
            aquarium.simulate_environment()

        time.sleep(2)


if __name__ == "__main__":
    main()