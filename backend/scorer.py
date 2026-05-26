import cv2
import numpy as np

def calculate_skin_clarity(landmarks, image_path):
    """
    Use OpenCV to analyze the sharpness and clarity of skin.
    We crop patches from the left and right cheek landmarks and
    measure the Laplacian variance.
    """
    try:
        # Load image in grayscale
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return 8.0 # Default fallback
            
        h, w = img.shape
        
        # Cheek landmarks: left cheek (50), right cheek (280)
        left_cheek = landmarks[50]
        right_cheek = landmarks[280]
        
        # Crop size is relative to the face size (approx 6% of image width)
        crop_size = max(10, int(w * 0.04))
        
        def get_patch_var(pt):
            x, y = int(pt[0]), int(pt[1])
            x1 = max(0, x - crop_size)
            y1 = max(0, y - crop_size)
            x2 = min(w, x + crop_size)
            y2 = min(h, y + crop_size)
            
            if x2 - x1 <= 0 or y2 - y1 <= 0:
                return None
                
            patch = img[y1:y2, x1:x2]
            # Calculate Laplacian variance to detect blur/sharpness
            return cv2.Laplacian(patch, cv2.CV_64F).var()

        var_l = get_patch_var(left_cheek)
        var_r = get_patch_var(right_cheek)
        
        # Filter None and compute average variance
        variances = [v for v in [var_l, var_r] if v is not None]
        if not variances:
            return 8.0
            
        avg_var = sum(variances) / len(variances)
        
        # Map variance to 5.5 - 9.2 scale.
        # Clean, well-lit, in-focus photos generally have variance between 100 and 400.
        # Out-of-focus or blurry photos have variance < 50.
        # High noise or skin blemishes may yield very high variance, which we clamp.
        if avg_var < 30:
            # Very blurry
            score = 5.5 + (avg_var / 30) * 1.5
        elif avg_var < 150:
            # Medium clarity
            score = 7.0 + ((avg_var - 30) / 120) * 1.5
        else:
            # High clarity / sharp focus
            score = 8.5 + min(0.7, (avg_var - 150) / 1000)
            
        return round(score, 1)
        
    except Exception as e:
        print(f"Error in skin clarity analysis: {e}")
        return 7.8 # Fallback

def generate_scores(landmarks, symmetry, proportions, image_path=None, canthal_tilt=None, dark_circles=None, lighting=None):
    """
    Generate realistic scores (5.5 to 9.2) for:
      - Jawline
      - Eye Alignment
      - Nose Proportion
      - Lip Shape
      - Brow Shape
      - Facial Harmony
      - Skin Clarity
    Calculate overall score as a weighted average.
    """
    # 1. Skin Clarity
    if image_path:
        skin_clarity = calculate_skin_clarity(landmarks, image_path)
    else:
        skin_clarity = 7.8
        
    # Helper to map a 0-10 proportion score + symmetry to a 5.5-9.2 score
    def scale_score(prop_score, sym_score, weight_prop=0.4):
        # Normalize sym_score (60-95) to 0-10 scale
        sym_norm = (sym_score - 60) / 35 * 10
        avg_val = prop_score * weight_prop + sym_norm * (1.0 - weight_prop)
        # Map 0-10 avg_val to 5.5-9.2
        val = 5.5 + (avg_val / 10) * 3.7
        return round(max(5.5, min(9.2, val)), 1)
        
    # 2. Jawline: depends on face_ratio (ideal face shape proportions) and symmetry
    jawline = scale_score(proportions["face_ratio"], symmetry, weight_prop=0.3)
    
    # 3. Eye Alignment: depends on eye spacing proportion and symmetry
    eye_alignment = scale_score(proportions["eye_spacing"], symmetry, weight_prop=0.5)
    
    # 4. Nose Proportion: depends on nose width proportion and symmetry
    nose_proportion = scale_score(proportions["nose_width"], symmetry, weight_prop=0.6)
    
    # 5. Lip Shape: depends on lip width proportion and symmetry
    lip_shape = scale_score(proportions["lip_width"], symmetry, weight_prop=0.6)
    
    # 6. Brow Shape: measure alignment (height difference) and symmetry
    # Y-coordinate distance of eyebrows (landmarks 70 left, 300 right)
    brow_y_diff = abs(landmarks[70][1] - landmarks[300][1])
    # Normalize diff relative to face height
    face_height = calculate_face_height(landmarks)
    brow_tilt_ratio = brow_y_diff / max(1.0, face_height)
    brow_prop_score = max(0.0, 10.0 - brow_tilt_ratio * 150) # 0.06 tilt reduces score by ~9 points
    brow_shape = scale_score(brow_prop_score, symmetry, weight_prop=0.5)
    
    # 7. Facial Harmony: average of all proportion scores mapped
    avg_proportions = sum(proportions.values()) / len(proportions)
    facial_harmony = scale_score(avg_proportions, symmetry, weight_prop=0.5)
    
    # Ensure skin_clarity is within bounds
    skin_clarity = round(max(5.5, min(9.2, skin_clarity)), 1)
    
    # 8. Overall Score: Weighted Average
    weights = {
        "jawline": 0.15,
        "eye_alignment": 0.15,
        "nose_proportion": 0.15,
        "lip_shape": 0.15,
        "brow_shape": 0.10,
        "facial_harmony": 0.20,
        "skin_clarity": 0.10
    }
    
    overall = (
        jawline * weights["jawline"] +
        eye_alignment * weights["eye_alignment"] +
        nose_proportion * weights["nose_proportion"] +
        lip_shape * weights["lip_shape"] +
        brow_shape * weights["brow_shape"] +
        facial_harmony * weights["facial_harmony"] +
        skin_clarity * weights["skin_clarity"]
    )
    
    # Apply Modifiers
    modifiers = []
    
    if canthal_tilt and canthal_tilt.get("tilt_type") == "positive" and canthal_tilt.get("average_tilt", 0) > 3.0:
        modifiers.append({"type": "bonus", "reason": "positive canthal tilt", "value": 0.25})
        overall += 0.25
        
    if symmetry > 85.0:
        modifiers.append({"type": "bonus", "reason": "high facial symmetry", "value": 0.20})
        overall += 0.20
        
    if facial_harmony > 8.5:
        modifiers.append({"type": "bonus", "reason": "exceptional facial harmony", "value": 0.15})
        overall += 0.15
        
    if symmetry < 60.0:
        modifiers.append({"type": "penalty", "reason": "low facial symmetry", "value": -0.50})
        overall -= 0.50
        
    if lighting and lighting.get("quality") == "poor":
        modifiers.append({"type": "penalty", "reason": "poor lighting quality", "value": -0.30})
        overall -= 0.30
        
    if dark_circles and dark_circles.get("dark_circles_detected") and dark_circles.get("average_darkness", 0) > 35:
        modifiers.append({"type": "penalty", "reason": "dark circles detected", "value": -0.15})
        overall -= 0.15
    
    overall = round(max(5.0, min(9.5, overall)), 1)
    
    return {
        "jawline": jawline,
        "eye_alignment": eye_alignment,
        "nose_proportion": nose_proportion,
        "lip_shape": lip_shape,
        "brow_shape": brow_shape,
        "facial_harmony": facial_harmony,
        "skin_clarity": skin_clarity,
        "overall": overall,
        "score_modifiers": modifiers
    }


def calculate_face_height(landmarks):
    """Utility to calculate face height in pixels."""
    # Forehead top (10) to chin bottom (152)
    p1 = landmarks[10]
    p2 = landmarks[152]
    return np.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
