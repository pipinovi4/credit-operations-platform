/* BanksEditModal.tsx */
'use client';

import React from "react";
import {createPortal} from "react-dom";
import {AnimatePresence, motion} from "framer-motion";
import {X, Landmark} from "lucide-react";
import clsx from "clsx";

type Props = {
    open: boolean;
    onClose: () => void;
    title?: string;
    subtitle?: string;
    children: React.ReactNode;
    footer?: React.ReactNode;
    zIndex?: number; // easy to adjust
};

export default function BanksEditModal({
                                           open,
                                           onClose,
                                           title = "Edit data",
                                           subtitle = "Select a bank to edit its data. You can also delete the record.",
                                           children,
                                           footer,
                                           zIndex = 1000,
                                       }: Props) {
    if (typeof document === "undefined") return null;
    if (!open) return null;

    return createPortal(
        <AnimatePresence>
            {open && (
                <motion.div
                    key="banks-overlay"
                    initial={{opacity: 0}}
                    animate={{opacity: 1}}
                    exit={{opacity: 0}}
                    transition={{duration: 0.2}}
                    className="fixed inset-0 flex items-center justify-center bg-black/40 backdrop-blur-sm"
                    style={{zIndex}}
                    onClick={onClose}
                    role="dialog"
                    aria-modal="true"
                >
                    <motion.div
                        key="banks-dialog"
                        initial={{scale: 0.96, opacity: 0, y: 8}}
                        animate={{scale: 1, opacity: 1, y: 0}}
                        exit={{scale: 0.96, opacity: 0, y: 8}}
                        transition={{duration: 0.2}}
                        onClick={(e) => e.stopPropagation()}
                        className={clsx(
                            "w-[min(980px,96vw)]",
                            "rounded-[32px] border border-slate-200 bg-white shadow-2xl",
                            "overflow-hidden"
                        )}
                    >
                        {/* Header */}
                        <div
                            className="flex items-start justify-between gap-3 border-b border-slate-200 bg-slate-50/60 px-6 py-5">
                            <div className="flex items-start gap-3">
                                <div
                                    className="mt-0.5 grid h-10 w-10 place-items-center rounded-2xl border border-slate-200 bg-[#F4F7FE]">
                                    <Landmark className="h-5 w-5 text-[#2B3674]"/>
                                </div>

                                <div>
                                    <div className="text-lg font-extrabold leading-tight text-[#2B3674]">
                                        {title}
                                    </div>
                                    {subtitle && <div className="mt-0.5 text-sm text-slate-500">{subtitle}</div>}
                                </div>
                            </div>

                            <button
                                type="button"
                                onClick={onClose}
                                className="p-2 text-slate-500hover:text-slate-700 cursor-pointer"
                                aria-label="Close"
                            >
                                <X className="h-5 w-5"/>
                            </button>
                        </div>

                        {/* Body */}
                        <div className="px-6 py-5">{children}</div>

                        {/* Footer */}
                        <div
                            className="flex items-center justify-end gap-2 border-t border-slate-200 bg-white px-6 py-4">
                            {footer}
                            <button
                                type="button"
                                onClick={onClose}
                                className="rounded-xl bg-primary px-4 py-2 text-sm font-semibold text-white transition hover:opacity-90 cursor-pointer"
                            >
                                Close
                            </button>
                        </div>
                    </motion.div>
                </motion.div>
            )}
        </AnimatePresence>,
        document.body
    );
}