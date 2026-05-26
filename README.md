# AURA AI — Facial Beauty & Aesthetic Report App

AURA AI is a local-first, full-stack application that analyzes facial structure, proportions, shape, and symmetry to generate a premium visual beauty report. It is built from scratch with a **Python FastAPI backend** and a **Next.js 14 frontend** (App Router + Tailwind CSS).

## Tech Stack & Architecture

- **Backend**: Python 3.10+, FastAPI, OpenCV, MediaPipe Face Mesh, Pillow, Uvicorn
- **Frontend**: Next.js 14 (App Router), TypeScript, Tailwind CSS, html2canvas
- **Data & Storage**: Local JSON files and images saved directly on disk at `storage/sessions/{session_id}/` (No databases or paid cloud APIs used).

---

## Getting Started

### Prerequisites
- Python 3.10 or higher (use `py` launcher on Windows, or `python`/`python3` on Unix)
- Node.js 18.0 or higher
- npm package manager

---

### Running the Backend

1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```

2. If not already done, create a virtual environment and install packages:
   ```bash
   # On Windows (Command Prompt or PowerShell)
   py -m venv venv
   .\venv\Scripts\pip install -r requirements.txt
   
   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Run the development server:
   ```bash
   # On Windows/macOS/Linux via run.sh
   ./run.sh
   
   # Or run directly via uvicorn
   .\venv\Scripts\uvicorn main:app --reload --port 8000
   ```
   The backend will be running at `http://localhost:8000`. You can verify it by visiting `http://localhost:8000/health`.

---

### Running the Frontend

1. Navigate to the `frontend` folder:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Ensure the environment file `frontend/.env.local` contains:
   ```env
   NEXT_PUBLIC_BACKEND_URL=http://localhost:8000
   ```

4. Run the development server:
   ```bash
   npm run dev
   ```
   The frontend will be running at `http://localhost:3000`. Open it in your web browser.

---

## Core Facial Analysis Pipeline

1. **Landmark Mapping**: MediaPipe Face Mesh detects 468 landmark coordinates.
2. **Symmetry Calculation**: Measures distance differences between symmetric left/right pairs relative to the facial midline. Scores are calibrated to $[60, 95]$.
3. **Proportions Analysis**: Evaluates ratios against classical ideals:
   - Eye spacing (Ideal 1:1:1 rule)
   - Nose to face width (Ideal 0.25)
   - Lip width to face width (Ideal 0.5)
   - Face length to width (Ideal 1.618 golden ratio)
4. **Face Shape Detection**: Measures forehead, cheek, jaw width, and chin angle to classify shape (Oval, Round, Square, Heart, Oblong, Diamond).
5. **Skin Clarity**: OpenCV analyzes grayscale Laplacian variance (sharpness/focus) in cheek patches to output a score.
6. **Rule-Based Insights**: Formulates 3 strengths, 2 improvements, hairstyle, skincare, and grooming tips.
