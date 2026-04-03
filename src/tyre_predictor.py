import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os

# --- 1. THE MATH MODEL (Cubic Polynomial) ---
def tire_model(lap, a, b, c, d):
    return a * (lap ** 3) + b * (lap ** 2) + c * lap + d

def main():
    os.makedirs('output', exist_ok=True)

    try:
        df = pd.read_csv('data/raw_stint_01.csv')
    except FileNotFoundError:
        print("ERROR: raw_stint_01.csv not found. Run generate_data.py first!")
        return

    # --- 2. STINT DETECTION LOGIC ---
    # If a lap time suddenly jumps by > 10 seconds compared to the previous lap, it's a pit stop.
    df['LapTime_Diff'] = df['LapTime'].diff()
    df['IsPitLap'] = df['LapTime_Diff'] > 10
    df.loc[0, 'IsPitLap'] = False # Lap 1 is never a pit lap

    # Create a Stint ID for every group of laps between pit stops
    df['StintID'] = df['IsPitLap'].cumsum()

    # --- 3. SETUP VISUALIZATION ---
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(12, 6))

    # Plot all actual laps as faint dots first
    ax.plot(df['Lap'], df['LapTime'], 'o', color='#334155', markersize=5, zorder=1)
    
    # Highlight pit laps in red
    pit_laps = df[df['IsPitLap']]
    ax.plot(pit_laps['Lap'], pit_laps['LapTime'], 'x', color='#ef4444', markersize=10, markeredgewidth=2, label='Pit Stops', zorder=3)

    # --- 4. PROCESS EACH STINT INDEPENDENTLY ---
    print("\n" + "="*50)
    print("        RACE STRATEGY BRIEFING v3.0")
    print("="*50)

    for stint_id, stint_df in df.groupby('StintID'):
        
        # If it's not the first stint, drop the pit-in lap (the first row of the group)
        if stint_id > 0:
            stint_df = stint_df.iloc[1:]
        
        # Drop the very first out-lap of the race (Lap 1)
        fit_df = stint_df[stint_df['Lap'] > 1].copy()

        if len(fit_df) < 4: # Need at least 4 laps to fit a cubic curve
            print(f"Stint {int(stint_id)+1}: Not enough data to model.")
            continue

        x_fit = fit_df['Lap']
        y_fit = fit_df['LapTime']

        # Fit the model to THIS specific stint
        try:
            popt, _ = curve_fit(tire_model, x_fit, y_fit)
        except RuntimeError:
            print(f"Stint {int(stint_id)+1}: Curve fit failed.")
            continue

        # Find the optimal lap (lowest point of the fitted curve)
        smooth_laps = np.linspace(min(x_fit), max(x_fit), 100)
        smooth_times = tire_model(smooth_laps, *popt)
        optimal_lap = smooth_laps[np.argmin(smooth_times)]
        optimal_time = smooth_times[np.argmin(smooth_times)]

        # Predict 1 lap into the future
        future_lap = max(x_fit) + 1
        predicted_future = tire_model(future_lap, *popt)

        # Calculate drop-off rate (last 2 laps of stint)
        drop_off = y_fit.iloc[-1] - y_fit.iloc[-2]

        # --- Terminal Report ---
        print(f"\n--- STINT {int(stint_id)+1} ---")
        print(f"Optimal Lap : Lap {int(optimal_lap)} ({optimal_time:.3f}s)")
        print(f"Drop-off    : +{drop_off:.3f}s/lap")
        print(f"If staying out next lap: {predicted_future:.3f}s")
        
        if drop_off > 0.4:
            print("STATUS      : ⚠️  CLIFF DETECTED. SHOULD HAVE PITTED.")
        elif drop_off > 0.2:
            print("STATUS      : 🟡  ENTERING DEGRADATION.")
        else:
            print("STATUS      : 🟢  TIRE IS GOOD.")

        # --- Plotting for this stint ---
        # Plot actual laps of this stint (blue dots)
        ax.plot(x_fit, y_fit, 'o-', color='#60a5fa', linewidth=1.5, markersize=5, zorder=2)
        
        # Plot the smooth model (red dashed line)
        ax.plot(smooth_laps, smooth_times, '--', color='#ef4444', linewidth=2, zorder=2)
        
        # Plot the optimal lap (green star)
        ax.plot(optimal_lap, optimal_time, '*', color='#22c55e', markersize=12, zorder=4)
        
        # Plot the predicted future (yellow X)
        ax.plot(future_lap, predicted_future, 'X', color='#fbbf24', markersize=10, markeredgewidth=2, zorder=4)

    # --- 5. FINAL GRAPH FORMATTING ---
    # Draw vertical lines for pit windows
    for lap in pit_laps['Lap']:
        ax.axvline(x=lap, color='#ef4444', linestyle=':', alpha=0.3)

    ax.set_title('MULTI-STINT TIRE DEGRADATION v3.0', fontsize=16, fontweight='bold', color='#f1f5f9', pad=15)
    ax.set_xlabel('Lap Number', fontsize=12, color='#94a3b8')
    ax.set_ylabel('Lap Time (Seconds)', fontsize=12, color='#94a3b8')
    
    # Custom Legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#60a5fa', markersize=6, label='Actual Laps'),
        Line2D([0], [0], color='#ef4444', linestyle='--', linewidth=2, label='Deg Model'),
        Line2D([0], [0], marker='*', color='w', markerfacecolor='#22c55e', markersize=10, label='Optimal Lap'),
        Line2D([0], [0], marker='X', color='w', markerfacecolor='#fbbf24', markersize=8, label='Predicted Future'),
        Line2D([0], [0], marker='x', color='w', markerfacecolor='#ef4444', markersize=8, label='Pit Stop', linestyle='None')
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=9, facecolor='#1e293b', edgecolor='#334155')
    ax.grid(color='#334155', linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.savefig('output/tire_report.png', dpi=150, facecolor='#0f172a')
    print("\n" + "="*50)
    print("Visual report saved to output/tire_report.png")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()