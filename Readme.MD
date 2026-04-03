The "MacGyver" Race Engineer Toolkit
PythonStatusFocus

A Python-based tool that takes raw lap time data, fits a mathematical model to it, and outputs a pit-wall-ready visual report predicting exactly when a tire will lose performance.

⚠️ The Race Engineering Problem
Low-tier teams rely on the Race Engineer "feeling" when a tire is going to drop off. This tool replaces guesswork with mathematical certainty, allowing the RE to box the driver one lap before the cliff, securing positions.

📁 Project Architecture
This project is structured around the 3 core layers of race data handling: Storage ➔ Processing ➔ Visualization.

Project_1_Tire_Deg/│├── data/                   # LAYER 3: Raw Storage│   ├── raw_stint_01.csv    # Input data (generated or real)│   └── raw_stint_02.csv    │├── src/                    # LAYER 4: Processing Logic│   ├── generate_data.py    # Script to create synthetic data│   └── tire_predictor.py   # Main analysis engine│├── output/                 # LAYER 5: Visualization│   ├── tire_report.png     # The final pit-wall graphic│   └── degradation_stats.txt # Text summary│└── README.md               # You are here
⚙️ Technical Specifications
src/generate_data.py (The Simulator)
Purpose: Creates a highly realistic synthetic dataset simulating a 15-lap GT3 stint.
Logic: Uses NumPy to combine three physical tire phases:
🟢 Green Phase: Negative exponential decay (tire warming up).
🟡 Linear Phase: Constant positive slope (rubber shearing).
🔴 The Cliff: Positive polynomial curve (thermal degradation).
🎲 Noise: Random Gaussian distribution to simulate human driver error (+/- 0.1s).
src/tire_predictor.py (The Engine)
Dependencies: pandas, numpy, matplotlib.pyplot, scipy.optimize.curve_fit
Workflow:
Ingestion: Loads raw CSV data.
Modeling: Applies a 2nd-degree polynomial curve fit.
Prediction: Estimates lap times for future unstinted laps.
Alert Logic: Triggers a WARNING: TIRE ON CLIFF. BOX BOX BOX. if degradation spike exceeds 0.4s/lap.
Visualization: Exports a dark-themed, pit-wall-readable .png report.
🧠 The Physics Model (The Math)
We do not use simple linear regression because tire degradation is not linear. We use a Second-Order Polynomial Curve to map the "U" shape of a stint:

f(lap) = a(lap²) + b(lap) + c

c (Baseline): Represents the intrinsic baseline pace of the car.
b (Warmup): Represents the initial tire warmup (a negative number, pulling the curve down at the start).
a (Degradation): Represents the onset of deg (a small positive number, pulling the curve up sharply at the end).
