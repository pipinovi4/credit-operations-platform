'use client';

import React, { useMemo, useState, useEffect } from 'react';
import {coerceValue} from "@/app/analyze/config/utils";
import {BLOCKED} from "@/app/analyze/config/config";

type Props = {
    open: boolean;
    title?: string;
    data: Record<string, any> | null;
    onClose: () => void;
    onSave: (patch: Record<string, any>) => Promise<void> | void;
};

export default function EditDialog({
                                       open,
                                       title = 'Edit record',
                                       data,
                                       onClose,
                                       onSave,
                                   }: Props) {
    const editableKeys = useMemo(() => {
        if (!data) return [];
        return Object.keys(data).filter((k) => !BLOCKED.has(k));
    }, [data]);

    // store everything as strings for the textarea
    const [state, setState] = useState<Record<string, string>>({});
    const [saving, setSaving] = useState(false);
    const [err, setErr] = useState<string | null>(null);

    useEffect(() => {
        if (!open || !data) return;
        const next: Record<string, string> = {};
        editableKeys.forEach((k) => {
            const v = (data as any)[k];
            if (Array.isArray(v)) next[k] = v.join(', ');
            else if (v && typeof v === 'object') next[k] = JSON.stringify(v, null, 2);
            else next[k] = v == null ? '' : String(v);
        });
        setState(next);
        setErr(null);
    }, [open, data, editableKeys]);

    if (!open) return null;

    const handleSave = async () => {
        setSaving(true);
        setErr(null);
        try {
            const patch: Record<string, any> = {};
            editableKeys.forEach((k) => {
                const raw = state[k]; // string | undefined
                const original = (data as any)[k];

                const val = coerceValue(raw, original);

                // deep comparison prevents sending unchanged fields
                if (JSON.stringify(val) !== JSON.stringify(original)) {
                    patch[k] = val;
                }
            });

            if (Object.keys(patch).length > 0) {
                await onSave(patch);
            }
            onClose();
        } catch (e: any) {
            setErr(e?.message || 'Error');
        } finally {
            setSaving(false);
        }
    };

    return (
        <div
            className="fixed inset-0 z-[95] flex items-center justify-center bg-black/40 backdrop-blur-sm"
            onClick={onClose}
            role="dialog"
            aria-modal
        >
            <div
                className="w-[min(720px,94vw)] max-h-[88vh] overflow-auto rounded-2xl border border-slate-200 bg-white p-5 shadow-2xl"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="mb-3 flex items-center justify-between gap-3">
                    <h3 className="text-lg font-bold text-[#2B3674]">{title}</h3>
                    <button
                        onClick={onClose}
                        className="rounded-full p-1 text-slate-500 hover:bg-slate-100"
                    >
                        ✕
                    </button>
                </div>

                {!data ? (
                    <div className="text-sm text-slate-500">No data</div>
                ) : (
                    <div className="grid gap-3 sm:grid-cols-2">
                        {editableKeys.map((k) => (
                            <label key={k} className="flex flex-col gap-1">
                <span className="text-[11px] uppercase tracking-wide text-slate-500 font-semibold">
                  {k.replace(/_/g, ' ')}
                </span>
                                <textarea
                                    rows={Math.min(
                                        8,
                                        Math.max(2, String(state[k] ?? '').split('\n').length)
                                    )}
                                    className="rounded-lg border border-slate-300 px-3 py-2 text-sm text-slate-800 focus:border-primary focus:ring-2 focus:ring-primary/40"
                                    value={state[k] ?? ''}
                                    onChange={(e) =>
                                        setState((s) => ({ ...s, [k]: e.target.value }))
                                    }
                                    placeholder={
                                        Array.isArray((data as any)[k])
                                            ? 'CSV: a, b, c — or a JSON array'
                                            : typeof (data as any)[k] === 'object' && (data as any)[k] !== null
                                                ? 'JSON object'
                                                : 'Enter a value'
                                    }
                                />
                            </label>
                        ))}
                    </div>
                )}

                {err && <p className="mt-3 text-sm text-rose-600">{err}</p>}

                <div className="mt-4 flex justify-end gap-2">
                    <button
                        onClick={onClose}
                        className="rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-50"
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleSave}
                        disabled={saving}
                        className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
                    >
                        {saving ? 'Saving…' : 'Save'}
                    </button>
                </div>
            </div>
        </div>
    );
}
