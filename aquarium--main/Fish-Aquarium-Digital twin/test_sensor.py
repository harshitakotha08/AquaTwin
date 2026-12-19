from sensor_simulator import SensorSimulator
import time

sensor = SensorSimulator()

while True:
    data = sensor.get_sensor_data()

    print("----------------------------")

    for key, value in data.items():
        print(f"{key}: {value}")

    time.sleep(1)