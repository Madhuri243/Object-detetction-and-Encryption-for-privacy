''''import tkinter as tk
import cv2
from PIL import Image, ImageTk
import tkinter.messagebox as mbox
import numpy as np
from tensorflow.lite.python.interpreter import Interpreter

import os
import encrypt_decrypt

# Global variables
captured_image = None
video_stopped = False
output_directory = "captured_images"

# Create directory if it doesn't exist
os.makedirs(output_directory, exist_ok=True)

# Load TensorFlow Lite model and allocate tensors.
interpreter = Interpreter(model_path="efficientdet_lite0.tflite")
interpreter.allocate_tensors()

# Get input and output tensors.
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Set up GUI
root = tk.Tk()
root.title("Webcam Object Detection")

# Create a label for the video feed
label = tk.Label(root)
label.pack(padx=10, pady=10)

# Open webcam
cap = cv2.VideoCapture(0)

def detect_objects(frame):
    # Preprocess the frame for object detection
    input_shape = input_details[0]['shape']
    resized_frame = cv2.resize(frame, (input_shape[1], input_shape[2]))
    input_data = np.expand_dims(resized_frame, axis=0)

    # Convert input data to UINT8
    input_data = np.uint8(input_data)

    # Set input tensor
    interpreter.set_tensor(input_details[0]['index'], input_data)

    # Run inference
    interpreter.invoke()

    # Get output
    boxes = interpreter.get_tensor(output_details[0]['index'])
    classes = interpreter.get_tensor(output_details[1]['index'])
    scores = interpreter.get_tensor(output_details[2]['index'])
    num_detections = int(interpreter.get_tensor(output_details[3]['index']))

    # Draw detected objects on frame
    for i in range(num_detections):
        if scores[0][i] > 0.5:  # Confidence threshold
            ymin, xmin, ymax, xmax = boxes[0][i]
            xmin = int(xmin * frame.shape[1])
            xmax = int(xmax * frame.shape[1])
            ymin = int(ymin * frame.shape[0])
            ymax = int(ymax * frame.shape[0])
            cv2.rectangle(frame, (xmin, ymin), (xmax, ymax), (0, 255, 0), 2)

    return frame

def update_video():
    global video_stopped, captured_image

    if not video_stopped:
        ret, frame = cap.read()
        if ret:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)  # Convert to RGB
            frame = detect_objects(frame)  # Detect objects
            frame = Image.fromarray(frame)
            frame = ImageTk.PhotoImage(frame)
            label.configure(image=frame)
            label.image = frame
            label.after(10, update_video)
    elif captured_image is not None:
        label.configure(image=captured_image)
        label.image = captured_image

def capture_image():
    global video_stopped, captured_image
    ret, frame = cap.read()
    if ret:
        # Draw detected objects on the frame
        frame_with_boxes = detect_objects(frame)

        # Convert the frame with boxes to RGB and create an Image object
        captured_image = cv2.cvtColor(frame_with_boxes, cv2.COLOR_BGR2RGB)
        captured_image = Image.fromarray(captured_image)

        # Save the image to a file
        captured_image.save(os.path.join(output_directory, "captured_image.png"))

        # Convert the captured image to ImageTk format for display
        captured_image = ImageTk.PhotoImage(captured_image)
        video_stopped = True

def restart_video():
    global video_stopped, captured_image
    video_stopped = False
    captured_image = None
    update_video()

def stop_program():
    # Release the webcam and close the OpenCV window
    cap.release()
    cv2.destroyAllWindows()
    root.destroy()

# WORKS -- encrypts the entire image
def encrypt_image():
    global video_stopped, encrypted_image
    # Encrypt the captured image
    encrypt_decrypt.encrypt_image(os.path.join(output_directory, "captured_image.png"))
    
    # Load the encrypted image
    encrypted_image = Image.open(os.path.join(output_directory, "captured_encrypted.png"))
    encrypted_image = ImageTk.PhotoImage(encrypted_image)
    
    # Display the encrypted image on the screen
    label.configure(image=encrypted_image)
    label.image = encrypted_image
    mbox.showinfo("Encryption", "Image encrypted successfully.")

def decrypt_image():
    global captured_image
    encrypt_decrypt.decrypt_image(os.path.join(output_directory, "captured_encrypted.png"))
    
    # Load the decrypted image
    decrypted_image = Image.open(os.path.join(output_directory, "captured_decrypted.png"))
    decrypted_image = ImageTk.PhotoImage(decrypted_image)
    
    # Display the decrypted image on the screen
    label.configure(image=decrypted_image)
    label.image = decrypted_image
    mbox.showinfo("Decryption", "Image decrypted successfully.")

# Button to capture image
capture_button = tk.Button(root, text="Capture Image", command=capture_image, bg="blue", fg="white")
capture_button.pack(side=tk.LEFT, padx=10, pady=10)

# Button to restart video feed
restart_button = tk.Button(root, text="Restart Video", command=restart_video, bg="green", fg="white")
restart_button.pack(side=tk.LEFT, padx=10, pady=10)

# Button to stop the program
stop_button = tk.Button(root, text="Stop Program", command=stop_program, bg="red", fg="white")
stop_button.pack(side=tk.RIGHT, padx=10, pady=10)

# Button to encrypt image
encrypt_button = tk.Button(root, text="Encrypt Image", command=encrypt_image, bg="orange", fg="white")
encrypt_button.pack(side=tk.TOP, padx=10, pady=10)

# Button to decrypt image
decrypt_button = tk.Button(root, text="Decrypt Image", command=decrypt_image, bg="purple", fg="white")
decrypt_button.pack(side=tk.TOP, padx=10, pady=10)

# Start video update process
update_video()

root.mainloop()'''
'''
import tkinter as tk
import cv2
from PIL import Image, ImageTk
import numpy as np
from ultralytics import YOLO
import os
import encrypt_decrypt
import tkinter.messagebox as mbox
import time

# Global variables
output_directory = "captured_images"
person_detected = False
image_counter = 0
last_detected_box = None  # Track last detected person's bounding box
motion_threshold = 50  # Minimum movement in pixels to capture a new image

# Create directory if it doesn't exist
os.makedirs(output_directory, exist_ok=True)

# Load YOLOv8 model
model = YOLO("yolov8n.pt")  # Use YOLOv8 Nano for speed

# Set up GUI
root = tk.Tk()
root.title("Webcam Object Detection")

# Create a label for video feed
label = tk.Label(root)
label.pack(padx=10, pady=10)

# Open webcam
cap = cv2.VideoCapture(0)

def detect_objects(frame):
    """ Detect objects in the frame using YOLOv8 and check for persons. """
    global person_detected, last_detected_box

    # Run YOLOv8 inference
    results = model(frame)

    person_detected = False  # Reset flag
    new_detected_box = None  # Track new detected person

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0].item())  # Get class ID
            confidence = float(box.conf[0].item())  # Get confidence score
            if confidence > 0.5:  # Confidence threshold
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

                # Draw bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                # If detected object is a person (COCO class ID 0)
                if class_id == 0:
                    person_detected = True
                    new_detected_box = (x1, y1, x2, y2)

    # Check if the detected person is significantly different from the last detected one
    if new_detected_box and should_capture_new_person(new_detected_box):
        last_detected_box = new_detected_box  # Update last detected box
        capture_and_encrypt_image(frame)  # Capture only if a new person or movement detected

    return frame

def should_capture_new_person(new_box):
    """ Check if the new detected person is significantly different from the last detected one. """
    global last_detected_box, motion_threshold

    if last_detected_box is None:
        return True  # No previous detection, capture the first person

    # Compute movement difference
    (x1_old, y1_old, x2_old, y2_old) = last_detected_box
    (x1_new, y1_new, x2_new, y2_new) = new_box

    movement_x = abs(x1_old - x1_new) + abs(x2_old - x2_new)
    movement_y = abs(y1_old - y1_new) + abs(y2_old - y2_new)

    # Capture only if movement is significant
    return movement_x > motion_threshold or movement_y > motion_threshold

def update_video():
    """ Continuously update the video feed without freezing the camera. """
    ret, frame = cap.read()
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = detect_objects(frame)

        frame = Image.fromarray(frame)
        frame = ImageTk.PhotoImage(frame)
        label.configure(image=frame)
        label.image = frame
        label.after(10, update_video)  # Keep updating the video

def capture_and_encrypt_image(frame):
    """ Captures, encrypts, and saves images with unique filenames. """
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    img_name = f"captured_{timestamp}.png"
    enc_name = f"encrypted_{timestamp}.bin"  # Save encrypted file as .bin

    img_path = os.path.join(output_directory, img_name)
    enc_path = os.path.join("encrypted_images", enc_name)

    # Save the captured image
    captured_image = Image.fromarray(frame)
    captured_image.save(img_path)
    print(f"✅ Image Captured: {img_path}")

    # Encrypt the image
    encrypt_decrypt.encrypt_image(img_path)

    # Check if encrypted file exists
    print(f"🔄 Checking if encrypted file exists: {enc_path}")
    print(f"📂 Directory content: {os.listdir('encrypted_images')}")

    if not os.path.exists(enc_path):
        mbox.showerror("Encryption Error", f"❌ ERROR: Failed to save encrypted file: {enc_path}")
        return

    print(f"🔒 Encrypted File Saved: {enc_path}")

def decrypt_latest_image():
    """ Finds the latest encrypted image and decrypts it. """
    enc_files = [f for f in os.listdir("encrypted_images") if f.startswith("encrypted_") and f.endswith(".bin")]

    if not enc_files:
        mbox.showwarning("Decryption", "No encrypted images found.")
        return

    # Get the latest encrypted image
    latest_enc_file = sorted(enc_files)[-1]
    enc_path = os.path.join("encrypted_images", latest_enc_file)

    # Generate decrypted image path
    timestamp = latest_enc_file.split("_")[1].split(".")[0]
    dec_name = f"decrypted_{timestamp}.png"
    dec_path = os.path.join("decrypted_images", dec_name)

    # Decrypt and save decrypted image
    encrypt_decrypt.decrypt_image(enc_path)

    # Check if decrypted file exists
    print(f"🔄 Checking if decrypted image exists: {dec_path}")
    print(f"📂 Directory content: {os.listdir('decrypted_images')}")

    if not os.path.exists(dec_path):
        #mbox.showerror("Decryption Error", f"❌ ERROR: Failed to save decrypted image: {dec_path}")
        return

    decrypted_image = Image.open(dec_path)
    decrypted_image_tk = ImageTk.PhotoImage(decrypted_image)
    label.configure(image=decrypted_image_tk)
    label.image = decrypted_image_tk
    print(f"🔓 Decrypted Image Saved: {dec_path}")

# UI Buttons
stop_button = tk.Button(root, text="Stop Program", command=root.destroy, bg="red", fg="white")
stop_button.pack(side=tk.RIGHT, padx=10, pady=10)

decrypt_button = tk.Button(root, text="Decrypt Latest Image", command=decrypt_latest_image, bg="purple", fg="white")
decrypt_button.pack(side=tk.TOP, padx=10, pady=10)

# Start video processing
update_video()

root.mainloop()'''
import tkinter as tk
import cv2
from PIL import Image, ImageTk
import numpy as np
from ultralytics import YOLO
import os
import encrypt_decrypt
import tkinter.messagebox as mbox
import time

