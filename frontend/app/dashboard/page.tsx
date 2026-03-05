"use client";

import Navbar from "@/components/navbar";
import HeroBackground from "@/components/HeroBackground";
import FeatureCard from "@/components/FeatureCard";
import UploadSection, { UploadResult } from "@/components/UploadSection";
import { motion, Variants } from "framer-motion";

// Typed animation variants
const fadeUp: Variants = {
    hidden: { opacity: 0, y: 40 },
    visible: {
        opacity: 1,
        y: 0,
        transition: { duration: 0.7, ease: "easeOut" as const },
    },
};

const stagger: Variants = {
    hidden: {},
    visible: { transition: { staggerChildren: 0.12 } },
};

const cardVariant: Variants = {
    hidden: { opacity: 0, y: 30 },
    visible: {
        opacity: 1,
        y: 0,
        transition: { duration: 0.6, ease: "easeOut" as const },
    },
};

// Helper returns a properly typed variant object per element
const fadeUpDelay = (delay: number): Variants => ({
    hidden: { opacity: 0, y: 40 },
    visible: {
        opacity: 1,
        y: 0,
        transition: { duration: 0.7, ease: "easeOut" as const, delay },
    },
});

export default function Dashboard() {
    const handleUploadResult = (result: UploadResult) => {
        // Hook into your API here
        console.log("Clipbot result →", result);
    };

    return (
        <div className="min-h-screen bg-[#08080f] text-white overflow-x-hidden">
            <Navbar />

            {/* ── HERO SECTION ──────────────────────────── */}
            <section className="relative min-h-screen flex items-center justify-center px-6 pt-24 pb-20">
                <HeroBackground />

                <div className="relative z-10 max-w-5xl mx-auto text-center">
                    {/* Badge */}
                    <motion.div
                        variants={fadeUpDelay(0)}
                        initial="hidden"
                        animate="visible"
                        className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full border border-violet-500/30 bg-violet-500/10 text-violet-300 text-sm font-medium mb-8 backdrop-blur-sm"
                    >
                        <span className="inline-block w-1.5 h-1.5 rounded-full bg-cyan-400 animate-pulse" />
                        AI-Powered · Real-Time Highlights
                    </motion.div>

                    {/* Headline */}
                    <motion.h1
                        variants={fadeUpDelay(0.1)}
                        initial="hidden"
                        animate="visible"
                        className="text-6xl sm:text-7xl md:text-8xl font-extrabold leading-[1.05] tracking-tight mb-6"
                        style={{ fontFamily: "var(--font-outfit)" }}
                    >
                        Turn Matches
                        <br />
                        <span className="gradient-text">Into Moments.</span>
                    </motion.h1>

                    {/* Subheading */}
                    <motion.p
                        variants={fadeUpDelay(0.22)}
                        initial="hidden"
                        animate="visible"
                        className="text-lg md:text-xl text-gray-400 max-w-2xl mx-auto mb-12 leading-relaxed"
                    >
                        Clipbot uses computer vision to automatically detect goals,
                        celebrations, and key plays — then generates social-ready highlight
                        reels in seconds.
                    </motion.p>

                    {/* CTA Buttons */}
                    <motion.div
                        variants={fadeUpDelay(0.34)}
                        initial="hidden"
                        animate="visible"
                        className="flex flex-wrap items-center justify-center gap-4"
                    >
                        {/* Primary */}
                        <a
                            href="#upload"
                            className="btn-primary group relative flex items-center gap-2.5 px-8 py-4 rounded-2xl text-base font-semibold text-white shadow-2xl shadow-violet-500/20 glow-purple"
                        >
                            <span>⚡</span>
                            <span>Generate Highlights</span>
                            <svg
                                className="w-4 h-4 group-hover:translate-x-1 transition-transform duration-200"
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                                strokeWidth={2}
                            >
                                <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
                            </svg>
                        </a>

                        {/* Secondary */}
                        <a
                            href="#features"
                            className="group flex items-center gap-2.5 px-8 py-4 rounded-2xl text-base font-semibold text-gray-300 border border-white/10 hover:border-white/20 hover:text-white hover:bg-white/5 transition-all duration-300 backdrop-blur-sm"
                        >
                            <span>▶</span>
                            <span>See Demo</span>
                        </a>
                    </motion.div>

                    {/* Social proof strip */}
                    <motion.div
                        variants={fadeUpDelay(0.46)}
                        initial="hidden"
                        animate="visible"
                        className="mt-16 flex flex-wrap items-center justify-center gap-6 text-xs text-gray-600"
                    >
                        {["No credit card required", "Export in 60s", "Works with any match footage"].map(
                            (item) => (
                                <span key={item} className="flex items-center gap-1.5">
                                    <span className="text-cyan-500">✓</span>
                                    {item}
                                </span>
                            )
                        )}
                    </motion.div>
                </div>

                {/* Bottom fade */}
                <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-[#08080f] to-transparent pointer-events-none" />
            </section>

            {/* ── FEATURES SECTION ──────────────────────── */}
            <section id="features" className="relative py-28 px-6">
                <div className="max-w-6xl mx-auto">
                    <motion.div
                        variants={fadeUp}
                        initial="hidden"
                        whileInView="visible"
                        viewport={{ once: true, margin: "-80px" }}
                        className="text-center mb-16"
                    >
                        <span className="inline-block text-xs font-semibold tracking-widest text-violet-400 uppercase mb-4">
                            Why Clipbot
                        </span>
                        <h2
                            className="text-4xl md:text-5xl font-extrabold gradient-text"
                            style={{ fontFamily: "var(--font-outfit)" }}
                        >
                            Everything you need.
                            <br />
                            Nothing you don&apos;t.
                        </h2>
                    </motion.div>

                    <motion.div
                        variants={stagger}
                        initial="hidden"
                        whileInView="visible"
                        viewport={{ once: true, margin: "-60px" }}
                        className="grid md:grid-cols-3 gap-6"
                    >
                        {[
                            {
                                icon: "🎯",
                                title: "Smart Goal Detection",
                                description:
                                    "Computer vision identifies goals, saves, big chances, and celebrations automatically — no manual tagging ever.",
                                accentColor: "cyan",
                            },
                            {
                                icon: "📱",
                                title: "Social Media Ready",
                                description:
                                    "Auto-exports vertical (9:16) and horizontal (16:9) formats, optimised for Reels, Shorts, and TikTok.",
                                accentColor: "violet",
                            },
                            {
                                icon: "🤖",
                                title: "Fully Automated",
                                description:
                                    "Upload your match. Clipbot handles cutting, music sync, and formatting automatically in the background.",
                                accentColor: "pink",
                            },
                        ].map((feat) => (
                            <motion.div key={feat.title} variants={cardVariant}>
                                <FeatureCard
                                    icon={feat.icon}
                                    title={feat.title}
                                    description={feat.description}
                                    accentColor={feat.accentColor}
                                />
                            </motion.div>
                        ))}
                    </motion.div>

                    {/* Secondary features row */}
                    <motion.div
                        variants={stagger}
                        initial="hidden"
                        whileInView="visible"
                        viewport={{ once: true, margin: "-60px" }}
                        className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4"
                    >
                        {[
                            { icon: "⚡", label: "60-second export" },
                            { icon: "🎵", label: "Music sync" },
                            { icon: "🌐", label: "Multi-platform" },
                            { icon: "🏆", label: "Pro quality" },
                        ].map((item) => (
                            <motion.div
                                key={item.label}
                                variants={cardVariant}
                                className="flex items-center gap-3 bg-white/[0.03] border border-white/5 rounded-xl px-4 py-3 text-sm text-gray-400 hover:text-white hover:bg-white/5 transition-all duration-200 cursor-default"
                            >
                                <span className="text-lg">{item.icon}</span>
                                {item.label}
                            </motion.div>
                        ))}
                    </motion.div>
                </div>
            </section>

            {/* ── HOW IT WORKS ──────────────────────────── */}
            <section id="how-it-works" className="py-24 px-6 relative">
                <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,rgba(123,95,255,0.05)_0%,transparent_70%)] pointer-events-none" />
                <div className="max-w-4xl mx-auto">
                    <motion.div
                        variants={fadeUp}
                        initial="hidden"
                        whileInView="visible"
                        viewport={{ once: true }}
                        className="text-center mb-16"
                    >
                        <span className="inline-block text-xs font-semibold tracking-widest text-cyan-400 uppercase mb-4">
                            How it works
                        </span>
                        <h2
                            className="text-4xl md:text-5xl font-extrabold gradient-text"
                            style={{ fontFamily: "var(--font-outfit)" }}
                        >
                            Three steps to viral.
                        </h2>
                    </motion.div>

                    <motion.div
                        variants={stagger}
                        initial="hidden"
                        whileInView="visible"
                        viewport={{ once: true }}
                        className="grid md:grid-cols-3 gap-8"
                    >
                        {[
                            {
                                step: "01",
                                title: "Upload Match",
                                desc: "Drop in any football match video. We support MP4, MOV, AVI and more.",
                            },
                            {
                                step: "02",
                                title: "AI Analyses",
                                desc: "Our model scans every frame for goals, celebrations, and key moments.",
                            },
                            {
                                step: "03",
                                title: "Export Highlights",
                                desc: "Download polished highlight reels ready for YouTube, Reels, or TikTok.",
                            },
                        ].map((s) => (
                            <motion.div
                                key={s.step}
                                variants={cardVariant}
                                className="relative text-center group"
                            >
                                <div className="text-5xl font-extrabold mb-4 gradient-text opacity-30 group-hover:opacity-60 transition-opacity duration-300">
                                    {s.step}
                                </div>
                                <h3 className="text-lg font-semibold text-white mb-2">{s.title}</h3>
                                <p className="text-sm text-gray-500 leading-relaxed">{s.desc}</p>
                                {s.step !== "03" && (
                                    <div className="hidden md:block absolute top-8 -right-4 text-gray-700 text-xl">
                                        →
                                    </div>
                                )}
                            </motion.div>
                        ))}
                    </motion.div>
                </div>
            </section>

            {/* ── UPLOAD SECTION ────────────────────────── */}
            <UploadSection onGenerate={handleUploadResult} />

            {/* ── FOOTER ────────────────────────────────── */}
            <footer className="border-t border-white/5 py-12 px-6">
                <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
                    <span className="text-xl font-bold" style={{ fontFamily: "var(--font-outfit)" }}>
                        <span className="gradient-text">Clip</span>
                        <span className="text-white">bot</span>
                    </span>
                    <p className="text-xs text-gray-700">
                        © {new Date().getFullYear()} Clipbot. All rights reserved.
                    </p>
                    <div className="flex gap-6 text-xs text-gray-600">
                        <a href="#" className="hover:text-gray-400 transition-colors">Privacy</a>
                        <a href="#" className="hover:text-gray-400 transition-colors">Terms</a>
                        <a href="#" className="hover:text-gray-400 transition-colors">Contact</a>
                    </div>
                </div>
            </footer>
        </div>
    );
}
