import socket
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import json

# --- GLOBAL STATE ---
# This list acts as our "live database" in memory
live_laps = []
live_times = []

# --- NETWORK SETUP ---
# Setup the "Radio Receiver"
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 5555))
sock.setblocking(False) # Don't freeze the screen waiting for data

# --- VISUALIZATION SETUP ---
plt.style.use('dark_background')
fig, ax = plt.subplots(figsize=(10, 5))
line, = ax.plot([], [], 'o-', color='#60a5fa', markersize=5)
ax.set_xlim(0, 46)
ax.set_ylim(130, 170) # Fixed Y-axis so it doesn't jump around
ax.set_title('LIVE PIT WALL TELEMETRY', fontsize=16, fontweight='bold', color='#f1f5f9')
ax.set_xlabel('Lap Number', fontsize=12, color='#94a3b8')
ax.set_ylabel('Lap Time (s)', fontsize=12, color='#94a3b8')
ax.grid(color='#334155', linestyle='--', alpha=0.5)

def update(frame):
    """This function runs every 100 milliseconds to check for new data"""
    try:
        # Try to read any incoming UDP packets
        data, addr = sock.recvfrom(1024)
        packet = json.loads(data.decode('utf-8'))
        
        # Update our live database
        live_laps.append(packet["lap"])
        live_times.append(packet["laptime"])
        
        # Update the graph
        line.set_data(live_laps, live_times)
        
        # Print to terminal like a real pit wall
        print(f"📡 RX: Lap {packet['lap']:02d} | {packet['laptime']:.3f}s")

    except BlockingIOError:
        # No data arrived in the last 100ms. Do nothing, just keep screen alive.
        pass

    return line,

# The animation loop checks for data 10 times a second (interval=100ms)
ani = animation.FuncAnimation(fig, update, interval=100, blit=True, cache_frame_data=False)

plt.show()

# Clean up the socket when you close the window
sock.close()