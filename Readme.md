# Driver Alert and Road Safety System
 
## Problem Statement
 
Driver fatigue and unawareness of accident-prone road stretches are major contributors to road accidents. Most existing driver-monitoring solutions depend on costly sensors or dedicated hardware, making them impractical for widespread use. This project tackles the problem with a lightweight, camera-based system that detects driver drowsiness through facial landmark analysis and warns drivers in advance when they approach known accident-prone zones, enabling safer and more informed driving decisions.

**Demo video:** [Click Here](https://youtu.be/Sw6G03-Utaw)

YouTube URL: https://youtu.be/Sw6G03-Utaw
## Features
 
* Real-time driver drowsiness detection
* Eye closure detection using Eye Aspect Ratio (EAR)
* Yawning detection using Mouth Aspect Ratio (MAR)
* GPS-based accident-prone zone warnings
* Real-time audio alerts on risk detection
* Client–server design: mobile app for capture/interface, backend for processing
* No specialized hardware required — works with a standard camera and GPS
## System Workflow


                          +------------------------------+
                          |        MOBILE APP            |
                          |------------------------------|
                          |  Camera Feed   |  GPS Module |
                          +--------+-------+------+------+
                                   |              |
                        Video Frames          Coordinates
                                   |              |
                                   v              v
       +----------------------------------------------------------------+
       |                        BACKEND                                 |
       |  ------------------------------------------------------------  |
       |  +----------------------+     +----------------------------+   |
       |  | MediaPipe Face Mesh  |     |   Accident Zone Checker    |   |
       |  | (468 landmarks)      |     |   (Haversine Formula)      |   |
       |  +----------+-----------+     +-------------+--------------+
       |             |                               |                  |
       |             v                               v                  |
       |  +----------------------+     +-----------------------------+  |
       |  |   EAR / MAR Engine   |     |  Zone Distance <= 150 m ?   |  |
       |  |  (Eye + Mouth ratio) |     |   -> WARNING_AHEAD          |  |
       |  +----------+-----------+     +-------------+---------------+
       |             |                               |                  |
       |             v                               v                  |
       |        DROWSY / ALERT                 ZONE WARNING             |
       |             |                               |                  |
       |             +---------------+---------------+                  |
       |                             |                                  |
       |                             v                                  |
       |                +-----------------------------+                 |
       |                |   RISK DECISION ENGINE      |                 |
       |                |  Risk = Drowsy OR Zone_Warn |                 |
       |                +---------------+-------------+                 |
       +-------------------------------|--------------------------------+
                                       |
                                       v
                          +----------------------------+
                          |      ALERT GENERATOR       |
                          |  Audio Alarm (real-time)   |
                          +----------------------------+

                          
1. The mobile application captures live video of the driver's face.
2. MediaPipe Face Mesh detects 468 facial landmark points per frame.
3. Eye and mouth landmark coordinates are extracted from the mesh.
4. EAR and MAR are computed to detect sustained eye closure and yawning.
5. The device's current GPS location is retrieved.
6. The current location is checked against a set of predefined accident-prone zones using the Haversine formula.
7. If drowsiness or an accident-prone zone is detected, the system triggers a real-time audio alert.
## Technologies Used
 
**Language**

* Python

   
**Computer Vision / ML**

* MediaPipe (Face Mesh)
* OpenCV

  
**Core Concepts**

* Facial landmark detection
* Eye Aspect Ratio (EAR)
* Mouth Aspect Ratio (MAR)
* Haversine distance calculation
* GPS-based geofencing


**Architecture**

* Client–server model (mobile app + backend processing)

  
## License
 
This project is developed for academic & educational purposes.
