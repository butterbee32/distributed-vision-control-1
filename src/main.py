# src/main.py
"""
Main entry point for the Face Locking demo.
This is a simplified version that uses basic face detection and tracking
without requiring the ArcFace ONNX model for initial testing.

Run:
python -m src.main

Keys:
q : quit
"""

import cv2
import time
from .face_locking_controller import handle_face

def main():
    """Main demo application entry point."""
    cap = cv2.VideoCapture(0)  # Try camera index 0 first
    
    if not cap.isOpened():
        print("Camera index 0 not available, trying index 1...")
        cap = cv2.VideoCapture(1)
        
    if not cap.isOpened():
        print("Camera index 1 not available, trying index 2...")
        cap = cv2.VideoCapture(2)
        
    if not cap.isOpened():
        raise RuntimeError("No camera available. Please check your camera connection.")

    # Load Haar cascade for face detection
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    print("Face Locking Demo started. Press 'q' to quit.")
    print("This demo will lock onto the first detected face and track movements.")
    
    frame_count = 0
    fps_start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame from camera")
            break
            
        # Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        # Process the first detected face
        if len(faces) > 0:
            # Get the largest face (assuming it's the main subject)
            largest_face = max(faces, key=lambda f: f[2] * f[3])
            x, y, w, h = largest_face
            
            # Create bounding box
            bbox = (x, y, x + w, y + h)
            
            # For demo purposes, we'll use "Gloria" as the recognized name
            # In a full system, this would come from face recognition
            recognized_name = "Gloria"
            
            # Handle the face through the controller
            action = handle_face(recognized_name, bbox)
            
            # Draw bounding box
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, f"Tracking: {recognized_name}", (x, y - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Display detected action
            if action:
                cv2.putText(frame, f"Action: {action}", (10, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        
        # Calculate and display FPS
        frame_count += 1
        if frame_count % 30 == 0:
            fps = 30 / (time.time() - fps_start_time)
            fps_start_time = time.time()
            
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, frame.shape[0] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Display the frame
        cv2.imshow('Face Locking Demo', frame)
        
        # Check for quit key
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    print("Face Locking Demo ended.")

if __name__ == "__main__":
    main()