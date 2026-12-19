# 🐠 AquaTwin – Fish Aquarium Digital Twin

AquaTwin is an AI-powered aquarium monitoring system developed using Digital Twin Technology. It provides real-time aquarium simulation, water quality monitoring, fish health prediction, and interactive 3D visualization to help maintain a healthy aquatic environment.

## 🚀 Features

- **Real-Time Monitoring:** Monitors aquarium temperature, pH, dissolved oxygen, ammonia, nitrite, and nitrate levels.
- **3D Aquarium Visualization:** Interactive 3D aquarium view with a digital representation of the fish tank.
- **AI-Based Predictions:** Predicts fish health conditions and potential aquarium risks.
- **Water Quality Analysis:** Evaluates water parameters and identifies unsafe conditions.
- **What-If Simulation:** Simulates different aquarium conditions to analyze their impact.
- **Automated Email Alerts:** Sends email notifications when aquarium parameters reach unsafe levels.
- **Interactive Dashboard:** Displays aquarium status, sensor values, history, and predictions.

## 🛠️ Technologies Used

- Python
- Streamlit
- Machine Learning
- Pandas
- NumPy
- Plotly
- HTML, CSS, JavaScript
- Three.js
- SMTP (Email Notifications)

## 📂 Project Structure

```text
AquaTwin/
│
├── dashboard.py
├── simulation.py
├── predictor.py
├── notifications.py
├── requirements.txt
├── aquarium_data.json
├── simulation_control.json
│
├── digital_twin/
│   ├── aquarium_3d.html
│   └── scenarios.py
│
├── tests/
├── .gitignore
└── .env.example
```

## ⚙️ Installation and Setup

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate to the project folder:

```bash
cd "Fish-Aquarium-Digital twin"
```

3. Install the required dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment variables using `.env.example` as a reference. Add your email credentials to a local `.env` file.

5. Run the application:

```bash
python -m streamlit run dashboard.py
```

## 🎯 Project Objective

The main objective of AquaTwin is to create a smart digital representation of a fish aquarium that helps monitor environmental conditions, predict potential health risks, and support better aquarium management through simulation and visualization.

## 🔮 Future Enhancements

- Integration with physical IoT sensors.
- Computer vision-based fish behavior monitoring.
- Advanced fish health prediction models.
- Cloud-based aquarium monitoring.

## 👩‍💻 Developed By

**Harshita Kotha**

B.Tech – Artificial Intelligence and Data Science

Vignan's Institute of Information Technology

---

⭐ If you find this project interesting, consider giving it a star!
