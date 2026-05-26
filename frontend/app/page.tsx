"use client";

import { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import { analyzeImage } from "../lib/api";

export default function UploadPage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      // Validate file type
      if (!file.type.match("image/jpeg") && !file.type.match("image/png")) {
        setErrorMessage("Please select a valid image file (JPG, JPEG, or PNG).");
        return;
      }
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setErrorMessage(null);
    }
  };

  const triggerFileSelect = () => {
    fileInputRef.current?.click();
  };

  const handleAnalyze = async () => {
    if (!selectedFile) return;

    setIsAnalyzing(true);
    setErrorMessage(null);

    try {
      const response = await analyzeImage(selectedFile);
      if (response && response.session_id) {
        // Successfully analyzed, redirect to loading screen with session ID
        router.push(`/loading-screen?session_id=${response.session_id}`);
      } else {
        throw new Error("Invalid response from server.");
      }
    } catch (error: any) {
      console.error(error);
      setErrorMessage(error.message || "Failed to analyze face. Please ensure your face is clearly visible.");
      setIsAnalyzing(false);
    }
  };

  // Drag and drop handlers
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      if (!file.type.match("image/jpeg") && !file.type.match("image/png")) {
        setErrorMessage("Please drop a valid image file (JPG, JPEG, or PNG).");
        return;
      }
      setSelectedFile(file);
      setPreviewUrl(URL.createObjectURL(file));
      setErrorMessage(null);
    }
  };

  return (
    <main className="min-h-screen flex flex-col justify-between p-6 md:p-8 bg-[#080808]">
      {/* Top Header */}
      <header className="w-full max-w-5xl mx-auto flex items-center justify-between">
        <div className="text-xl font-bold tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-indigo-500 font-outfit">
          AURA AI
        </div>
        <div className="text-xs text-gray-500 font-sans uppercase tracking-widest hidden sm:block">
          Facial Aesthetic Report
        </div>
      </header>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col items-center justify-center py-10 max-w-md w-full mx-auto">
        <h1 className="text-3xl font-extrabold text-center mb-2 font-outfit tracking-tight leading-tight">
          Discover Your <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-purple-600">Aura</span>
        </h1>
        <p className="text-sm text-gray-400 text-center mb-8 font-sans">
          Get a professional symmetry & proportion analysis of your face instantly.
        </p>

        {/* Dash Circle Container */}
        <div
          onClick={triggerFileSelect}
          onDragOver={handleDragOver}
          onDrop={handleDrop}
          className={`relative w-[300px] h-[300px] rounded-full border-2 border-dashed flex flex-col items-center justify-center cursor-pointer overflow-hidden transition-all duration-500 group ${
            previewUrl
              ? "border-purple-600 shadow-[0_0_20px_rgba(147,51,234,0.15)]"
              : "border-gray-800 hover:border-purple-800 hover:shadow-[0_0_15px_rgba(147,51,234,0.08)]"
          }`}
        >
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            accept="image/jpeg,image/png"
            className="hidden"
          />

          {previewUrl ? (
            // Image Preview
            <img
              src={previewUrl}
              alt="Selfie Preview"
              className="w-full h-full object-cover rounded-full"
            />
          ) : (
            // Default placeholder
            <div className="flex flex-col items-center p-6 text-center">
              <div className="w-16 h-16 bg-purple-950/30 border border-purple-900/30 rounded-full flex items-center justify-center mb-4 group-hover:scale-110 transition-transform duration-300">
                <svg
                  className="w-8 h-8 text-purple-400"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={1.5}
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M6.827 6.175A2.31 2.31 0 015.186 7.23c-.38.054-.757.112-1.134.175C2.999 7.58 2.25 8.507 2.25 9.574V18a2.25 2.25 0 002.25 2.25h15A2.25 2.25 0 0021.75 18V9.574c0-1.067-.75-1.994-1.802-2.169a47.865 47.865 0 00-1.134-.175 2.31 2.31 0 01-1.64-1.055l-.822-1.316a2.192 2.192 0 00-1.736-1.039 48.774 48.774 0 00-5.232 0 2.192 2.192 0 00-1.736 1.039l-.821 1.316z"
                  />
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M16.5 12.75a4.5 4.5 0 11-9 0 4.5 4.5 0 019 0zM18.75 10.5h.008v.008h-.008V10.5z"
                  />
                </svg>
              </div>
              <span className="text-sm font-semibold text-gray-200 group-hover:text-purple-400 transition-colors duration-300">
                Upload your selfie
              </span>
              <span className="text-xs text-gray-500 mt-2">
                Click or drag & drop image here
              </span>
            </div>
          )}
        </div>

        <p className="text-xs text-gray-500 mt-4 font-sans text-center">
          Front-facing photo works best
        </p>

        {/* Error message */}
        {errorMessage && (
          <div className="w-full mt-6 p-3 bg-red-950/30 border border-red-900/40 rounded-xl text-xs text-red-400 text-center animate-slide-up">
            {errorMessage}
          </div>
        )}

        {/* Action Button */}
        <button
          onClick={handleAnalyze}
          disabled={!selectedFile || isAnalyzing}
          className={`w-full mt-8 py-3.5 px-6 rounded-full font-semibold text-sm tracking-wide flex items-center justify-center gap-2.5 transition-all duration-300 ${
            !selectedFile || isAnalyzing
              ? "bg-[#161616] text-gray-600 border border-[#222222] cursor-not-allowed"
              : "bg-gradient-to-r from-purple-600 to-indigo-600 text-white shadow-lg shadow-purple-950/20 hover:shadow-purple-900/35 hover:scale-[1.02] cursor-pointer"
          }`}
        >
          {isAnalyzing ? (
            <>
              {/* Spinner */}
              <svg className="animate-spin h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              <span>Analyzing facial structural details...</span>
            </>
          ) : (
            <>
              <span>Analyze My Face</span>
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </>
          )}
        </button>
      </div>

      {/* Footer info */}
      <footer className="w-full text-center text-[10px] text-gray-600 font-sans mt-4">
        &copy; {new Date().getFullYear()} AURA AI. All reports are processed locally and securely.
      </footer>
    </main>
  );
}
