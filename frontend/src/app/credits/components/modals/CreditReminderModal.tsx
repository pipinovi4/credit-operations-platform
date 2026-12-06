"use client";

import React, {useMemo, useState} from "react";
import {BellRing, CheckCircle2, Loader2, Trash2, X} from "lucide-react";

import type {CreditOut, CreditReminderOut} from "@/app/credits/configs/types";
import {
    deleteCreditReminder,
    markCreditReminderDone,
    upsertCreditReminder,
} from "@/app/credits/configs/api";

type Props = {
    open: boolean;
    credit: CreditOut;
    onClose: () => void;
    onSaved: (reminder: CreditReminderOut) => void;
    onDeleted: () => void;
};

function toLocalInputValue(value?: string | null) {
    if (!value) return "";

    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "";

    const pad = (n: number) => String(n).padStart(2, "0");

    const yyyy = date.getFullYear();
    const mm = pad(date.getMonth() + 1);
    const dd = pad(date.getDate());
    const hh = pad(date.getHours());
    const min = pad(date.getMinutes());

    return `${yyyy}-${mm}-${dd}T${hh}:${min}`;
}

function localInputToIso(value: string) {
    if (!value) return null;
    return new Date(value).toISOString();
}

export default function CreditReminderModal({
    open,
    credit,
    onClose,
    onSaved,
    onDeleted,
}: Props) {
    const reminder = credit.my_reminder;

    const [remindAt, setRemindAt] = useState(() => toLocalInputValue(reminder?.remind_at));
    const [comment, setComment] = useState(reminder?.comment ?? "");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const title = useMemo(() => {
        return credit.full_name ? `Reminder: ${credit.full_name}` : "Credit reminder";
    }, [credit.full_name]);

    if (!open) return null;

    const save = async () => {
        setLoading(true);
        setError(null);

        try {
            const saved = await upsertCreditReminder(credit.id, {
                remind_at: localInputToIso(remindAt),
                comment: comment.trim() || null,
            });

            onSaved(saved);
            onClose();
        } catch (e: any) {
            console.error(e);
            setError(e?.message ?? "Could not save the reminder");
        } finally {
            setLoading(false);
        }
    };

    const markDone = async () => {
        setLoading(true);
        setError(null);

        try {
            const saved = await markCreditReminderDone(credit.id);
            onSaved(saved);
            onClose();
        } catch (e: any) {
            console.error(e);
            setError(e?.message ?? "Could not complete the reminder");
        } finally {
            setLoading(false);
        }
    };

    const remove = async () => {
        const ok = window.confirm("Delete reminder?");
        if (!ok) return;

        setLoading(true);
        setError(null);

        try {
            await deleteCreditReminder(credit.id);
            onDeleted();
        } catch (e: any) {
            console.error(e);
            setError(e?.message ?? "Could not delete the reminder");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 z-[80] flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
            <div className="w-full max-w-lg overflow-hidden rounded-[28px] border border-[#E4E9F5] bg-white shadow-[0_24px_80px_rgba(15,23,42,0.18)]">
                <div className="flex items-start justify-between gap-4 border-b border-[#EEF2FA] px-6 py-5">
                    <div className="flex min-w-0 items-start gap-3">
                        <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[#F1EEFF] text-[#7144ff]">
                            <BellRing size={20}/>
                        </div>

                        <div className="min-w-0">
                            <h3 className="truncate text-lg font-extrabold text-[#2B3674]">
                                {title}
                            </h3>
                            <p className="mt-1 text-sm font-medium text-[#8F9BBA]">
                                Set a date, time, and comment for your personal reminder.
                            </p>
                        </div>
                    </div>

                    <button
                        onClick={onClose}
                        disabled={loading}
                        className="rounded-2xl p-2 text-[#8F9BBA] transition hover:bg-[#F4F7FE] hover:text-[#2B3674] disabled:opacity-50"
                    >
                        <X size={18}/>
                    </button>
                </div>

                <div className="space-y-4 px-6 py-5">
                    {error && (
                        <div className="rounded-2xl border border-[#FFC7D0] bg-[#FFF1F3] px-4 py-3 text-sm font-bold text-[#E11D48]">
                            {error}
                        </div>
                    )}

                    <div>
                        <label className="mb-2 block text-xs font-extrabold uppercase tracking-[0.08em] text-[#8F9BBA]">
                            Date and time
                        </label>
                        <input
                            type="datetime-local"
                            value={remindAt}
                            onChange={(e) => setRemindAt(e.target.value)}
                            className="h-12 w-full rounded-2xl border border-[#E4E9F5] bg-white px-4 text-sm font-semibold text-[#2B3674] outline-none transition focus:border-[#7144ff]/50 focus:ring-4 focus:ring-[#7144ff]/10"
                        />
                    </div>

                    <div>
                        <label className="mb-2 block text-xs font-extrabold uppercase tracking-[0.08em] text-[#8F9BBA]">
                            Comment
                        </label>
                        <textarea
                            value={comment}
                            onChange={(e) => setComment(e.target.value)}
                            rows={4}
                            placeholder="For example: call the client back, check documents..."
                            className="w-full resize-none rounded-2xl border border-[#E4E9F5] bg-white px-4 py-3 text-sm font-semibold text-[#2B3674] outline-none transition placeholder:text-[#A3AED0] focus:border-[#7144ff]/50 focus:ring-4 focus:ring-[#7144ff]/10"
                        />
                    </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#EEF2FA] bg-[#F8FAFF] px-6 py-4">
                    <div className="flex gap-2">
                        {reminder && (
                            <>
                                <button
                                    onClick={markDone}
                                    disabled={loading}
                                    className="inline-flex items-center gap-2 rounded-2xl border border-[#BDEDDC] bg-white px-4 py-2.5 text-xs font-extrabold text-[#059669] transition hover:bg-[#F0FDF7] disabled:opacity-50"
                                >
                                    <CheckCircle2 size={15}/>
                                    Completed
                                </button>

                                <button
                                    onClick={remove}
                                    disabled={loading}
                                    className="inline-flex items-center gap-2 rounded-2xl border border-[#FFC7D0] bg-white px-4 py-2.5 text-xs font-extrabold text-[#E11D48] transition hover:bg-[#FFF1F3] disabled:opacity-50"
                                >
                                    <Trash2 size={15}/>
                                    Delete
                                </button>
                            </>
                        )}
                    </div>

                    <div className="flex gap-2">
                        <button
                            onClick={onClose}
                            disabled={loading}
                            className="rounded-2xl border border-[#E4E9F5] bg-white px-4 py-2.5 text-xs font-extrabold text-[#8F9BBA] transition hover:bg-[#F4F7FE] disabled:opacity-50"
                        >
                            Cancel
                        </button>

                        <button
                            onClick={save}
                            disabled={loading}
                            className="inline-flex items-center gap-2 rounded-2xl bg-[#7144ff] px-5 py-2.5 text-xs font-extrabold text-white shadow-[0_12px_28px_rgba(113,68,255,0.24)] transition hover:bg-[#5f35e8] disabled:opacity-50"
                        >
                            {loading && <Loader2 size={15} className="animate-spin"/>}
                            {reminder ? "Refresh" : "Create"}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}