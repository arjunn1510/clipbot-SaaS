"use client";

import { useState, useEffect } from "react";
import Link from "next/link";

export default function Navbar() {
    const [scrolled, setScrolled] = useState(false);

    useEffect(() => {
        const onScroll = () => setScrolled(window.scrollY > 20);
        window.addEventListener("scroll", onScroll);
        return () => window.removeEventListener("scroll", onScroll);
    }, []);

    return (
        <nav
            className={`fixed top-0 left-0 right-0 z-50 transition-all duration-500 ${scrolled
                    ? "bg-[rgba(8,8,15,0.85)] backdrop-blur-xl border-b border-white/5 shadow-2xl shadow-black/50"
                    : "bg-transparent"
                }`}
        >
            <div className="max-w-7xl mx-auto flex justify-between items-center px-6 md:px-10 py-4">
                {/* Logo */}
                <Link href="/" className="flex items-center gap-2.5 group">
                    <div className="w-8 h-8 rounded-lg flex items-center justify-center bg-gradient-to-br from-cyan-400 to-violet-600 shadow-lg shadow-violet-500/30 group-hover:shadow-violet-500/50 transition-shadow duration-300">
                        <span className="text-white font-bold text-sm">⚡</span>
                    </div>
                    <span
                        className="text-xl font-bold tracking-tight"
                        style={{ fontFamily: "var(--font-outfit)" }}
                    >
                        <span className="gradient-text">Clip</span>
                        <span className="text-white">bot</span>
                    </span>
                </Link>

                {/* Nav Links */}
                <div className="hidden md:flex items-center gap-8">
                    {["Features", "How it Works", "Pricing"].map((item) => (
                        <a
                            key={item}
                            href={`#${item.toLowerCase().replace(/\s+/g, "-")}`}
                            className="relative text-sm text-gray-400 hover:text-white transition-colors duration-200 after:absolute after:left-0 after:-bottom-0.5 after:h-px after:w-0 after:bg-gradient-to-r after:from-cyan-400 after:to-violet-500 hover:after:w-full after:transition-all after:duration-300"
                        >
                            {item}
                        </a>
                    ))}
                </div>

                {/* CTA */}
                <div className="flex items-center gap-3">
                    <a
                        href="#upload"
                        className="hidden sm:inline-flex btn-primary items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-semibold text-white shadow-lg"
                    >
                        <span>Start Free</span>
                    </a>
                </div>
            </div>
        </nav>
    );
}