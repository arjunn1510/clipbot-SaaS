"use client";

import React, { useEffect, useState } from "react";

type Props = {
  progress: number;
  currentStage: string;
  stages: Record<string, string>;
};

const stageLabels: Record<string, string> = {
  download: "Downloading Video",
  extract_audio: "Extracting Audio",
  transcribe: "Transcribing",
  rank: "Ranking Clips",
  cut: "Cutting Clips",
  commentary: "Generating Commentary",
  tts: "Generating Voiceover",
  mix: "Mixing Audio & Video",
  finalize: "Finalizing Reels",
};

export default function ProgressTracker({
  progress,
  currentStage,
}: Props) {
  const [startTime] = useState(Date.now());
  const [eta, setEta] = useState<number | null>(null);

  useEffect(() => {
    if (progress > 0 && progress < 100) {
      const elapsed = (Date.now() - startTime) / 1000;
      const estimatedTotal = elapsed / (progress / 100);
      const remaining = Math.max(0, Math.round(estimatedTotal - elapsed));
      setEta(remaining);
    } else if (progress === 100) {
      setEta(0);
    }
  }, [progress, startTime]);

  const formatETA = (seconds: number) => {
    if (seconds < 60) return `${seconds}s`;
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}m ${secs}s`;
  };

  return (
    <div className="w-full max-w-2xl mx-auto mt-8">
      
      {/* Progress Bar Only */}
      <div className="relative w-full h-6 bg-white/10 rounded-full overflow-hidden">
        <div
          className="h-full bg-gradient-to-r from-green-400 to-emerald-500 transition-all duration-500 ease-in-out"
          style={{ width: `${progress}%` }}
        />

        {/* Center Stage */}
        <div className="absolute inset-0 flex items-center justify-center text-xs font-semibold text-white">
          {stageLabels[currentStage] || "Processing..."}
        </div>

        {/* Percentage */}
        <div className="absolute right-3 top-1/2 -translate-y-1/2 text-xs font-bold text-white">
          {progress}%
        </div>
      </div>

      {/* ETA */}
      {eta !== null && progress < 100 && (
        <div className="text-center text-xs text-gray-400 mt-2">
          Estimated time remaining: {formatETA(eta)}
        </div>
      )}
    </div>
  );
}