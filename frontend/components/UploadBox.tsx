"use client";

import { useState } from "react";

export default function UploadBox() {
    const [file, setFile] = useState<File | null>(null);

    return (
        <div className="bg-[#1a1a24] p-8 rounded-2xl glow text-center">
            <input
                type="file"
                accept="video/*"
                onChange={(e) => setFile(e.target.files?.[0] || null)}
                className="mb-4"
            />

            {file && (
                <p className="text-sm text-gray-400 mb-4">
                    Selected: {file.name}
                </p>
            )}

            <button className="px-6 py-3 bg-cyan-500 rounded-xl hover:bg-cyan-600 transition font-semibold">
                Generate Highlights
            </button>
        </div>
    );
}