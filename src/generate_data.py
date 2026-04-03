import pandas as pd
import numpy as np
import os

def main():
    os.makedirs('data', exist_ok=True)
    print("Generating v3 Multi-Stint Race Data...")

    stint_length = 15
    total_laps = 45
    base_time = 138.0
    fuel_effect_per_lap = -0.03 # Car loses 3kg of fuel per lap -> gets 0.03s faster per lap
    
    laps = np.arange(1, total_laps + 1)
    lap_times = []

    for lap in laps:
        # How many laps into the CURRENT stint are we? (1 to 15)
        lap_in_stint = ((lap - 1) % stint_length) + 1
        
        # How much fuel have we burned since the start of the race?
        total_fuel_burned = (lap - 1) * fuel_effect_per_lap
        
        # BASE TIME: Gets faster as fuel burns off
        time = base_time + total_fuel_burned 

        # --- PIT STOP LOGIC ---
        if lap_in_stint == 1 and lap != 1:
            # This is a PIT IN / PIT OUT lap (driving through the lane, losing 25s)
            time += 25.0 
        elif lap_in_stint == 1:
            # This is the very first out-lap of the race (cold tires)
            time += 2.5
        else:
            # --- TIRE DEGRADATION (Resets every stint!) ---
            green_phase = -0.8 * np.exp(-0.8 * (lap_in_stint - 1))
            linear_wear = 0.10 * (lap_in_stint - 1)
            cliff = 0.003 * ((lap_in_stint - 1) ** 2.8)
            time += green_phase + linear_wear + cliff

        # Driver noise
        time += np.random.normal(0, 0.08)
        lap_times.append(round(time, 3))

    df = pd.DataFrame({'Lap': laps, 'LapTime': lap_times})
    filepath = 'data/raw_stint_01.csv'
    df.to_csv(filepath, index=False)
    
    print(f"Success! 45-lap race saved to {filepath}")
    print("Notice how each stint is slightly faster overall because the car is lighter!")

if __name__ == "__main__":
    main()