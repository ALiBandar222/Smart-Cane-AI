import time
import threading
import serial
import cv2
from ultralytics import YOLO
from picamera2 import Picamera2
import pyttsx3
import RPi.GPIO as GPIO
import tkinter as tk
from PIL import Image, ImageTk
import atexit
import signal
import sys

# ----- Configuration -----
BUZZER_PIN = 17
UART_PORT = "/dev/serial0"
YOLO_MODEL_PATH = "/home/pi/Desktop/content/runs/detect/train9/weights/best.pt"
CONFIDENCE_THRESHOLD = 0.34
TARGET_CLASSES = ['door', 'walls', 'person', 'stairs', 'hole', 'bump', 'window']
DISTANCE_THRESHOLD_CM = 40
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
SPEECH_DELAY = 2.0
# --------------------------

# GPIO Setup
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)
GPIO.output(BUZZER_PIN, GPIO.LOW)

def clean_exit(*args):
    print("Cleaning up GPIO and exiting...")
    GPIO.output(BUZZER_PIN, GPIO.LOW)
    GPIO.cleanup()
    sys.exit(0)

atexit.register(clean_exit)
signal.signal(signal.SIGINT, clean_exit)
signal.signal(signal.SIGTERM, clean_exit)

# Text-to-Speech Setup
engine = pyttsx3.init()
engine.setProperty('rate', 150)
speech_lock = threading.Lock()
last_spoken_time = 0

def speak(text):
    global last_spoken_time
    def run():
        global last_spoken_time
        with speech_lock:
            engine.say(text)
            engine.runAndWait()
            time.sleep(SPEECH_DELAY)
            last_spoken_time = time.time()
    threading.Thread(target=run, daemon=True).start()

# Startup melody
def play_startup_melody():
    pattern = [0.2, 0.2, 0.5, 0.2, 1.0]
    pause = 0.15
    for duration in pattern:
        GPIO.output(BUZZER_PIN, GPIO.HIGH)
        time.sleep(duration)
        GPIO.output(BUZZER_PIN, GPIO.LOW)
        time.sleep(pause)

# Guidance at startup
def give_startup_guidance():
    guidance = "Smart cane is now ready. Please hold it in front of you and wait for guidance."
    speak(guidance)

# Shared distance variable
distance_cm = 9999
distance_lock = threading.Lock()

def tf_luna_reader():
    global distance_cm
    try:
        ser = serial.Serial(UART_PORT, 115200, timeout=1)
    except Exception as e:
        print(f"TF-Luna Serial error: {e}")
        return
    while True:
        if ser.in_waiting >= 9:
            data = ser.read(9)
            if data[0] == 0x59 and data[1] == 0x59:
                dist = data[2] + data[3]*256
                with distance_lock:
                    distance_cm = dist
        else:
            time.sleep(0.01)

# Load YOLO model
model_main = YOLO(YOLO_MODEL_PATH)

# Initialize PiCamera
picam2 = Picamera2()
video_config = picam2.create_video_configuration(main={"format": "RGB888", "size": (FRAME_WIDTH, FRAME_HEIGHT)})
picam2.configure(video_config)

# Startup alert
play_startup_melody()
give_startup_guidance()

picam2.start()

# Tkinter GUI
root = tk.Tk()
root.title("Smart Cane: Live Camera Feed and Detection")

video_label = tk.Label(root)
video_label.pack()

alert_var = tk.StringVar()
alert_label = tk.Label(root, textvariable=alert_var, font=("Arial", 14), fg="red")
alert_label.pack()

def get_direction(x_center):
    if x_center < FRAME_WIDTH / 3:
        return "on the left"
    elif x_center < 2 * FRAME_WIDTH / 3:
        return "ahead"
    else:
        return "on the right"

# Buzzer alert
buzzer_on = False
buzzer_lock = threading.Lock()

def buzzer_alert(duration=3):
    global buzzer_on
    with buzzer_lock:
        if buzzer_on:
            return
        buzzer_on = True
        GPIO.output(BUZZER_PIN, GPIO.HIGH)
    time.sleep(duration)
    GPIO.output(BUZZER_PIN, GPIO.LOW)
    with buzzer_lock:
        buzzer_on = False

# Intelligent guidance
def get_guidance(label, direction):
    if label == "door":
        return f"{label} {direction}, go forward"
    elif label == "walls":
        if direction == "on the left":
            return "wall on the left, move slightly right"
        elif direction == "on the right":
            return "wall on the right, move slightly left"
        else:
            return "wall ahead, stop"
    elif label == "hole":
        return "hole ahead, stop and check your path"
    elif label == "bump":
        return "speed bump ahead, step carefully"
    elif label == "person":
        return f"person {direction}, be cautious"
    elif label == "stairs":
        return f"stairs {direction}, prepare to move carefully"
    elif label == "window":
        return f"window {direction}, avoid moving close"
    else:
        return f"{label} detected {direction}"

last_spoken = ""

def update_frame():
    global last_spoken

    frame = picam2.capture_array()
    results_main = model_main(frame)[0]
    detected_objects = []

    with distance_lock:
        dist_cm = distance_cm

    for box in results_main.boxes:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        label = model_main.names[cls_id]
        if conf > CONFIDENCE_THRESHOLD and label in TARGET_CLASSES:
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            x_center = (x1 + x2) // 2
            direction = get_direction(x_center)
            detected_objects.append((conf, x1, y1, x2, y2, label, direction))

    if detected_objects:
        best_detection = max(detected_objects, key=lambda x: x[0])
        conf, x1, y1, x2, y2, label, direction = best_detection
    else:
        best_detection = None

    if dist_cm < DISTANCE_THRESHOLD_CM:
        if not buzzer_on:
            threading.Thread(target=buzzer_alert, daemon=True).start()

    if best_detection:
        conf, x1, y1, x2, y2, label, direction = best_detection
        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

        message = get_guidance(label, direction)
        if message != last_spoken:
            last_spoken = message
            alert_var.set(message)
            current_time = time.time()
            if current_time - last_spoken_time > SPEECH_DELAY:
                speak(message)
    else:
        alert_var.set("No confident obstacles detected")

    # Show distance
    alert_var.set(f"Distance: {dist_cm} cm")

    # Convert frame
    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(img)
    imgtk = ImageTk.PhotoImage(image=img)
    video_label.imgtk = imgtk
    video_label.configure(image=imgtk)

    root.after(30, update_frame)

# Start threads
threading.Thread(target=tf_luna_reader, daemon=True).start()
root.after(0, update_frame)
root.mainloop()