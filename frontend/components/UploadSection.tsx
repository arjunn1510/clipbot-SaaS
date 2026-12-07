"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import ProgressTracker from "@/components/ProgressTracker";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

export default function UploadSection() {
  const [ytUrl, setYtUrl] = useState("");
  const [ytError, setYtError] = useState("");

  const [generating, setGenerating] = useState(false);
  const [done, setDone] = useState(false);
  const [jobId, setJobId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const [jobData, setJobData] = useState<{
    progress: number;
    current_stage: string;
    stages: Record<string, string>;
  } | null>(null);

  const YT_REGEX =
    /^(https?:\/\/)?(www\.)?(youtube\.com\/(watch\?v=|shorts\/|embed\/)|youtu\.be\/)[\w-]{11}/;

  const isValidYoutubeUrl = (url: string) => YT_REGEX.test(url.trim());

  const canGenerate = isValidYoutubeUrl(ytUrl);

  // ────────────────────────────────────────────────
  // POLLING
  // ────────────────────────────────────────────────
  const pollStatus = async (id: string) => {
    try {
      const res = await fetch(`${API_URL}/status/${id}`);
      if (!res.ok) throw new Error(`status ${res.status}`);
      const data = await res.json();

      setJobData({
        progress: data.progress || 0,
        current_stage: data.current_stage || "",
        stages: data.stages || {},
      });

      if (data.status === "completed") {
        setGenerating(false);
        setDone(true);
      } else if (data.status === "failed") {
        setGenerating(false);
        setError(data.error || "Processing failed.");
      } else {
        setTimeout(() => pollStatus(id), 2000);
      }
    } catch {
      setGenerating(false);
      setError("Error checking status.");
    }
  };

  // ────────────────────────────────────────────────
  // GENERATE
  // ────────────────────────────────────────────────
  const handleGenerate = async () => {
    if (!canGenerate || generating) return;

    if (!isValidYoutubeUrl(ytUrl)) {
      setYtError("Please enter a valid YouTube URL.");
      return;
    }

    setGenerating(true);
    setDone(false);
    setError(null);
    setJobData(null);

    try {
      const response = await fetch(`${API_URL}/create-reel`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ url: ytUrl.trim() }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error("Failed to start reel creation.");
      }

      setJobId(data.job_id);
      pollStatus(data.job_id);
    } catch (err) {
      setGenerating(false);
      setError(err instanceof Error ? err.message : "Something went wrong.");
    }
  };

  // ────────────────────────────────────────────────
  // RESET STATE (Generate Another)
  // ────────────────────────────────────────────────
  const resetState = () => {
    setDone(false);
    setGenerating(false);
    setJobId(null);
    setJobData(null);
    setYtUrl("");
    setError(null);
  };

  return (
    <section id="upload" className="py-28 px-6 relative">
      <div className="max-w-2xl mx-auto relative z-10">

        {/* Heading */}
        <div className="text-center mb-10">
          <h2 className="text-4xl md:text-5xl font-extrabold gradient-text">
            Generate Highlights
          </h2>
          <p className="mt-3 text-gray-400 text-sm">
            Paste a YouTube link — we handle the rest.
          </p>
        </div>

        {/* Input */}
        <div className="space-y-4">
          <input
            type="url"
            value={ytUrl}
            onChange={(e) => {
              setYtUrl(e.target.value);
              setYtError("");
              setDone(false);
            }}
            placeholder="https://www.youtube.com/watch?v=..."
            className="w-full bg-white/10 border border-white/20 rounded-2xl px-5 py-5 text-white"
          />

          {ytError && (
            <p className="text-xs text-red-400">⚠ {ytError}</p>
          )}
        </div>

        {/* Buttons */}
        <div className="mt-6 space-y-4">

          {/* While Processing */}
          {generating && (
            <motion.button
              disabled
              className="w-full btn-primary py-5 rounded-2xl text-base font-bold opacity-70 cursor-not-allowed"
            >
              Processing...
            </motion.button>
          )}

          {/* When Completed */}
          {done && jobId && (
            <>
              <button
                onClick={() =>
                  (window.location.href = `${API_URL}/download-all/${jobId}`)
                }
                className="w-full bg-emerald-600 hover:bg-emerald-500 py-5 rounded-2xl font-semibold"
              >
                Download All Reels
              </button>

              <button
                onClick={resetState}
                className="w-full bg-white/10 hover:bg-white/20 py-5 rounded-2xl font-semibold text-white"
              >
                Generate Another Highlight
              </button>
            </>
          )}

          {/* Default State */}
          {!generating && !done && (
            <motion.button
              onClick={handleGenerate}
              disabled={!canGenerate}
              className="w-full btn-primary py-5 rounded-2xl text-base font-bold"
            >
              Generate Highlights
            </motion.button>
          )}

          {/* Error */}
          {error && (
            <p className="text-center text-red-400 text-sm">
              ⚠ {error}
            </p>
          )}
        </div>

        {/* Progress Tracker */}
        {generating && jobData && (
          <ProgressTracker
            progress={jobData.progress}
            currentStage={jobData.current_stage}
            stages={jobData.stages}
          />
        )}

      </div>
    </section>
  );
}