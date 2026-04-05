import socket
import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from scipy.optimize import curve_fit
from collections import defaultdict

# --- 1. THE MATH MODEL ---
def tire_model(lap, a, b, c, d):
    return a * (lap ** 3) + b * (lap ** 2) + c * lap + d

# --- 2. STATE MANAGEMENT ---
# We use a dictionary to keep data separated by stint automatically
stint_data = defaultdict(lambda: {"laps": [], "times": [], "global_laps": []})

# --- 3. NETWORK SETUP ---
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 5555))
sock.setblocking(False)

# --- 4. VISUALIZATION SETUP ---
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(12, 6))
scatter = ax.scatter([], [], c='#60a5fa', s=40, zorder=2)
line, = ax.plot([], [], '-', color='#334155', alpha=0.5, zorder=1)

ax.set_xlim(0, 46)
ax.set_ylim(130, 170)
ax.set_title('LIVE STRATEGY ASSISTANT', fontsize=16, fontweight='bold', color='#f1f5f9')
ax.set_xlabel('Lap Number', fontsize=12, color='#94a3b8')
ax.set_ylabel('Lap Time (s)', fontsize=12, color='#94a3b8')
ax.grid(color='#334155', linestyle='--', alpha=0.5)

# Add a text box for the live alert
alert_text = ax.text(0.5, 0.95, "", transform=ax.transAxes, fontsize=14,
                     color="#22c55e", ha="center", va="top", fontweight="bold",
                     bbox=dict(boxstyle="round,pad=0.3", facecolor="#0f172a", edgecolor="#22c55e", alpha=0.8))

def update(frame):
    """Runs 10 times a second to check for new telemetry"""
    try:
        data, addr = sock.recvfrom(1024)
        packet = json.loads(data.decode('utf-8'))
        
        lap = packet["lap"]
        laptime = packet["laptime"]
        stint = packet["stint"]
        
        # Store data in the correct stint bucket
        current_stint = stint_data[stint]
        current_stint["laps"].append(lap) # Lap number within the stint
        current_stint["times"].append(laptime)
        current_stint["global_laps"].append(lap) # Absolute race lap

        # --- LIVE TERMINAL LOG ---
        print(f"📡 RX: Lap {lap:02d} | {laptime:.3f}s | Stint {stint}")

        # --- THE BRAIN: STRATEGY LOGIC ---
        # We need at least 3 valid laps (ignoring the out-lap) to calculate a drop-off
        valid_laps = current_stint["times"][1:] # Ignore index 0 (the out-lap)
        
        if len(valid_laps) >= 2:
            # Calculate the raw drop-off between the last two laps
            drop_off = valid_laps[-1] - valid_laps[-2]
            
            if drop_off > 0.4:
                # CLIFF DETECTED
                print("="*50)
                print("🚨 STRATEGY BOT: TIRE CLIFF DETECTED!")
                print(f"🚨 Drop-off rate: +{drop_off:.3f}s/lap")
                print("🚨 ACTION REQUIRED: BOX BOX BOX IMMEDIATELY")
                print("="*50)
                
                # Update the visual alert box
                alert_text.set_text("⚠️ CLIFF DETECTED - BOX NOW ⚠️")
                alert_text.set_color("#ef4444")
                alert_text.get_bbox_patch().set_edgecolor("#ef4444")
                
            elif drop_off > 0.2:
                print("🟡 STRATEGY BOT: Entering high degradation. Monitor closely.")
                alert_text.set_text("🟡 MONITORING DEGRADATION")
                alert_text.set_color("#fbbf24")
                alert_text.get_bbox_patch().set_edgecolor("#fbbf24")
                
            else:
                alert_text.set_text("🟢 TIRES OPTIMAL - PUSH")
                alert_text.set_color("#22c55e")
                alert_text.get_bbox_patch().set_edgecolor("#22c55e")

        # --- UPDATE THE GRAPH ---
        # Flatten all stint data to plot on the global graph
        all_global_laps = []
        all_times = []
        for s in stint_data.values():
            all_global_laps.extend(s["global_laps"])
            all_times.extend(s["times"])
            
        line.set_data(all_global_laps, all_times)
        scatter.set_offsets(np.c_[all_global_laps, all_times])
        
        # Auto-scroll the X axis if we go past 45 laps
        if lap > 40:
            ax.set_xlim(lap - 40, lap + 5)

    except BlockingIOError:
        pass # No data, keep screen alive

    return scatter, line, alert_text

# Start the animation loop
ani = animation.FuncAnimation(fig, update, interval=100, blit=False, cache_frame_data=False)

plt.show()
sock.close()