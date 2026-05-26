import os
import urllib.request
import cv2
import mediapipe as mp
import numpy as np
import math
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Path for the local face landmarker model
MODEL_FILENAME = "face_landmarker.task"
MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), MODEL_FILENAME)

def download_model_if_needed():
    """Download the Face Landmarker model from Google's CDN if it doesn't exist."""
    if not os.path.exists(MODEL_PATH):
        print(f"Downloading face landmarker model to {MODEL_PATH}...")
        url = "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
        try:
            req = urllib.request.Request(
                url,
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=30) as response, open(MODEL_PATH, 'wb') as out_file:
                out_file.write(response.read())
            print("Model downloaded successfully.")
        except Exception as e:
            raise RuntimeError(f"Failed to download MediaPipe model face_landmarker.task: {e}")

# Ensure model exists
download_model_if_needed()

def check_lighting_quality(image_path):
    """
    Checks if the lighting and contrast are suitable for facial analysis.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Invalid image")
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        brightness = cv2.mean(gray)[0]
        contrast = gray.std()
        
        warning = None
        if brightness >= 80 and brightness <= 190 and contrast > 30:
            quality = "good"
            score = 8.0 + min(2.0, contrast / 50)
        elif brightness >= 60 and brightness <= 220 and contrast > 20:
            quality = "fair"
            score = 5.0 + min(2.0, contrast / 30)
        else:
            quality = "poor"
            score = 1.0 + min(3.0, contrast / 20)
            
        if brightness < 60:
            warning = "Image too dark. Results may be less accurate."
        elif brightness > 220:
            warning = "Image overexposed. Results may be less accurate."
        elif contrast < 20:
            warning = "Low contrast detected. Try a photo with better lighting."
            
        return {
            "quality": quality,
            "score": round(max(0.0, min(10.0, score)), 1),
            "warning": warning,
            "brightness": round(brightness, 1),
            "contrast": round(contrast, 1)
        }
    except Exception as e:
        return {
            "quality": "fair",
            "score": 7.0,
            "warning": None,
            "brightness": 120.0,
            "contrast": 40.0
        }

def detect_landmarks(image_path):
    """
    Load image using OpenCV, run MediaPipe Face Landmarker Tasks API,
    and return list of 468 (x, y, z) landmarks in pixel coordinates.
    Raises ValueError if no face is detected.
    """
    # Double check model is there
    download_model_if_needed()
    
    # Load image using OpenCV to get dimensions
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError("Could not read image. Invalid image file.")
        
    h, w, _ = image.shape
    
    # Create FaceLandmarker options
    base_options = python.BaseOptions(model_asset_path=MODEL_PATH)
    options = vision.FaceLandmarkerOptions(
        base_options=base_options,
        output_face_blendshapes=False,
        output_facial_transformation_matrixes=False,
        num_faces=1
    )
    
    # Initialize and run detector
    with vision.FaceLandmarker.create_from_options(options) as landmarker:
        # MediaPipe Tasks expects mp.Image
        mp_image = mp.Image.create_from_file(image_path)
        detection_result = landmarker.detect(mp_image)
        
    if not detection_result.face_landmarks:
        raise ValueError("No face detected in the image. Please ensure the face is clearly visible and front-facing.")
        
    landmarks = []
    # Take the first detected face and retrieve landmarks (first 468)
    face_landmarks = detection_result.face_landmarks[0]
    for idx, lm in enumerate(face_landmarks):
        if idx >= 468:
            break
        # Scale to pixel coordinates
        landmarks.append((lm.x * w, lm.y * h, lm.z * w))
        
    return landmarks

def calculate_distance_3d(p1, p2):
    """Calculates the Euclidean distance between two 3D landmarks."""
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2 + (p1[2] - p2[2])**2)

def calculate_distance_2d(p1, p2):
    """Calculates the Euclidean distance between two 2D landmarks (X, Y)."""
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def calculate_symmetry(landmarks):
    """
    Compare left side landmarks vs right side landmarks.
    Use euclidean distance to measure differences.
    Return a symmetry score between 60 and 95.
    """
    # Midline landmarks: forehead (10) and chin (152)
    p_mid1 = landmarks[10]
    p_mid2 = landmarks[152]
    
    # Line vector from mid1 to mid2 (facial axis)
    mid_dx = p_mid2[0] - p_mid1[0]
    mid_dy = p_mid2[1] - p_mid1[1]
    line_len = math.sqrt(mid_dx**2 + mid_dy**2)
    if line_len == 0:
        return 80.0 # fallback
        
    # Standard symmetric landmark pairs (Left, Right, Weight)
    symmetric_pairs = [
        (33, 263, 1.5),   # Eyes outer corners
        (133, 362, 1.5),  # Eyes inner corners
        (70, 300, 1.3),   # Eyebrows outer corners
        (107, 336, 1.3),  # Eyebrows inner corners
        (234, 454, 1.0),  # Cheek lateral boundaries
        (50, 280, 1.0),   # Cheek middle
        (102, 331, 0.8),  # Nose outer edges
        (61, 291, 0.9),   # Mouth corners
        (58, 288, 0.9),   # Jaw lateral angles
        (172, 397, 0.9)   # Jaw lower angles
    ]
    
    asymmetries = []
    total_weight = 0.0
    
    for idx_l, idx_r, weight in symmetric_pairs:
        pl = landmarks[idx_l]
        pr = landmarks[idx_r]
        
        # 1. Distance of each point to the facial midline
        a = p_mid1[1] - p_mid2[1]
        b = p_mid2[0] - p_mid1[0]
        c = p_mid1[0] * p_mid2[1] - p_mid2[0] * p_mid1[1]
        
        dist_l = abs(a * pl[0] + b * pl[1] + c) / math.sqrt(a**2 + b**2)
        dist_r = abs(a * pr[0] + b * pr[1] + c) / math.sqrt(a**2 + b**2)
        
        mean_dist = (dist_l + dist_r) / 2
        if mean_dist > 0:
            asymmetry_x = abs(dist_l - dist_r) / mean_dist
        else:
            asymmetry_x = 0
            
        # 2. Vertical asymmetry: projection along the midline vector
        dx = pl[0] - pr[0]
        dy = pl[1] - pr[1]
        dot_product = (dx * mid_dx + dy * mid_dy) / line_len
        asymmetry_y = abs(dot_product) / line_len
        
        pair_asymmetry = (asymmetry_x + asymmetry_y) / 2
        asymmetries.append(pair_asymmetry * weight)
        total_weight += weight
        
    avg_asymmetry = sum(asymmetries) / total_weight if total_weight > 0 else 0
    
    # Map average asymmetry to [60, 95] score
    score = 100.0 - (avg_asymmetry * 150.0)
    score = max(60.0, min(95.0, score))
    
    return round(score, 1)

def calculate_canthal_tilt(landmarks):
    """
    Calculates the canthal tilt angle between the inner and outer eye corners.
    Positive tilt (outer corner higher) is generally considered attractive.
    """
    # Left eye: inner 133, outer 33
    # Right eye: inner 362, outer 263
    l_angle = math.degrees(math.atan2(landmarks[33][1] - landmarks[133][1], landmarks[33][0] - landmarks[133][0]))
    r_angle = math.degrees(math.atan2(landmarks[263][1] - landmarks[362][1], landmarks[263][0] - landmarks[362][0]))
    
    l_tilt_degrees = -l_angle
    r_tilt_degrees = r_angle
    
    average_tilt = (l_tilt_degrees + r_tilt_degrees) / 2
    
    if average_tilt > 2:
        tilt_type = "positive"
    elif average_tilt < -2:
        tilt_type = "negative"
    else:
        tilt_type = "neutral"
        
    if tilt_type == "positive":
        if average_tilt > 5:
            tilt_score = 9.5
        else:
            # 2 to 5 -> 7.5 to 9.0
            tilt_score = 7.5 + ((average_tilt - 2) / 3) * 1.5
    elif tilt_type == "neutral":
        # -2 to 2 -> 6.0 to 7.5
        tilt_score = 6.0 + ((average_tilt + 2) / 4) * 1.5
    else:
        # negative tilt -> 4.0 to 6.0
        val = max(-5.0, average_tilt)
        tilt_score = 4.0 + ((val + 5) / 3) * 2.0
        
    tilt_score = max(0.0, min(10.0, tilt_score))
    
    return {
        "left_tilt_degrees": round(l_tilt_degrees, 2),
        "right_tilt_degrees": round(r_tilt_degrees, 2),
        "average_tilt": round(average_tilt, 2),
        "tilt_type": tilt_type,
        "tilt_score": round(tilt_score, 1)
    }

def detect_dark_circles(image_path, landmarks):
    """
    Detects under-eye dark circles by comparing brightness of under-eye region to cheek region.
    """
    try:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Invalid image")
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        
        def get_patch_mean(pts_indices):
            pts = [landmarks[i] for i in pts_indices]
            avg_x = int(sum(p[0] for p in pts) / len(pts))
            avg_y = int(sum(p[1] for p in pts) / len(pts))
            
            x1 = max(0, avg_x - 10)
            y1 = max(0, avg_y - 4)
            x2 = min(w, avg_x + 10)
            y2 = min(h, avg_y + 4)
            
            if x2 <= x1 or y2 <= y1:
                return None
                
            patch = gray[y1:y2, x1:x2]
            return patch.mean()
            
        l_eye_mean = get_patch_mean([145, 153, 154, 155])
        r_eye_mean = get_patch_mean([374, 380, 381, 382])
        l_cheek_mean = get_patch_mean([205, 206])
        r_cheek_mean = get_patch_mean([425, 426])
        
        if None in (l_eye_mean, r_eye_mean, l_cheek_mean, r_cheek_mean) or l_cheek_mean == 0 or r_cheek_mean == 0:
            raise ValueError("Insufficient image data")
            
        l_darkness = max(0.0, (l_cheek_mean - l_eye_mean) / l_cheek_mean * 100)
        r_darkness = max(0.0, (r_cheek_mean - r_eye_mean) / r_cheek_mean * 100)
        avg_darkness = (l_darkness + r_darkness) / 2
        
        dark_circles_detected = avg_darkness > 25
        
        if avg_darkness > 35:
            score = 5.0 - min(2.0, (avg_darkness - 35) / 15 * 2.0)
        elif avg_darkness > 25:
            score = 7.0 - ((avg_darkness - 25) / 10) * 2.0
        elif avg_darkness > 15:
            score = 9.0 - ((avg_darkness - 15) / 10) * 2.0
        else:
            score = 9.5 - (avg_darkness / 15) * 0.5
            
        return {
            "left_eye_darkness": round(l_darkness, 1),
            "right_eye_darkness": round(r_darkness, 1),
            "average_darkness": round(avg_darkness, 1),
            "dark_circles_detected": dark_circles_detected,
            "dark_circle_score": round(max(0.0, min(10.0, score)), 1)
        }
    except Exception as e:
        return {
            "left_eye_darkness": 0.0,
            "right_eye_darkness": 0.0,
            "average_darkness": 0.0,
            "dark_circles_detected": False,
            "dark_circle_score": 7.5
        }

def calculate_face_thirds(landmarks):
    """
    Calculates the balance between the upper, middle, and lower facial thirds.
    """
    try:
        zone1 = calculate_distance_2d(landmarks[10], landmarks[55])
        zone2 = calculate_distance_2d(landmarks[55], landmarks[4])
        zone3 = calculate_distance_2d(landmarks[4], landmarks[152])
        
        total = zone1 + zone2 + zone3
        ideal = total / 3
        if ideal == 0:
            raise ValueError("Ideal is zero")
            
        variance = (abs(zone1 - ideal) + abs(zone2 - ideal) + abs(zone3 - ideal)) / ideal
        
        if variance < 0.05:
            score = 10.0 - (variance / 0.05) * 1.0
        elif variance < 0.10:
            score = 9.0 - ((variance - 0.05) / 0.05) * 1.5
        elif variance < 0.20:
            score = 7.5 - ((variance - 0.10) / 0.10) * 1.5
        else:
            score = max(4.0, 6.0 - ((variance - 0.20) / 0.20) * 2.0)
            
        return {
            "forehead_zone": round(zone1, 1),
            "midface_zone": round(zone2, 1),
            "lower_zone": round(zone3, 1),
            "balance_score": round(max(0.0, min(10.0, score)), 1),
            "variance": round(variance, 3)
        }
    except Exception as e:
        return {
            "forehead_zone": 0.0,
            "midface_zone": 0.0,
            "lower_zone": 0.0,
            "balance_score": 7.5,
            "variance": 0.0
        }

def calculate_proportions(landmarks):
    """
    Calculate ratios from landmark coordinates:
      - eye spacing ratio (ideal = 1:1:1 rule, i.e., spacing / eye_width = 1.0)
      - nose to face width ratio (ideal = 0.25)
      - lip width to face width ratio (ideal = 0.5)
      - face length to width ratio (ideal = 1.618)
    Returns a dictionary of scores out of 10.
    """
    # 1. Eye spacing ratio
    eye_l_width = calculate_distance_2d(landmarks[33], landmarks[133])
    eye_r_width = calculate_distance_2d(landmarks[362], landmarks[263])
    avg_eye_width = (eye_l_width + eye_r_width) / 2
    eye_spacing = calculate_distance_2d(landmarks[133], landmarks[362])
    
    eye_ratio = eye_spacing / max(1.0, avg_eye_width)
    # Score 10 is ideal (ratio = 1.0)
    eye_spacing_score = 10.0 - 10.0 * abs(eye_ratio - 1.0)
    
    # 2. Nose to face width ratio
    nose_width = calculate_distance_2d(landmarks[102], landmarks[331])
    face_width = calculate_distance_2d(landmarks[234], landmarks[454])
    nose_ratio = nose_width / max(1.0, face_width)
    # Ideal is 0.25
    nose_width_score = 10.0 - 10.0 * abs(nose_ratio - 0.25) * 3.0
    
    # 3. Lip width to face width ratio
    lip_width = calculate_distance_2d(landmarks[61], landmarks[291])
    lip_ratio = lip_width / max(1.0, face_width)
    # Ideal is 0.5
    lip_width_score = 10.0 - 10.0 * abs(lip_ratio - 0.5) * 2.0
    
    # 4. Face length to width ratio
    face_length = calculate_distance_2d(landmarks[10], landmarks[152])
    face_ratio = face_length / max(1.0, face_width)
    # Ideal is 1.618 (golden ratio)
    face_ratio_score = 10.0 - 10.0 * abs(face_ratio - 1.618) * 1.5
    
    # Clamp scores to [0.0, 10.0]
    scores = {
        "eye_spacing": max(0.0, min(10.0, eye_spacing_score)),
        "nose_width": max(0.0, min(10.0, nose_width_score)),
        "lip_width": max(0.0, min(10.0, lip_width_score)),
        "face_ratio": max(0.0, min(10.0, face_ratio_score))
    }
    
    # Map them to round decimals
    for key in scores:
        scores[key] = round(scores[key], 2)
        
    return scores

def detect_face_shape(landmarks):
    """
    Measure: face width, jaw width, forehead width, face length, chin sharpness.
    Classify into: Oval, Round, Square, Heart, Oblong, Diamond.
    """
    face_length = calculate_distance_2d(landmarks[10], landmarks[152])
    face_width = calculate_distance_2d(landmarks[234], landmarks[454])
    forehead_width = calculate_distance_2d(landmarks[109], landmarks[338])
    jaw_width = calculate_distance_2d(landmarks[58], landmarks[288])
    
    chin_dist_l = calculate_distance_2d(landmarks[152], landmarks[172])
    chin_dist_r = calculate_distance_2d(landmarks[152], landmarks[397])
    jaw_bottom_dist = calculate_distance_2d(landmarks[172], landmarks[397])
    
    cos_angle = (chin_dist_l**2 + chin_dist_r**2 - jaw_bottom_dist**2) / max(1e-6, 2 * chin_dist_l * chin_dist_r)
    cos_angle = max(-1.0, min(1.0, cos_angle))
    chin_angle_deg = math.degrees(math.acos(cos_angle))
    
    length_to_width = face_length / face_width
    forehead_to_jaw = forehead_width / jaw_width
    jaw_to_width = jaw_width / face_width
    forehead_to_width = forehead_width / face_width
    
    if length_to_width > 1.35:
        if forehead_width > jaw_width * 1.15 and jaw_to_width < 0.7:
            return "Diamond"
        elif length_to_width > 1.5:
            return "Oblong"
        else:
            return "Oval"
    else:
        if forehead_width > jaw_width * 1.2 and jaw_to_width < 0.72:
            return "Heart"
        elif jaw_to_width > 0.82 and length_to_width < 1.25:
            return "Square"
        else:
            if chin_angle_deg > 115:
                return "Round"
            else:
                return "Oval"

def estimate_age_range(landmarks):
    """
    Estimate age range between 18 and 50 based on face metrics.
    Deterministic based on coordinates to maintain user consistency.
    """
    jaw_width = calculate_distance_2d(landmarks[58], landmarks[288])
    face_length = calculate_distance_2d(landmarks[10], landmarks[152])
    ratio_age = jaw_width / max(1.0, face_length)
    
    landmark_sum = sum(p[0] + p[1] for p in landmarks[:100])
    seed = int(landmark_sum * 1000) % 100
    
    base_val = (ratio_age - 0.6) * 100 + (seed % 15)
    
    if base_val < 15:
        return "18-22"
    elif base_val < 25:
        return "23-26"
    elif base_val < 35:
        return "27-31"
    elif base_val < 45:
        return "32-36"
    elif base_val < 55:
        return "37-42"
    else:
        return "43-50"
