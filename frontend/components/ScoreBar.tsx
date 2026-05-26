"use client";

import { useEffect, useState } from "react";

interface ScoreBarProps {
  label: string;
  score: number;
  delay?: number;
}

export default function ScoreBar({ label, score, delay = 0 }: ScoreBarProps) {
  const [width, setWidth] = useState(0);

  useEffect(() => {
    const timer = setTimeout(() => {
      // Map 0-10 score to percentage (0% - 100%)
      setWidth((score / 10) * 100);
    }, delay);

    return () => clearTimeout(timer);
  }, [score, delay]);

  return (
    <div className="w-full mb-4">
      <div className="flex justify-between items-center mb-1.5">
        <span className="text-sm font-medium text-gray-300 font-sans">{label}</span>
        <span className="text-sm font-semibold text-purple-400 font-mono">{score.toFixed(1)}</span>
      </div>
      <div className="w-full h-2 bg-[#222222] rounded-full overflow-hidden">
        <div
          style={{ width: `${width}%` }}
          className="h-full bg-gradient-to-r from-purple-600 to-purple-500 rounded-full transition-all duration-1000 ease-out"
        />
      </div>
    </div>
  );
}
