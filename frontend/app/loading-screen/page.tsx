"use client";

import { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";

function LoadingContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const sessionId = searchParams.get("session_id");

  const messages = [
    "Detecting facial landmarks...",
    "Analyzing symmetry...",
    "Calculating proportions...",
    "Generating your report..."
  ];

  const [messageIndex, setMessageIndex] = useState(0);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    // 1. Cycle messages every 2 seconds
    const messageInterval = setInterval(() => {
      setMessageIndex((prev) => Math.min(prev + 1, messages.length - 1));
    }, 2000);

    // 2. Increment progress bar over 6 seconds (60 ticks of 100ms = 6000ms)
    const tickTime = 100;
    const totalDuration = 6000;
    const progressStep = (tickTime / totalDuration) * 100;

    const progressInterval = setInterval(() => {
      setProgress((prev) => {
        const next = prev + progressStep;
        if (next >= 100) {
          clearInterval(progressInterval);
          return 100;
        }
        return next;
      });
    }, tickTime);

    // 3. Navigate to report screen after 6 seconds
    const redirectTimeout = setTimeout(() => {
      if (sessionId) {
        router.push(`/report?session_id=${sessionId}`);
      } else {
        router.push("/");
      }
    }, totalDuration + 200); // slight buffer to show 100% progress

    return () => {
      clearInterval(messageInterval);
      clearInterval(progressInterval);
      clearTimeout(redirectTimeout);
    };
  }, [sessionId, router]);

  return (
    <div className="flex-1 flex flex-col items-center justify-center max-w-md w-full mx-auto px-6">
      {/* Animated SVG circle spinner */}
      <div className="relative flex items-center justify-center w-24 h-24 mb-10">
        <svg className="w-16 h-16 animate-spin text-purple-600" viewBox="0 0 24 24" fill="none">
          <circle
            className="opacity-10"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="3.5"
          />
          <path
            className="opacity-90"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
          />
        </svg>
        {/* Glow behind the spinner */}
        <div className="absolute inset-0 bg-purple-600/10 blur-xl rounded-full animate-pulse" />
      </div>

      {/* Cycle Message */}
      <h2 className="text-lg font-semibold text-white tracking-wide mb-3 min-h-[28px] text-center font-sans">
        {messages[messageIndex]}
      </h2>

      {/* Muted Subtext */}
      <p className="text-xs text-gray-500 mb-8 text-center font-sans">
        Our local AI engine is mapping facial contours using MediaPipe
      </p>

      {/* Thin Progress Bar */}
      <div className="w-full h-1 bg-[#161616] border border-[#222222]/45 rounded-full overflow-hidden">
        <div
          style={{ width: `${progress}%` }}
          className="h-full bg-purple-600 shadow-[0_0_10px_#9333ea] rounded-full transition-all duration-100 ease-linear"
        />
      </div>
    </div>
  );
}

export default function LoadingScreen() {
  return (
    <main className="min-h-screen flex flex-col bg-[#080808]">
      <Suspense fallback={
        <div className="flex-1 flex flex-col items-center justify-center">
          <div className="text-purple-600 text-sm font-sans">Loading environment...</div>
        </div>
      }>
        <LoadingContent />
      </Suspense>
    </main>
  );
}
