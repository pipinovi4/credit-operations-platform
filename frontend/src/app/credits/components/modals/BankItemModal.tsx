"use client";

import React, {useEffect, useMemo, useState} from "react";
import {AnimatePresence, motion} from "framer-motion";
import {X} from "lucide-react";

export type BankItemForm = {
    bank_name: string;
    approved_amount: number;
    monthly_payment: number;
    payment_date: string; // YYYY-MM-DD
    order_idx?: number;
};

type Props = {
    open: boolean;
    mode: "create" | "edit";
    title?: string;
    initial?: Partial<BankItemForm>;
    loading?: boolean;
    onClose: () => void;
    onSubmit: (data: BankItemForm) => void;
    onDelete?: () => void;          // call only after confirmation
};

export default function BankItemModal({
                                          open,
                                          mode,
                                          title,
                                          initial,
                                          loading,
                                          onClose,
                                          onSubmit,
                                      }: Props) {
    const [bankName, setBankName] = useState(initial?.bank_name ?? "");
    const [approved, setApproved] = useState(
        initial?.approved_amount != null ? String(initial.approved_amount) : ""
    );
    const [monthly, setMonthly] = useState(
        initial?.monthly_payment != null ? String(initial.monthly_payment) : ""
    );
    const [date, setDate] = useState(initial?.payment_date ?? "");

    useEffect(() => {
        if (!open) return;
        setBankName(initial?.bank_name ?? "");
        setApproved(initial?.approved_amount != null ? String(initial.approved_amount) : "");
        setMonthly(initial?.monthly_payment != null ? String(initial.monthly_payment) : "");
        setDate(initial?.payment_date ?? "");
    }, [open, initial]);

    const errs = useMemo(() => {
        const a = Number(approved);
        const m = Number(monthly);
        return {
            bank_name: !bankName.trim(),
            approved_amount: !approved || isNaN(a) || a <= 0,
            monthly_payment: !monthly || isNaN(m) || m <= 0,
            payment_date: !date,
        };
    }, [bankName, approved, monthly, date]);

    const disabled =
        !!loading ||
        errs.bank_name ||
        errs.approved_amount ||
        errs.monthly_payment ||
        errs.payment_date;

    const submit = () => {
        if (disabled) return;
        onSubmit({
            bank_name: bankName.trim(),
            approved_amount: Number(approved),
            monthly_payment: Number(monthly),
            payment_date: date,
            order_idx: initial?.order_idx,
        });
    };

    const header =
        title ??
        (mode === "create" ? "Add bank" : "Edit bank");

    return (
        <AnimatePresence>
            {open && (
                <motion.div
                    className="fixed inset-0 z-[90] flex items-center justify-center bg-black/40 backdrop-blur-sm"
                    initial={{opacity: 0}}
                    animate={{opacity: 1}}
                    exit={{opacity: 0}}
                    onClick={onClose}
                    role="dialog"
                    aria-modal
                >
                    <motion.div
                        className="w-[min(560px,92vw)] rounded-3xl border border-slate-200 bg-white p-6 shadow-2xl"
                        initial={{scale: 0.94, opacity: 0, y: 6}}
                        animate={{scale: 1, opacity: 1, y: 0}}
                        exit={{scale: 0.94, opacity: 0, y: 6}}
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div className="mb-4 flex items-center justify-between">
                            <h3 className="text-xl font-extrabold text-[#2B3674]">{header}</h3>
                            <button
                                type="button"
                                className="px-3 py-1"
                                onClick={onClose}
                            >
                                <X size={16}/>
                            </button>
                        </div>

                        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                            <Field label="Bank" required invalid={errs.bank_name}>
                                <input
                                    className={`w-full rounded-xl bg-white px-3 py-2 text-sm outline-none border ${
                                        errs.bank_name
                                            ? "border-rose-300 focus:border-rose-400"
                                            : "border-slate-300 focus:border-[#7144ff]"
                                    }`}
                                    value={bankName}
                                    onChange={(e) => setBankName(e.currentTarget.value)}
                                    placeholder="Bank name"
                                />
                            </Field>

                            <Field label="Issued" required invalid={errs.approved_amount}>
                                <input
                                    type="number"
                                    min={0}
                                    step="0.01"
                                    className={`w-full rounded-xl bg-white px-3 py-2 text-sm outline-none border ${
                                        errs.approved_amount
                                            ? "border-rose-300 focus:border-rose-400"
                                            : "border-slate-300 focus:border-[#7144ff]"
                                    }`}
                                    value={approved}
                                    onChange={(e) => setApproved(e.currentTarget.value)}
                                    placeholder="For example, 1500000"
                                />
                            </Field>

                            <Field label="Monthly payment" required invalid={errs.monthly_payment}>
                                <input
                                    type="number"
                                    min={0}
                                    step="0.01"
                                    className={`w-full rounded-xl bg-white px-3 py-2 text-sm outline-none border ${
                                        errs.monthly_payment
                                            ? "border-rose-300 focus:border-rose-400"
                                            : "border-slate-300 focus:border-[#7144ff]"
                                    }`}
                                    value={monthly}
                                    onChange={(e) => setMonthly(e.currentTarget.value)}
                                    placeholder="For example, 25000"
                                />
                            </Field>

                            <Field label="First payment" required invalid={errs.payment_date}>
                                <input
                                    type="date"
                                    className={`w-full rounded-xl bg-white px-3 py-2 text-sm outline-none border ${
                                        errs.payment_date
                                            ? "border-rose-300 focus:border-rose-400"
                                            : "border-slate-300 focus:border-[#7144ff]"
                                    }`}
                                    value={date}
                                    onChange={(e) => setDate(e.currentTarget.value)}
                                />
                            </Field>
                        </div>

                        <div className="mt-5 flex justify-end gap-2">
                            <button
                                className="rounded-xl border border-slate-300 bg-white px-3 py-2 text-sm hover:bg-slate-50 cursor-pointer"
                                onClick={onClose}
                                disabled={loading}
                            >
                                Cancel
                            </button>
                            <button
                                className="rounded-xl bg-[#7144ff] text-white px-3 py-2 text-sm hover:brightness-110 disabled:opacity-60 cursor-pointer"
                                onClick={submit}
                                disabled={disabled}
                            >
                                Save
                            </button>
                        </div>
                    </motion.div>
                </motion.div>
            )}
        </AnimatePresence>
    );
}

function Field({
                   label,
                   required,
                   invalid,
                   children,
               }: {
    label: string;
    required?: boolean;
    invalid?: boolean;
    children: React.ReactNode;
}) {
    return (
        <div>
            <div className="mb-1 text-xs font-medium text-[#8F9BBA]">
                {label}
                {required && <span className="ml-1 text-rose-500">*</span>}
            </div>
            {children}
            {invalid ? <div className="sr-only">The field is invalid</div> : null}
        </div>
    );
}