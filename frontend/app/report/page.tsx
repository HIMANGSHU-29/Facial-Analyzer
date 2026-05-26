"use client";

import { useEffect, useState, useRef, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import html2canvas from "html2canvas";
import { getReport } from "../../lib/api";
import ScoreBar from "../../components/ScoreBar";
import InsightBadge from "../../components/InsightBadge";
import SuggestionCard from "../../components/SuggestionCard";

interface ReportData {
  session_id: string;
  image_url: string;
  face_shape: string;
  age_range: string;
  symmetry: number;
  scores: {
    jawline: number;
    eye_alignment: number;
    nose_proportion: number;
    lip_shape: number;
    brow_shape: number;
    facial_harmony: number;
    skin_clarity: number;
    overall: number;
  };
  insights: {
    strengths: string[];
    improvements: string[];
    hairstyle: string;
    skincare: string;
    grooming: string;
  };
}

function ReportContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const sessionId = searchParams.get("session_id");
  const reportRef = useRef<HTMLDivElement>(null);

  const [report, setReport] = useState<ReportData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isDownloading, setIsDownloading] = useState(false);

  useEffect(() => {
    if (!sessionId) {
      setError("No session ID provided.");
      setLoading(false);
      return;
    }

    const fetchReport = async () => {
      try {
        const data = await getReport(sessionId);
        setReport(data);
      } catch (err: any) {
        console.error(err);
        setError("Failed to load report. Please try again.");
      } finally {
        setLoading(false);
      }
    };

    fetchReport();
  }, [sessionId]);

  const handleDownload = async () => {
    if (!reportRef.current || !report) return;
    setIsDownloading(true);
    
    try {
      // Small delay to ensure rendering is complete
      await new Promise((resolve) => setTimeout(resolve, 300));
      
      const canvas = await html2canvas(reportRef.current, {
        useCORS: true,
        backgroundColor: "#080808",
        scale: 2, // High resolution
        logging: false,
      });

      const imgData = canvas.toDataURL("image/png");
      const link = document.createElement("a");
      link.download = `AURA_AI_Report_${report.face_shape}_${report.scores.overall}.png`;
      link.href = imgData;
      link.click();
    } catch (err) {
      console.error("Export failed:", err);
      alert("Failed to export report as PNG. Please try again.");
    } finally {
      setIsDownloading(false);
    }
  };

  const handleShare = async () => {
    if (!report) return;

    if (navigator.share && reportRef.current) {
      try {
        const canvas = await html2canvas(reportRef.current, {
          useCORS: true,
          backgroundColor: "#080808",
          scale: 2,
          logging: false,
        });

        canvas.toBlob(async (blob) => {
          if (!blob) return;
          const file = new File([blob], "aura_report.png", { type: "image/png" });
          try {
            await navigator.share({
              files: [file],
              title: "My AURA AI Facial Beauty Report",
              text: `My overall facial aesthetic score is ${report.scores.overall}! Face shape: ${report.face_shape}. Check your symmetry too!`,
            });
          } catch (shareErr) {
            console.log("Share cancelled or failed", shareErr);
          }
        }, "image/png");
      } catch (err) {
        console.error("Error preparing share:", err);
        alert("Could not share report. Try downloading and sharing the image!");
      }
    } else {
      alert("Direct sharing is not supported on this browser. Use 'Download Report' instead!");
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-6">
        <svg className="animate-spin h-8 w-8 text-purple-600 mb-4" fill="none" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
        <span className="text-sm text-gray-400 font-sans">Retrieving your analysis...</span>
      </div>
    );
  }

  if (error || !report) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center p-6 text-center max-w-sm mx-auto">
        <div className="w-12 h-12 bg-red-950/30 border border-red-900/40 rounded-full flex items-center justify-center mb-4">
          <svg className="w-6 h-6 text-red-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
        </div>
        <h3 className="text-lg font-bold text-white mb-2 font-outfit">Analysis Error</h3>
        <p className="text-sm text-gray-400 mb-6 font-sans">{error || "Could not load report."}</p>
        <button
          onClick={() => router.push("/")}
          className="px-6 py-2.5 bg-[#161616] border border-[#222222] rounded-full text-xs font-semibold text-white hover:bg-[#202020] transition-colors"
        >
          Return to Upload
        </button>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col items-center py-6 px-4">
      {/* Printable Report Wrapper - centered, mobile first (420px max) */}
      <div
        ref={reportRef}
        className="w-full max-w-[420px] bg-[#080808] border border-[#161616] rounded-3xl p-6 shadow-2xl relative overflow-hidden animate-slide-up"
      >
        {/* Decorative subtle background glows in PNG export */}
        <div className="absolute -top-12 -left-12 w-48 h-48 bg-purple-900/10 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute -bottom-12 -right-12 w-48 h-48 bg-indigo-900/10 rounded-full blur-3xl pointer-events-none" />

        {/* TOP SECTION: Card with circular Profile Photo */}
        <div className="flex flex-col items-center text-center mt-2 mb-8">
          <span className="text-[10px] font-bold text-purple-500 uppercase tracking-widest mb-4 font-outfit">
            AURA AI REPORT
          </span>
          <div className="relative w-[120px] h-[120px] rounded-full border-3 border-purple-600 p-0.5 overflow-hidden shadow-lg shadow-purple-950/20 mb-4">
            <img
              src={report.image_url}
              alt="Analyzed Selfie"
              className="w-full h-full object-cover rounded-full"
              crossOrigin="anonymous"
            />
          </div>
          <div className="text-4xl font-black text-white font-mono tracking-tight leading-none mb-1">
            {report.scores.overall.toFixed(1)}
          </div>
          <div className="text-[10px] uppercase font-bold text-gray-500 tracking-wider mb-6">
            Overall Aesthetic Score
          </div>

          {/* Stat Chips Row */}
          <div className="grid grid-cols-3 gap-2 w-full">
            <div className="bg-[#111111] border border-[#222222] rounded-xl py-2.5 px-1.5 flex flex-col">
              <span className="text-[9px] uppercase font-bold text-gray-500 tracking-wide mb-0.5">Face Shape</span>
              <span className="text-xs font-semibold text-purple-400 font-sans truncate">{report.face_shape}</span>
            </div>
            <div className="bg-[#111111] border border-[#222222] rounded-xl py-2.5 px-1.5 flex flex-col">
              <span className="text-[9px] uppercase font-bold text-gray-500 tracking-wide mb-0.5">Age Range</span>
              <span className="text-xs font-semibold text-purple-400 font-sans">{report.age_range}</span>
            </div>
            <div className="bg-[#111111] border border-[#222222] rounded-xl py-2.5 px-1.5 flex flex-col">
              <span className="text-[9px] uppercase font-bold text-gray-500 tracking-wide mb-0.5">Symmetry</span>
              <span className="text-xs font-semibold text-purple-400 font-sans">{report.symmetry.toFixed(0)}%</span>
            </div>
          </div>
        </div>

        {/* SCORES SECTION: Feature Analysis */}
        <div className="mb-8">
          <h3 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4 font-outfit border-b border-[#1f1f1f] pb-2">
            Feature Analysis
          </h3>
          <div className="space-y-1">
            <ScoreBar label="Jawline" score={report.scores.jawline} delay={100} />
            <ScoreBar label="Eye Alignment" score={report.scores.eye_alignment} delay={250} />
            <ScoreBar label="Nose Proportion" score={report.scores.nose_proportion} delay={400} />
            <ScoreBar label="Lip Shape" score={report.scores.lip_shape} delay={550} />
            <ScoreBar label="Brow Shape" score={report.scores.brow_shape} delay={700} />
            <ScoreBar label="Facial Harmony" score={report.scores.facial_harmony} delay={850} />
            <ScoreBar label="Skin Clarity" score={report.scores.skin_clarity} delay={1000} />
          </div>
        </div>

        {/* INSIGHTS SECTION: Strengths & Improvements */}
        <div className="mb-8">
          <h3 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4 font-outfit border-b border-[#1f1f1f] pb-2">
            AI Insights
          </h3>
          <div className="space-y-3">
            {/* Strengths */}
            {report.insights.strengths.map((str, idx) => (
              <InsightBadge key={`str-${idx}`} text={str} type="strength" />
            ))}
            {/* Improvements */}
            {report.insights.improvements.map((imp, idx) => (
              <InsightBadge key={`imp-${idx}`} text={imp} type="improvement" />
            ))}
          </div>
        </div>

        {/* SUGGESTIONS SECTION: Hairstyle, Skincare, Grooming */}
        <div className="mb-2">
          <h3 className="text-xs font-bold text-gray-400 uppercase tracking-widest mb-4 font-outfit border-b border-[#1f1f1f] pb-2">
            Personalised Suggestions
          </h3>
          {/* Scrollable horizontal row on mobile, full width flex stack on small screens if fit */}
          <div className="flex gap-3 overflow-x-auto pb-4 md:flex-col md:overflow-x-visible md:pb-0 scroll-smooth">
            <SuggestionCard
              icon="scissors"
              title="Hairstyle"
              text={report.insights.hairstyle}
            />
            <SuggestionCard
              icon="droplet"
              title="Skincare"
              text={report.insights.skincare}
            />
            <SuggestionCard
              icon="sparkle"
              title="Grooming"
              text={report.insights.grooming}
            />
          </div>
        </div>
      </div>

      {/* EXPORT SECTION: Action Buttons (kept outside print-area to look clean, or included if preferred. Outside is typical) */}
      <div className="w-full max-w-[420px] mt-6 flex flex-col gap-3">
        <button
          onClick={handleDownload}
          disabled={isDownloading}
          className="w-full py-3.5 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white font-semibold text-sm tracking-wide rounded-full shadow-lg shadow-purple-950/20 hover:shadow-purple-900/35 transition-all duration-300 flex items-center justify-center gap-2 cursor-pointer"
        >
          {isDownloading ? (
            <>
              <svg className="animate-spin h-4 w-4 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              <span>Exporting PNG...</span>
            </>
          ) : (
            <>
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4" />
              </svg>
              <span>Download Report</span>
            </>
          )}
        </button>

        <button
          onClick={handleShare}
          className="w-full py-3.5 bg-[#080808] text-purple-400 font-semibold text-sm tracking-wide rounded-full border border-purple-900/50 hover:bg-[#111111] hover:border-purple-800 transition-all duration-300 flex items-center justify-center gap-2 cursor-pointer"
        >
          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M8.684 10.742l4.63-2.315M8.684 13.258l4.63 2.315M17.4 8.25a2.25 2.25 0 11-4.5 0 2.25 2.25 0 014.5 0zm0 7.5a2.25 2.25 0 11-4.5 0 2.25 2.25 0 014.5 0zM7.4 12a2.25 2.25 0 11-4.5 0 2.25 2.25 0 014.5 0z" />
          </svg>
          <span>Share to Instagram / Socials</span>
        </button>

        <button
          onClick={() => router.push("/")}
          className="w-full py-2.5 text-xs text-gray-500 hover:text-white transition-colors text-center mt-2"
        >
          ← Analyze Another Photo
        </button>
      </div>
    </div>
  );
}

export default function ReportScreen() {
  return (
    <main className="min-h-screen flex flex-col bg-[#080808]">
      <Suspense fallback={
        <div className="flex-1 flex flex-col items-center justify-center">
          <svg className="animate-spin h-8 w-8 text-purple-600 mb-4" fill="none" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
          </svg>
          <span className="text-sm text-gray-400 font-sans">Loading report view...</span>
        </div>
      }>
        <ReportContent />
      </Suspense>
    </main>
  );
}
