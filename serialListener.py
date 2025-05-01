import serial
import requests
import json
import time

ser = serial.Serial('/dev/ttyACM0', 115200)

def send_time():
    """Send the current Pi clock as JSON to the Arduino."""
    now = time.localtime()
    payload = {
        "sync_time": {
            "year":   now.tm_year,
            "month":  now.tm_mon,
            "day":    now.tm_mday,
            "hour":   now.tm_hour,
            "minute": now.tm_min,
            "second": now.tm_sec
        }
    }
    line = json.dumps(payload)
    ser.write((line + "\n").encode())
    print("sent to arduino:", line)

# 1) Give the Arduino a moment to reset & open its serial
time.sleep(2)
# 2) Initial sync
send_time()
last_sync = time.time()

while True:
	# 3) Periodically re-sync (here, every hour)
    if time.time() - last_sync >= 3600:
        send_time()
        last_sync = time.time()

    # 4) Read any incoming JSON from the Arduino
    line = ser.readline().decode().strip()
    if not line:
        continue

    print("received from arduino: ", line)
    
    try:
        data = json.loads(line)
        print("parsed", data)
        
        response = requests.post("http://127.0.0.1:5001/api/device-data", json=data, timeout=5)
        print("server response", response.status_code, response.text)
        
    except json.JSONDecodeError:
        print("failed to decode json", line)
        
    except requests.exceptions.RequestException as e:
        print("request failed :(", e)