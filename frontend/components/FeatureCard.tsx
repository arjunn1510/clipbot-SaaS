import { ReactNode } from "react";

interface FeatureCardProps {
    icon: ReactNode;
    title: string;
    description: string;
    accentColor: string; // e.g. "cyan", "violet", "pink"
    delay?: number;
}

const colorMap: Record<string, { badge: string; border: string; text: string }> = {
    cyan: {
        badge: "bg-cyan-500/10 text-cyan-400 ring-1 ring-cyan-500/20",
        border: "border-cyan-500/10 hover:border-cyan-500/30",
        text: "text-cyan-400",
    },
    violet: {
        badge: "bg-violet-500/10 text-violet-400 ring-1 ring-violet-500/20",
        border: "border-violet-500/10 hover:border-violet-500/30",
        text: "text-violet-400",
    },
    pink: {
        badge: "bg-pink-500/10 text-pink-400 ring-1 ring-pink-500/20",
        border: "border-pink-500/10 hover:border-pink-500/30",
        text: "text-pink-400",
    },
};

export default function FeatureCard({
    icon,
    title,
    description,
    accentColor,
    delay = 0,
}: FeatureCardProps) {
    const colors = colorMap[accentColor] ?? colorMap.violet;

    return (
        <div
            className={`card-glow group relative bg-[#0d0d1e]/80 border ${colors.border} rounded-2xl p-8 backdrop-blur-sm animate-fade-up`}
            style={{ animationDelay: `${delay}ms` }}
        >
            {/* Top glow accent */}
            <div
                className="absolute top-0 left-0 right-0 h-px rounded-full opacity-0 group-hover:opacity-100 transition-opacity duration-500"
                style={{
                    background: `linear-gradient(90deg, transparent, var(--accent, rgba(123,95,255,0.6)), transparent)`,
                }}
            />

            <div className="mb-5">
                <div className={`inline-flex p-3 rounded-xl ${colors.badge}`}>
                    <span className="text-2xl">{icon}</span>
                </div>
            </div>

            <h3 className={`text-lg font-semibold mb-3 ${colors.text}`}>{title}</h3>
            <p className="text-gray-400 text-sm leading-relaxed">{description}</p>
        </div>
    );
}
