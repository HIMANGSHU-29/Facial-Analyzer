"use client";

interface SuggestionCardProps {
  icon: "scissors" | "droplet" | "sparkle" | string;
  title: string;
  text: string;
}

export default function SuggestionCard({ icon, title, text }: SuggestionCardProps) {
  // Map icon names to custom premium SVG icons
  const renderIcon = () => {
    switch (icon.toLowerCase()) {
      case "scissors":
        return (
          <svg className="w-5 h-5 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M14.121 14.121L19 19m-7-7l7-7m-7 7l-2.879 2.879M12 12L9.121 9.121m0 5.758a3 3 0 11-4.243-4.243 3 3 0 014.243 4.243zm0-5.758a3 3 0 11-4.243-4.243 3 3 0 014.243 4.243z" />
          </svg>
        );
      case "droplet":
        return (
          <svg className="w-5 h-5 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z" />
          </svg>
        );
      case "sparkle":
      default:
        return (
          <svg className="w-5 h-5 text-purple-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M5 3v4M3 5h4M6 17v4m-2-2h4m5-16l2.286 6.857L21 12l-5.714 2.143L13 21l-2.286-6.857L5 12l5.714-2.143L13 3z" />
          </svg>
        );
    }
  };

  return (
    <div className="flex-shrink-0 w-[260px] md:w-full bg-[#111111] border border-[#222222] rounded-xl p-5 hover:border-purple-900/40 hover:bg-[#131313] transition-all duration-300 group">
      <div className="flex items-center gap-3 mb-3">
        <div className="flex items-center justify-center w-9 h-9 bg-purple-950/40 border border-purple-900/30 rounded-lg group-hover:bg-purple-900/30 group-hover:border-purple-800/40 transition-colors duration-300">
          {renderIcon()}
        </div>
        <h4 className="text-sm font-semibold text-white font-sans tracking-wide">{title}</h4>
      </div>
      <p className="text-xs leading-relaxed text-gray-400">{text}</p>
    </div>
  );
}
