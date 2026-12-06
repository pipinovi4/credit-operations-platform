import React from "react";

export function FieldCard({
                              label,
                              children,
                              onClick,
                              className = "",
                          }: {
    label: string;
    children: React.ReactNode;
    onClick?: () => void;
    className?: string;
}) {
    return (
        <div
            className={
                "rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 hover:border-[#E5E9F9] transition " +
                (onClick ? "cursor-pointer " : "cursor-default ") +
                className
            }
            onClick={onClick}
        >
            <div className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold mb-1">
                {label}
            </div>
            {children}
        </div>
    );
}