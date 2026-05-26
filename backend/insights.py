def generate_insights(scores, face_shape, symmetry, canthal_tilt=None, dark_circles=None, face_thirds=None, lighting=None):
    """
    Generate rule-based insights including:
      - strengths: list of 3 positive observations
      - improvements: list of 2 honest suggestions
      - hairstyle: suggestion based on face shape
      - skincare: skincare tip based on skin clarity score
      - grooming: grooming tip based on brow and jawline scores
    """
    # 1. Generate Strengths (exactly 3)
    potential_strengths = []
    
    if canthal_tilt and canthal_tilt.get("tilt_type") == "positive":
        potential_strengths.append(("canthal_tilt", "Positive canthal tilt — one of the most attractive eye characteristics"))
        
    if dark_circles and dark_circles.get("dark_circles_detected") is False:
        potential_strengths.append(("dark_circles", "Minimal under-eye darkness detected"))
        
    if face_thirds and face_thirds.get("balance_score", 0) >= 8.5:
        potential_strengths.append(("face_thirds", "Near-perfect facial thirds balance — rare and highly attractive"))
    
    # Check conditional rules
    if scores.get("jawline", 0) >= 8.0:
        potential_strengths.append(("jawline", "Strong, defined jawline structure"))
    if scores.get("eye_alignment", 0) >= 7.5:
        potential_strengths.append(("eye_alignment", "Well-aligned, balanced eyes"))
    if scores.get("facial_harmony", 0) >= 8.0:
        potential_strengths.append(("facial_harmony", "Exceptional facial harmony"))
    if scores.get("lip_shape", 0) >= 7.8:
        potential_strengths.append(("lip_shape", "Well-proportioned lip shape"))
    if symmetry >= 80:
        potential_strengths.append(("symmetry", "High facial symmetry detected"))
    if scores.get("skin_clarity", 0) >= 8.0:
        potential_strengths.append(("skin_clarity", "Excellent skin clarity and tone"))
    if scores.get("brow_shape", 0) >= 7.8:
        potential_strengths.append(("brow_shape", "Symmetric, well-positioned brow shape"))

    # If we don't have enough, sort by score descending and add the highest
    if len(potential_strengths) < 3:
        # Create map of trait names to their display text
        fallback_map = {
            "jawline": "Balanced and structured jawline",
            "eye_alignment": "Proportionate eye spacing and alignment",
            "nose_proportion": "Nicely proportioned nose width",
            "lip_shape": "Pleasing lip symmetry and shape",
            "brow_shape": "Well-balanced eyebrow structure",
            "facial_harmony": "Good overall facial harmony",
            "skin_clarity": "Smooth skin texture and clarity"
        }
        # Sort scores to find highest
        sorted_scores = sorted([(k, v) for k, v in scores.items() if k != "overall" and k != "score_modifiers"], key=lambda x: x[1], reverse=True)
        for trait, val in sorted_scores:
            # Check if this trait is already in potential_strengths
            if not any(item[0] == trait for item in potential_strengths):
                potential_strengths.append((trait, fallback_map.get(trait, f"Good {trait} balance")))
                if len(potential_strengths) >= 3:
                    break

    # Pick exactly the top 3 strengths
    strengths = [item[1] for item in potential_strengths[:3]]

    # 2. Generate Improvements (exactly 2)
    potential_improvements = []
    
    if canthal_tilt and canthal_tilt.get("tilt_type") == "negative":
        potential_improvements.append(("canthal_tilt", "Eye tilt angle slightly downward — fox eye makeup techniques can help"))
        
    if dark_circles and dark_circles.get("dark_circles_detected") is True:
        if dark_circles.get("average_darkness", 0) < 35:
            potential_improvements.append(("dark_circles", "Mild under-eye darkness — caffeine eye cream or cold compress helps"))
        else:
            potential_improvements.append(("dark_circles", "Noticeable under-eye circles — prioritise sleep and vitamin K eye serum"))
            
    if face_thirds and face_thirds.get("balance_score", 10) < 6.0:
        potential_improvements.append(("face_thirds", "Facial thirds slightly uneven — strategic hairline styling can help"))
    
    # Check conditional rules
    if scores.get("nose_proportion", 0) < 7.0:
        potential_improvements.append(("nose_proportion", "Nose bridge proportion slightly off ideal ratio"))
    if scores.get("brow_shape", 0) < 7.0:
        potential_improvements.append(("brow_shape", "Brow shaping could enhance eye framing significantly"))
    if scores.get("skin_clarity", 0) < 7.0:
        potential_improvements.append(("skin_clarity", "Skin clarity can be improved with consistent skincare"))
    if scores.get("jawline", 0) < 7.0:
        potential_improvements.append(("jawline", "Jawline definition could be enhanced visually"))
    if scores.get("eye_alignment", 0) < 7.0:
        potential_improvements.append(("eye_alignment", "Slight eye alignment asymmetry detected"))
    if scores.get("lip_shape", 0) < 7.0:
        potential_improvements.append(("lip_shape", "Lip spacing slightly deviates from golden ratio"))

    # If we don't have enough, sort by score ascending and add the lowest
    if len(potential_improvements) < 2:
        fallback_impr_map = {
            "jawline": "Enhance jawline definition with grooming or exercises",
            "eye_alignment": "Consider subtle eye framing techniques",
            "nose_proportion": "Nose width deviates slightly from classical proportions",
            "lip_shape": "Lip width is slightly narrow relative to face width",
            "brow_shape": "Shape brows to create a more balanced frame",
            "facial_harmony": "Slight deviations in facial horizontal thirds balance",
            "skin_clarity": "Address minor skin congestion or uneven texture"
        }
        # Sort scores to find lowest
        sorted_scores_asc = sorted([(k, v) for k, v in scores.items() if k != "overall" and k != "score_modifiers"], key=lambda x: x[1])
        for trait, val in sorted_scores_asc:
            if not any(item[0] == trait for item in potential_improvements):
                potential_improvements.append((trait, fallback_impr_map.get(trait, f"Minor adjustment in {trait}")))
                if len(potential_improvements) >= 2:
                    break
                    
    # Pick exactly the first 2 improvements
    improvements = [item[1] for item in potential_improvements[:2]]

    # 3. Hairstyle Suggestion
    hairstyle_map = {
        "Oval": "Most hairstyles suit you. Try a textured crop or side-swept style",
        "Round": "Angular cuts and side parts add definition",
        "Square": "Soft layered styles balance the jawline",
        "Heart": "Medium length with volume at the jaw works best",
        "Oblong": "Side volume and curtain bangs suit you",
        "Diamond": "Chin-length bobs or side-swept styles"
    }
    hairstyle = hairstyle_map.get(face_shape, "A balanced cut with moderate volume suits your features")

    # 4. Skincare Tip
    clarity_score = scores.get("skin_clarity", 7.5)
    if clarity_score >= 8.0:
        skincare = "Your skin looks clear. Use SPF daily to maintain it"
    elif clarity_score >= 7.0:
        skincare = "Add a Vitamin C serum to your morning routine"
    else:
        skincare = "Focus on a consistent cleanse-tone-moisturise routine twice daily"

    # 5. Grooming Tip
    brow_score = scores.get("brow_shape", 7.5)
    jawline_score = scores.get("jawline", 7.5)
    if brow_score < 7.5 and jawline_score >= 7.5:
        grooming = "Professional brow shaping will frame your eyes better"
    elif jawline_score < 7.5 and brow_score >= 7.5:
        grooming = "A light beard can visually strengthen the jawline"
    elif brow_score < 7.5 and jawline_score < 7.5:
        grooming = "Professional brow shaping and a light beard will frame features perfectly"
    else:
        grooming = "Minimal grooming needed — maintain current routine"

    # 6. Lighting Warning
    lighting_note = None
    if lighting and lighting.get("quality") in ["poor", "fair"]:
        lighting_note = "Note: analysis confidence reduced due to lighting. For best results, use a well-lit front-facing photo."

    return {
        "strengths": strengths,
        "improvements": improvements,
        "hairstyle": hairstyle,
        "skincare": skincare,
        "grooming": grooming,
        "lighting_note": lighting_note
    }
