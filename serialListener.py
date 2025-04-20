import serial
import requests
import json

ser = serial.Serial('/dev/ttyACM0', 115200)

while True:
    line= ser.readline().decode().strip()
    print("received from arduino: ", line)
    
    try:
        data = json.loads(line)
        print("parsed", data)
        
        response = requests.post("http://127.0.0.1:5001/api/medication-dispensed", json=data, timeout=5)
        print("server response", response.status_code, response.text)
        
    except json.JSONDecodeError:
        print("failed to decode json", line)
        
    except requests.exceptions.RequestException as e:
        print("request failed :(", e)