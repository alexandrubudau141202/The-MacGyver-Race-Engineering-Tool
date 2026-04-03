TIRE DEGRADATION PREDICTOR
The "MacGyver" Race Engineer Toolkit — Build Specification
Author: Alexandru Budau
Version: 1.0
Focus: Layer 3 (Storage) ➔ Layer 4 (Processing) ➔ Layer 5 (Visualization)

1. PROJECT OBJECTIVE
To build a Python-based tool that takes raw lap time data from a tire stint, fits a mathematical model to it, accurately identifies the three phases of tire degradation (Green, Linear, Cliff), and outputs a pit-wall-ready visual report predicting when the tire will lose performance.

The Race Engineering Problem:
Low-tier teams rely on the Race Engineer "feeling" when a tire is going to drop off. This tool replaces guesswork with mathematical certainty, allowing the RE to box the driver one lap before the cliff, securing positions.

2. PROJECT ARCHITECTURE
The project will follow a clean, modular directory structure. Keep all files inside a master folder named Project_1_Tire_Deg.

text

Project_1_Tire_Deg/
│
├── data/                   # LAYER 3: Raw Storage
│   ├── raw_stint_01.csv    # Input data (generated or real)
│   └── raw_stint_02.csv    
│
├── src/                    # LAYER 4: Processing Logic
│   ├── generate_data.py    # Script to create synthetic data
│   └── tire_predictor.py   # Main analysis engine
│
├── output/                 # LAYER 5: Visualization
│   ├── tire_report.png     # The final pit-wall graphic
│   └── degradation_stats.txt # Text summary
│
└── README.md               # Project documentation
3. FILE SPECIFICATIONS
src/generate_data.py (The Simulator)
Purpose: To create a highly realistic synthetic dataset so we don't need a real car to test the code. It simulates a 15-lap GT3 stint.
Inputs: None.
Outputs: data/raw_stint_01.csv (Columns: Lap, LapTime).
Logic: Uses NumPy to combine three mathematical curves:
Green Phase: Negative exponential decay (tire warming up).
Linear Phase: Constant positive slope (rubber shearing).
The Cliff: Positive polynomial curve (thermal degradation).
Noise: Random Gaussian distribution to simulate human driver error (+/- 0.1s).
src/tire_predictor.py (The Engine)
Purpose: To ingest raw data, process it, and output the strategic report.
Inputs: data/raw_stint_01.csv
Outputs: Terminal text report + output/tire_report.png
Dependencies: pandas, numpy, matplotlib.pyplot, scipy.optimize.curve_fit
Logic Steps:
Ingestion: Load CSV into a Pandas DataFrame.
Modeling: Define a 2nd-degree polynomial function (
y=ax 
2
 +bx+c
) to represent the U-shape of the stint.
Fitting: Use scipy.optimize.curve_fit to find the exact 
a
, 
b
, and 
c
 variables that perfectly match the data.
Prediction: Pass future lap numbers (e.g., Lap 16, 17) into the fitted model to predict future times.
Alert Logic: Calculate the lap-to-lap delta at the end of the stint. If delta > 0.4s, trigger a "BOX BOX BOX" warning.
Visualization: Plot actual laps (dots/lines), the smooth math model (dashed line), and future predictions (X marks) on a dark-themed Matplotlib graph.
4. THE PHYSICS MODEL (THE MATH)
We do not use simple linear regression because tire degradation is not linear.

We use a Second-Order Polynomial Curve:
f(lap) = a(lap²) + b(lap) + c

c represents the baseline car performance.
b represents the initial tire warmup (will be a negative number, pulling the curve down at the start).
a represents the onset of degradation (will be a small positive number, pulling the curve up sharply at the end).
By adjusting these three variables, the algorithm perfectly maps the "U" shape of a tire stint.

