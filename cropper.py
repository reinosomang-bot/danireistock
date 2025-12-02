import cv2
import numpy as np

try:
    import mediapipe as mp
    MEDIAPIPE_AVAILABLE = True
except ImportError:
    MEDIAPIPE_AVAILABLE = False
    print("Warning: MediaPipe not found. Face detection disabled (using center crop).")

def get_crop_coordinates(video_path, start_time, end_time):
    """
    Analyzes frames to find the face and calculate crop coordinates.
    Returns a dictionary of frame_index -> (x_center, y_center) or a single stable crop.
    For simplicity, we'll find the average face position in the segment.
    """
    print("Calculating crop coordinates...")
    
    cap = cv2.VideoCapture(video_path)
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    start_frame = int(start_time * fps)
    end_frame = int(end_time * fps)
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    
    face_centers_x = []
    
    if MEDIAPIPE_AVAILABLE:
        mp_face_detection = mp.solutions.face_detection
        try:
            with mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5) as face_detection:
                current_frame = start_frame
                while current_frame < end_frame:
                    success, image = cap.read()
                    if not success:
                        break
                        
                    # Convert the BGR image to RGB.
                    image.flags.writeable = False
                    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                    results = face_detection.process(image)
                    
                    if results.detections:
                        # Get the first face
                        detection = results.detections[0]
                        bboxC = detection.location_data.relative_bounding_box
                        cx = bboxC.xmin + bboxC.width / 2
                        face_centers_x.append(cx)
                    
                    current_frame += 1
        except Exception as e:
            print(f"Error during face detection: {e}")
            
    cap.release()
    
    if not face_centers_x:
        # Default to center if no face found or mediapipe missing
        avg_x = 0.5
    else:
        avg_x = np.mean(face_centers_x)
        
    # Calculate crop window (9:16 aspect ratio)
    # Target aspect ratio
    target_aspect = 9 / 16
    
    # Calculate crop width and height
    # We want to maximize height (usually full height)
    crop_height = height
    crop_width = int(crop_height * target_aspect)
    
    if crop_width > width:
        # If video is too narrow (unlikely for landscape), fit by width
        crop_width = width
        crop_height = int(crop_width / target_aspect)
        
    # Center the crop around avg_x
    center_x_pixel = int(avg_x * width)
    x1 = center_x_pixel - crop_width // 2
    
    # Clamp to boundaries
    if x1 < 0:
        x1 = 0
    elif x1 + crop_width > width:
        x1 = width - crop_width
        
    y1 = (height - crop_height) // 2 # Center vertically
    
    return {
        'x1': x1,
        'y1': y1,
        'width': crop_width,
        'height': crop_height
    }
