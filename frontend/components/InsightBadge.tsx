"use client";

interface InsightBadgeProps {
  text: string;
  type: "strength" | "improvement";
}

export default function InsightBadge({ text, type }: InsightBadgeProps) {
  const isStrength = type === "strength";
  
  return (
    <div
      className={`flex items-start gap-2.5 p-3 rounded-lg border text-sm font-sans transition-all duration-300 ${
        isStrength
          ? "bg-green-950/20 text-green-400 border-green-900/50 hover:bg-green-950/30"
          : "bg-amber-950/20 text-amber-400 border-amber-900/50 hover:bg-amber-950/30"
      }`}
    >
      <span className="mt-0.5 flex-shrink-0">
        {isStrength ? (
          // Success/Check mark Icon
          <svg className="w-4 h-4 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
          </svg>
        ) : (
          // Warning/Alert Icon
          <svg className="w-4 h-4 text-amber-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        )}
      </span>
      <span className="leading-relaxed text-gray-200">{text}</span>
    </div>
  );
}