# Global variables
output_directory = "captured_images"
person_detected = False
image_counter = 0
last_detected_box = None  # Track last detected person's bounding box
motion_threshold = 50  # Minimum movement in pixels to capture a new image
os.makedirs(output_directory, exist_ok=True)
model = YOLO("yolov8n.pt") 

root = tk.Tk()
root.title("Webcam Object Detection")

label = tk.Label(root)
label.pack(padx=10, pady=10)

cap = cv2.VideoCapture(0)
def detect_objects(frame):

    global person_detected, last_detected_box

    results = model(frame)

    person_detected = False  # Reset flag
    new_detected_box = None  # Track new detected person

    for result in results:
        for box in result.boxes:
            class_id = int(box.cls[0].item())  # Get class ID
            confidence = float(box.conf[0].item())  # Get confidence score
            if confidence > 0.5:  # Confidence threshold
                x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                # If detected object is a person (COCO class ID 0)
                if class_id == 0:
                    person_detected = True
                    new_detected_box = (x1, y1, x2, y2)
    if new_detected_box and should_capture_new_person(new_detected_box):
        last_detected_box = new_detected_box  # Update last detected box
        capture_and_encrypt_image(frame)  # Capture only if a new person or movement detected

    return frame

def should_capture_new_person(new_box):
    global last_detected_box, motion_threshold

    if last_detected_box is None:
        return True  # No previous detection, capture the first person
    (x1_old, y1_old, x2_old, y2_old) = last_detected_box
    (x1_new, y1_new, x2_new, y2_new) = new_box

    movement_x = abs(x1_old - x1_new) + abs(x2_old - x2_new)
    movement_y = abs(y1_old - y1_new) + abs(y2_old - y2_new)

    return movement_x > motion_threshold or movement_y > motion_threshold
