import socket
import time as t
import numpy as np
import json

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    target_ip = "127.0.0.1" 
    target_port = 5555       

    print("🏎️  CAR SYSTEMS ONLINE...")
    print("📡 Broadcasting telemetry on UDP port 5555...")
    
    base_time = 138.0
    fuel_effect = -0.03
    stint_length = 15

    for lap in range(1, 46):
        lap_in_stint = ((lap - 1) % stint_length) + 1
        total_fuel_burned = (lap - 1) * fuel_effect
        
        current_lap_time = base_time + total_fuel_burned

        if lap_in_stint == 1 and lap != 1:
            current_lap_time += 25.0 
        elif lap_in_stint == 1:
            current_lap_time += 2.5 
        else:
            green = -0.8 * np.exp(-0.8 * (lap_in_stint - 1))
            wear = 0.10 * (lap_in_stint - 1)
            cliff = 0.003 * ((lap_in_stint - 1) ** 2.8)
            current_lap_time += green + wear + cliff

        current_lap_time += np.random.normal(0, 0.08)

        telemetry_packet = json.dumps({
            "lap": lap,
            "laptime": round(current_lap_time, 3),
            "stint": int((lap - 1) // stint_length) + 1
        })

        sock.sendto(telemetry_packet.encode('utf-8'), (target_ip, target_port))
        print(f"Lap {lap:02d} | {current_lap_time:.3f}s | TX Success")

        t.sleep(1)

    print("🏁 RACE FINISHED. TRANSMISSION ENDED.")

if __name__ == "__main__":
    main()