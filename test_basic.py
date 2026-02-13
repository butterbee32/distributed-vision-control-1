#!/usr/bin/env python3
"""
Basic test to check what components work without the ONNX model.
"""

import cv2
import sys

def test_camera():
    """Test camera access."""
    print("Testing camera access...")
    
    for i in range(3):
        print(f"  Trying camera index {i}...")
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print(f"  ✓ Camera {i} works! Frame shape: {frame.shape}")
                cap.release()
                return i
            else:
                print(f"  ✗ Camera {i} opened but can't read frames")
        else:
            print(f"  ✗ Camera {i} failed to open")
        cap.release()
    
    print("  ✗ No working camera found")
    return None

def test_haar_detection():
    """Test Haar cascade face detection."""
    print("\nTesting Haar cascade...")
    
    try:
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        if face_cascade.empty():
            print("  ✗ Failed to load Haar cascade")
            return False
        else:
            print("  ✓ Haar cascade loaded successfully")
            return True
    except Exception as e:
        print(f"  ✗ Haar cascade error: {e}")
        return False

def test_mediapipe():
    """Test MediaPipe import."""
    print("\nTesting MediaPipe...")
    
    try:
        import mediapipe as mp
        print("  ✓ MediaPipe imported successfully")
        
        # Test FaceMesh initialization
        face_mesh = mp.solutions.face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        print("  ✓ FaceMesh initialized successfully")
        return True
    except Exception as e:
        print(f"  ✗ MediaPipe error: {e}")
        return False

def test_onnx():
    """Test ONNX runtime."""
    print("\nTesting ONNX runtime...")
    
    try:
        import onnxruntime as ort
        print("  ✓ ONNX runtime imported successfully")
        
        # Check if model file exists and has content
        import os
        model_path = "models/embedder_arcface.onnx"
        if os.path.exists(model_path):
            size = os.path.getsize(model_path)
            if size > 0:
                print(f"  ✓ Model file exists ({size} bytes)")
                return True
            else:
                print("  ✗ Model file exists but is empty (0 bytes)")
                return False
        else:
            print("  ✗ Model file does not exist")
            return False
    except Exception as e:
        print(f"  ✗ ONNX error: {e}")
        return False

def main():
    print("=== Face Recognition System Component Test ===\n")
    
    # Test all components
    camera_index = test_camera()
    haar_ok = test_haar_detection()
    mediapipe_ok = test_mediapipe()
    onnx_ok = test_onnx()
    
    print("\n=== Summary ===")
    print(f"Camera: {'✓' if camera_index is not None else '✗'}")
    print(f"Haar Detection: {'✓' if haar_ok else '✗'}")
    print(f"MediaPipe: {'✓' if mediapipe_ok else '✗'}")
    print(f"ONNX Model: {'✗ (Missing/Empty)' if not onnx_ok else '✓'}")
    
    if camera_index is not None and haar_ok:
        print(f"\n✓ Basic face detection should work (camera {camera_index})")
        print("✗ Face recognition requires ONNX model")
        print("\nRecommendation: Start with basic face detection demo")
    else:
        print("\n✗ System not ready for face detection")
        
    return camera_index, haar_ok, mediapipe_ok, onnx_ok

if __name__ == "__main__":
    main()