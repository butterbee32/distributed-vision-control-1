#!/usr/bin/env python3
"""
Basic Face Locking Demo - Works without ONNX model or MediaPipe
Uses only OpenCV Haar cascade for face detection and basic tracking.

This demonstrates the core locking and action detection logic.

Run: python demo_basic.py
Keys: q=quit, r=reset lock
"""

import cv2
import time
import os
from datetime import datetime

class SimpleFaceTracker:
    def __init__(self, target_name="Person", max_missing_time=2.0):
        self.target_name = target_name
        self.locked = False
        self.last_seen_time = None
        self.last_bbox = None
        self.max_missing_time = max_missing_time
        self.lock_start_time = None
        
    def update(self, bbox):
        """Update tracker with detected face bbox."""
        now = time.time()
        
        if bbox is not None:
            if not self.locked:
                # Lock onto this face
                self.locked = True
                self.lock_start_time = now
                print(f"🔒 LOCKED onto {self.target_name}")
                
            self.last_seen_time = now
            self.last_bbox = bbox
            return "LOCKED"
        else:
            if self.locked:
                if self.last_seen_time and (now - self.last_seen_time) <= self.max_missing_time:
                    return "TRACKING"  # Still tracking, face temporarily lost
                else:
                    self.reset()
                    print(f"🔓 UNLOCKED - {self.target_name} not seen for {self.max_missing_time}s")
                    return "UNLOCKED"
            return "SEARCHING"
    
    def reset(self):
        """Reset the tracker."""
        self.locked = False
        self.last_seen_time = None
        self.last_bbox = None
        self.lock_start_time = None

class ActionDetector:
    def __init__(self):
        self.prev_center = None
        self.move_threshold = 30  # pixels
        self.last_action_time = {}
        self.action_cooldown = 1.0  # seconds between same actions
        
    def detect_movement(self, bbox):
        """Detect horizontal movement from face bounding box."""
        if bbox is None:
            return None
            
        # Calculate face center
        x, y, w, h = bbox
        center_x = x + w // 2
        center_y = y + h // 2
        current_center = (center_x, center_y)
        
        action = None
        now = time.time()
        
        if self.prev_center is not None:
            dx = center_x - self.prev_center[0]
            
            if abs(dx) > self.move_threshold:
                if dx > 0:
                    action_type = "MOVE_RIGHT"
                else:
                    action_type = "MOVE_LEFT"
                
                # Check cooldown
                last_time = self.last_action_time.get(action_type, 0)
                if (now - last_time) > self.action_cooldown:
                    action = action_type
                    self.last_action_time[action_type] = now
                    print(f"👉 Action detected: {action_type} (dx={dx:.0f})")
        
        self.prev_center = current_center
        return action

class HistoryLogger:
    def __init__(self):
        self.history_file = None
        self.history_dir = "history"
        
    def start_logging(self, person_name):
        """Start logging for a person."""
        os.makedirs(self.history_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{person_name.lower()}_history_{timestamp}.txt"
        filepath = os.path.join(self.history_dir, filename)
        
        self.history_file = open(filepath, "w")
        self.log_action("LOCK_START", f"Started tracking {person_name}")
        print(f"📝 History logging started: {filepath}")
        return filepath
        
    def log_action(self, action, details=""):
        """Log an action to the history file."""
        if self.history_file:
            timestamp = datetime.now().strftime("%H:%M:%S")
            line = f"[{timestamp}] {action} {details}\n"
            self.history_file.write(line)
            self.history_file.flush()
            
    def stop_logging(self):
        """Stop logging and close file."""
        if self.history_file:
            self.log_action("LOCK_END", "Stopped tracking")
            self.history_file.close()
            self.history_file = None
            print("📝 History logging stopped")

def main():
    print("=== Basic Face Locking Demo ===")
    print("This demo uses only OpenCV Haar cascade (no ONNX model needed)")
    print("Controls: q=quit, r=reset lock")
    print()
    
    # Initialize components
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Could not open camera")
        return
        
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    if face_cascade.empty():
        print("❌ Error: Could not load Haar cascade")
        return
    
    tracker = SimpleFaceTracker(target_name="Person")
    action_detector = ActionDetector()
    history_logger = HistoryLogger()
    
    print("✅ Camera and face detection ready")
    print("🎯 Looking for a face to lock onto...")
    
    # Main loop
    fps_counter = 0
    fps_start_time = time.time()
    fps = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("❌ Failed to read frame")
                break
                
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(60, 60)
            )
            
            # Find the largest face (main subject)
            largest_face = None
            if len(faces) > 0:
                largest_face = max(faces, key=lambda f: f[2] * f[3])
            
            # Update tracker
            status = tracker.update(largest_face)
            
            # Start logging when first locked
            if status == "LOCKED" and history_logger.history_file is None:
                history_logger.start_logging(tracker.target_name)
            
            # Detect actions if locked
            if tracker.locked and largest_face is not None:
                action = action_detector.detect_movement(largest_face)
                if action:
                    history_logger.log_action(action, f"Face moved {action.split('_')[1].lower()}")
            
            # Draw visualization
            vis_frame = frame.copy()
            
            if largest_face is not None:
                x, y, w, h = largest_face
                
                # Choose color based on lock status
                if status == "LOCKED":
                    color = (0, 255, 0)  # Green - locked
                    label = f"LOCKED: {tracker.target_name}"
                elif status == "TRACKING":
                    color = (0, 255, 255)  # Yellow - tracking
                    label = f"TRACKING: {tracker.target_name}"
                else:
                    color = (255, 0, 0)  # Blue - detected but not locked
                    label = "Face Detected"
                
                # Draw bounding box
                cv2.rectangle(vis_frame, (x, y), (x + w, y + h), color, 2)
                cv2.putText(vis_frame, label, (x, y - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                
                # Draw center point
                center_x, center_y = x + w // 2, y + h // 2
                cv2.circle(vis_frame, (center_x, center_y), 5, color, -1)
            
            # Draw status info
            status_color = (0, 255, 0) if tracker.locked else (0, 0, 255)
            cv2.putText(vis_frame, f"Status: {status}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, status_color, 2)
            
            if tracker.locked and tracker.lock_start_time:
                lock_duration = time.time() - tracker.lock_start_time
                cv2.putText(vis_frame, f"Lock Duration: {lock_duration:.1f}s", (10, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Calculate and display FPS
            fps_counter += 1
            if fps_counter % 30 == 0:
                fps = 30 / (time.time() - fps_start_time)
                fps_start_time = time.time()
            
            cv2.putText(vis_frame, f"FPS: {fps:.1f}", (10, vis_frame.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Show frame
            cv2.imshow('Basic Face Locking Demo', vis_frame)
            
            # Handle key presses
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('r'):
                print("🔄 Resetting lock...")
                tracker.reset()
                action_detector.prev_center = None
                history_logger.stop_logging()
                
    except KeyboardInterrupt:
        print("\n⏹️  Interrupted by user")
    
    finally:
        # Cleanup
        history_logger.stop_logging()
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Demo ended successfully")

if __name__ == "__main__":
    main()