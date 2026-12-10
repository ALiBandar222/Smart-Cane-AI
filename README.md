# Smart Cane with AI-Based Detection

An AI-powered assistive smart cane designed to help visually impaired individuals detect obstacles and navigate more safely through real-time object detection, LiDAR distance measurement, and audio feedback.

## Project Overview

Developed as a senior project at the Lebanese International University, the Smart Cane integrates computer vision, sensor technology, and audio guidance into a physical assistive device.

The system uses a Raspberry Pi 4 Model B as its central processing unit, combining a Raspberry Pi camera, a custom-trained YOLOv8 Nano model, and a TF-Luna LiDAR sensor to detect environmental obstacles and provide real-time feedback.

## Project Gallery

### Complete Smart Cane

![Smart Cane](images/CANE-OverAll.jpeg)

### Hardware Components

![Smart Cane Hardware](images/CANE-Inside.jpeg)

![Smart Cane Components](images/CANE.jpeg)

### Raspberry Pi Setup

![Raspberry Pi](images/RB.jpeg)

## Key Features

- Real-time object detection using YOLOv8 Nano.
- Recognition of seven environmental object classes.
- Real-time obstacle distance measurement using TF-Luna LiDAR.
- Object direction identification: left, ahead, and right.
- Voice guidance through earphones using text-to-speech.
- Proximity alerts using a piezo buzzer.
- Live camera feed with detection visualization.
- Multithreading for sensor reading and system operations.

## Object Detection Classes

The custom-trained model recognizes seven classes:

- Doors
- Walls
- People
- Stairs
- Holes
- Bumps
- Windows

## Hardware Components

| Component                    | Purpose                    |
| ---------------------------- | -------------------------- |
| Raspberry Pi 4 Model B       | Main processing unit       |
| Raspberry Pi Camera Module 2 | Captures real-time images  |
| TF-Luna LiDAR                | Measures obstacle distance |
| Piezo Buzzer                 | Provides proximity alerts  |
| Earphones                    | Delivers voice guidance    |
| Battery Pack                 | Supplies portable power    |

## Software & Technologies

- Python 3.11.2
- YOLOv8 Nano
- OpenCV
- Picamera2
- pySerial
- pyttsx3
- RPi.GPIO
- Tkinter
- Pillow
- Python Threading

## AI Model Training

The object detection model was trained using a custom dataset of more than 1,500 annotated images from Roboflow.

| Parameter              | Configuration         |
| ---------------------- | --------------------- |
| Model                  | YOLOv8 Nano           |
| Dataset                | Roboflow              |
| Training Platform      | Google Colab Pro      |
| GPU                    | NVIDIA T4             |
| Epochs                 | 100                   |
| Batch Size             | 16                    |
| Learning Rate          | 0.001                 |
| Validation Performance | Approximately 70% mAP |

## System Workflow

1. The Raspberry Pi Camera captures live video frames.
2. YOLOv8 analyzes the frames and identifies environmental objects.
3. The system determines the relative direction of detected objects.
4. TF-Luna LiDAR continuously measures obstacle distance.
5. When an obstacle is within the configured critical distance, the buzzer is activated.
6. Voice guidance is generated through pyttsx3 and delivered via earphones.

## Project Structure

```text
Smart-Cane-AI/
│
├── main.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── docs/
│   ├── Smart-Cane-Project-Report.pdf
│   └── Smart-Cane-Storyboard.pdf
│
├── images/
│   ├── CANE-Inside.jpeg
│   ├── CANE-OverAll.jpeg
│   ├── CANE.jpeg
│   └── RB.jpeg
│
└── models/
    └── README.md

## Authors

**Ali Bandar**
**Mostafa Khreiss**

Lebanese International University (LIU)
Senior Project – Computer Science
```