def update_video():
    ret, frame = cap.read()
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = detect_objects(frame)
        frame = Image.fromarray(frame)
        frame = ImageTk.PhotoImage(frame)
        label.configure(image=frame)
        label.image = frame
        label.after(10, update_video)  # Keep updating the video

def capture_and_encrypt_image(frame):
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    img_name = f"captured_{timestamp}.png"
    enc_name = f"encrypted_{timestamp}.bin"  # Save encrypted file as .bin

    img_path = os.path.join(output_directory, img_name)
    enc_path = os.path.join("encrypted_images", enc_name)

    # Save the captured image
    captured_image = Image.fromarray(frame)
    captured_image.save(img_path)
    print(f"✅ Image Captured: {img_path}")

    encrypt_decrypt.encrypt_image(img_path)
    print(f"🔄 Checking if encrypted file exists: {enc_path}")
    print(f"📂 Directory content: {os.listdir('encrypted_images')}")

    if not os.path.exists(enc_path):
        mbox.showerror("Encryption Error", f"❌ ERROR: Failed to save encrypted file: {enc_path}")
        return

    print(f"🔒 Encrypted File Saved: {enc_path}")

def decrypt_latest_image():
    enc_files = [f for f in os.listdir("encrypted_images") if f.startswith("encrypted_") and f.endswith(".bin")]

    if not enc_files:
        mbox.showwarning("Decryption", "No encrypted images found.")
        return

    latest_enc_file = sorted(enc_files)[-1]
    enc_path = os.path.join("encrypted_images", latest_enc_file)
    timestamp = latest_enc_file.split("_")[1].split(".")[0]
    dec_name = f"decrypted_{timestamp}.png"
    dec_path = os.path.join("decrypted_images", dec_name)

    encrypt_decrypt.decrypt_image(enc_path)
    print(f"🔄 Checking if decrypted image exists: {dec_path}")
    print(f"📂 Directory content: {os.listdir('decrypted_images')}")

    if not os.path.exists(dec_path):
        #mbox.showerror("Decryption Error", f"❌ ERROR: Failed to save decrypted image: {dec_path}")
        return

    decrypted_image = Image.open(dec_path)
    decrypted_image_tk = ImageTk.PhotoImage(decrypted_image)
    label.configure(image=decrypted_image_tk)
    label.image = decrypted_image_tk
    print(f"🔓 Decrypted Image Saved: {dec_path}")

stop_button = tk.Button(root, text="Stop Program", command=root.destroy, bg="red", fg="white")
stop_button.pack(side=tk.RIGHT, padx=10, pady=10)

decrypt_button = tk.Button(root, text="Decrypt Latest Image", command=decrypt_latest_image, bg="purple", fg="white")
decrypt_button.pack(side=tk.TOP, padx=10, pady=10)

update_video()
root.mainloop()

