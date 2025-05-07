# EasyPill-Smart Pill Dispenser
## Introduction
We have built a smart pill dispenser that allows users to use a website to manage their medication and to monitor their loves ones who are using the device. It has sensors, motors, a camera, temperature and humidity sensors and buttons, all of which can be controlled and monitored through the website

## Table of Contents
- [Features](#Features)
- [Software Used](#software-used)
- [Setup](#setup)
- [Alerts](#alerts-and-notifactions)

## Features
### Hardware Features
- Camera: Allows carers to monitor the front of the device to check on loved ones
- Motion sensors: Detects when a user gestures to dispense the medicine
- Temperature and humidity sensors: monitors the enviroments and sends alerts if they are  outside a normal range
- Servo: Dispenses the medication
- Button: can be used as an alternative to cause the medication to be dispensed
### Web app Features
- Add and remove medications
- View schedule
- View temperature and humidity sensor values
- View alerts

## Software used
- Front end-HTML, CSS, Python Flask
- Back end-Python,
- Database-Axure,Sqlaclhemy

## Setup
### Hardware Setup
1. Connect all sensors and actuators to raspery pi and arduino
2. Test actuators and sensors to ensure they are working properly
3. Connect to internet of ethernet

### Software
1. Clone this repsitory:'''
'''
2. Install Dependencies:'''
pip install -r requirements.txt
'''
3. Set up enviroment variables
4. Run server:
'''python app.py'''

5. Access web interface at:http://127.0.0.1:5001/

## Alerts and Notifactions
- Humidity and temperature warning
- Missed medication reminder
- Successful medication dispense