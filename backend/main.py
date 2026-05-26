import os
import uuid
import json
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

# Import local modules
from analyzer import detect_landmarks, calculate_symmetry, calculate_proportions, detect_face_shape, estimate_age_range
from scorer import generate_scores
from insights import generate_insights

app = FastAPI(title="AURA AI - Facial Beauty Report Backend")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Enable CORS for all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Paths setup
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.getenv("VERCEL") == "1" or os.getenv("NOW_BUILDER") == "1":
    STORAGE_DIR = "/tmp/storage"
else:
    STORAGE_DIR = os.path.join(BASE_DIR, "storage")
SESSIONS_DIR = os.path.join(STORAGE_DIR, "sessions")

# Ensure storage directories exist
os.makedirs(SESSIONS_DIR, exist_ok=True)

# Custom StaticFiles class to inject CORS headers
from starlette.responses import Response
class CORSStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope) -> Response:
        response = await super().get_response(path, scope)
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"
        return response

# Mount storage directory to serve uploaded images static files with CORS headers
app.mount("/storage", CORSStaticFiles(directory=STORAGE_DIR), name="storage")

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    # 1. Validate file format
    filename = file.filename.lower()
    if not (filename.endswith(".jpg") or filename.endswith(".jpeg") or filename.endswith(".png")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid image format. Only JPG, JPEG, and PNG are allowed."
        )
        
    # 2. Generate unique session ID
    session_id = str(uuid.uuid4())
    session_folder = os.path.join(SESSIONS_DIR, session_id)
    os.makedirs(session_folder, exist_ok=True)
    
    # 3. Save the original image
    file_extension = os.path.splitext(filename)[1]
    if not file_extension:
        file_extension = ".jpg"
    image_path = os.path.join(session_folder, "original.jpg")
    
    try:
        content = await file.read()
        with open(image_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save image on disk: {str(e)}"
        )
        
    # 4. Run the analysis pipeline
    try:
        # Detect landmarks
        landmarks = detect_landmarks(image_path)
        
        # Calculate symmetry
        symmetry = calculate_symmetry(landmarks)
        
        # Calculate proportions
        proportions = calculate_proportions(landmarks)
        
        # Detect face shape
        face_shape = detect_face_shape(landmarks)
        
        # Estimate age range
        age_range = estimate_age_range(landmarks)
        
        # Generate feature scores (using OpenCV for skin clarity)
        scores = generate_scores(landmarks, symmetry, proportions, image_path)
        
        # Generate rule-based insights
        insights = generate_insights(scores, face_shape, symmetry)
        
    except ValueError as ve:
        # Handled error (e.g. no face detected)
        # Clean up directory to save space
        try:
            os.remove(image_path)
            os.rmdir(session_folder)
        except Exception:
            pass
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(ve)
        )
    except Exception as e:
        # Unhandled pipeline errors
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error running facial analysis: {str(e)}"
        )
        
    # 5. Compile result
    result = {
        "session_id": session_id,
        "image_url": f"http://localhost:8000/storage/sessions/{session_id}/original.jpg",
        "face_shape": face_shape,
        "age_range": age_range,
        "symmetry": symmetry,
        "scores": scores,
        "insights": insights
    }
    
    # 6. Save result to analysis.json
    analysis_json_path = os.path.join(session_folder, "analysis.json")
    try:
        with open(analysis_json_path, "w") as f:
            json.dump(result, f, indent=4)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save analysis report: {str(e)}"
        )
        
    return result

@app.get("/report/{session_id}")
def get_report(session_id: str):
    session_folder = os.path.join(SESSIONS_DIR, session_id)
    analysis_json_path = os.path.join(session_folder, "analysis.json")
    
    if not os.path.exists(analysis_json_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Analysis report not found for session {session_id}"
        )
        
    try:
        with open(analysis_json_path, "r") as f:
            report_data = json.load(f)
        return report_data
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to read report data: {str(e)}"
        )
