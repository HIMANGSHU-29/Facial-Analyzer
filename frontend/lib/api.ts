const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || "http://localhost:8000";

export async function analyzeImage(file: File) {
  const formData = new FormData();
  formData.append("file", file);
  
  const response = await fetch(`${BACKEND_URL}/analyze`, {
    method: "POST",
    body: formData,
  });
  
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Failed to analyze image. Please try again.");
  }
  
  return response.json();
}

export async function getReport(sessionId: string) {
  const response = await fetch(`${BACKEND_URL}/report/${sessionId}`);
  
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "Failed to fetch report.");
  }
  
  return response.json();
}
