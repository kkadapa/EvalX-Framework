import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export function GlassCard({ children, className, ...props }) {
    return (
        <div
            className={twMerge(
                "relative overflow-hidden rounded-2xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl transition-all duration-300 hover:bg-white/10 hover:shadow-2xl hover:shadow-purple-500/10",
                className
            )}
            {...props}
        >
            <div className="absolute -left-10 -top-10 h-32 w-32 rounded-full bg-purple-500/20 blur-3xl" />
            <div className="absolute -bottom-10 -right-10 h-32 w-32 rounded-full bg-blue-500/20 blur-3xl" />
            <div className="relative z-10">
                {children}
            </div>
        </div>
    );
}
