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

def send_schedule():
    """Fetch today’s schedule from Flask and send it to the Arduino."""
    try:
        r = requests.get("http://127.0.0.1:5001/todays-schedule", timeout=5)
        r = requests.get(
            "http://127.0.0.1:5001/todays-schedule",
            params={"user_id":6},
            timeout=5
        )
        print("Schedule respnse: ", r.text)
        # 1) Make sure it returned OK
        if r.status_code != 200:
            print(f"! schedule request failed: HTTP {r.status_code}")
            return

        text = r.text.strip()
        # 2) Make sure it's not empty
        if not text:
            print("! schedule response empty")
            return

        # 3) Try parsing JSON, but guard against bad payloads
        try:
            times = r.json()
        except json.JSONDecodeError:
            print("! schedule JSON decode error:", text)
            return

        payload = {"schedule": times}
        line = json.dumps(payload)
        ser.write((line + "\n").encode())
        print("sent to arduino (schedule):", line)

    except requests.RequestException as e:
        print("! failed to fetch/send schedule:", e)

# 1) Give the Arduino a moment to reset & open its serial
time.sleep(2)
# 2) Initial sync
send_time()
send_schedule()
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