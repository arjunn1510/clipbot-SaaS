export default function HeroBackground() {
    return (
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
            {/* Dot grid texture */}
            <div className="absolute inset-0 dot-grid opacity-60" />

            {/* Radial vignette */}
            <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_30%,#08080f_80%)]" />

            {/* Blob 1 — Cyan */}
            <div
                className="animate-blob-1 absolute top-[-10%] left-[10%] w-[600px] h-[600px] rounded-full opacity-20"
                style={{
                    background:
                        "radial-gradient(circle, rgba(0,240,255,0.8) 0%, transparent 70%)",
                    filter: "blur(80px)",
                }}
            />

            {/* Blob 2 — Violet */}
            <div
                className="animate-blob-2 absolute top-[10%] right-[5%] w-[500px] h-[500px] rounded-full opacity-20"
                style={{
                    background:
                        "radial-gradient(circle, rgba(123,95,255,0.9) 0%, transparent 70%)",
                    filter: "blur(80px)",
                }}
            />

            {/* Blob 3 — Pink */}
            <div
                className="animate-blob-3 absolute bottom-[-5%] left-[30%] w-[450px] h-[450px] rounded-full opacity-15"
                style={{
                    background:
                        "radial-gradient(circle, rgba(255,60,172,0.7) 0%, transparent 70%)",
                    filter: "blur(90px)",
                }}
            />

            {/* Horizontal glow line */}
            <div
                className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[900px] h-[1px] opacity-20"
                style={{
                    background:
                        "linear-gradient(90deg, transparent, rgba(0,240,255,0.6), rgba(123,95,255,0.6), transparent)",
                }}
            />
        </div>
    );
}
