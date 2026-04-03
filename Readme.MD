# 🏎️ The "MacGyver" Race Engineer Toolkit

**A Python-based tool that takes raw lap time data, fits a mathematical model to it, and outputs a pit-wall-ready visual report predicting exactly when a tire will lose performance.**

---

## ⚠️ The Race Engineering Problem

Low-tier teams rely on the Race Engineer "feeling" when a tire is going to drop off. **This tool replaces guesswork with mathematical certainty**, allowing the RE to box the driver one lap before the cliff, securing positions.

---

## 📁 Project Architecture

This project is structured around the **3 core layers** of race data handling:  
**Storage ➔ Processing ➔ Visualization**

```
Project_1_Tire_Deg/
│
├── data/                   # LAYER 1: Raw Storage
│   ├── raw_stint_01.csv    # Input data (generated or real)
│   └── raw_stint_02.csv    
│
├── src/                    # LAYER 2: Processing Logic
│   ├── generate_data.py    # Script to create synthetic data
│   └── tire_predictor.py   # Main analysis engine
│
├── output/                 # LAYER 3: Visualization
│   ├── tire_report.png     # The final pit-wall graphic
│   └── degradation_stats.txt # Text summary
│
└── README.md               # You are here
```

---

## ⚙️ Technical Specifications

### `src/generate_data.py` (The Simulator)

**Purpose:** Creates a highly realistic synthetic dataset simulating a 15-lap GT3 stint.

**Logic:** Uses NumPy to combine three physical tire phases:

- 🟢 **Green Phase**: Negative exponential decay (tire warming up)
- 🟡 **Linear Phase**: Constant positive slope (rubber shearing)
- 🔴 **The Cliff**: Positive polynomial curve (thermal degradation)
- 🎲 **Noise**: Random Gaussian distribution to simulate human driver error (±0.1s)

---

### `src/tire_predictor.py` (The Engine)

**Dependencies:** `pandas`, `numpy`, `matplotlib.pyplot`, `scipy.optimize.curve_fit`

**Workflow:**

1. **Ingestion** → Loads raw CSV data
2. **Modeling** → Applies a 2nd-degree polynomial curve fit
3. **Prediction** → Estimates lap times for future unstinted laps
4. **Alert Logic** → Triggers a `⚠️ WARNING: TIRE ON CLIFF. BOX BOX BOX.` if degradation spike exceeds **0.4s/lap**
5. **Visualization** → Exports a dark-themed, pit-wall-readable `.png` report

---

## 🧠 The Physics Model (The Math)

We **do not use simple linear regression** because tire degradation is not linear.  
We use a **Second-Order Polynomial Curve** to map the "U" shape of a stint:

```
f(lap) = a(lap²) + b(lap) + c
```

**Where:**
- **`c`** (Baseline) → Represents the intrinsic baseline pace of the car
- **`b`** (Warmup) → Represents the initial tire warmup (a negative number, pulling the curve down at the start)
- **`a`** (Degradation) → Represents the onset of deg (a small positive number, pulling the curve up sharply at the end)

---

## 🚀 Quick Start

```bash
# 1. Generate synthetic tire data
cd src
python generate_data.py

# 2. Run the predictor
python tire_predictor.py

# 3. Check the output
open ../output/tire_report.png
```

---

## 📊 Output Example

The tool generates:
- **Visual Report** (`tire_report.png`) → Dark-themed graph showing actual laps, model fit, and predictions
- **Stats File** (`degradation_stats.txt`) → Text summary with coefficients and pit recommendations

---

## 🎯 Use Cases

- **Amateur Racing Teams** → Data-driven pit strategy without expensive telemetry
- **Sim Racing** → Optimize pit windows in iRacing/ACC
- **Engineering Education** → Teach curve fitting with real-world motorsport context

---

## 📝 License

Open source. Race it, break it, fork it.

---

**Built for the pit wall. Tested under pressure.** 🏁