"use client";

import React, {useEffect, useMemo, useState} from "react";
import {AnimatePresence, motion} from "framer-motion";
import clsx from "clsx";
import {Landmark, Plus, Trash2, X} from "lucide-react";
import ConfirmModal from "./CofirmModal";
import PaymentItemsTable from "@/app/credits/components/PaymentItemsTable";

/* ---------------- Types ---------------- */
export type CreditPaymentItemRow = {
    id: string;
    bank_name: string;
    approved_amount: number;
    monthly_payment: number;
    payment_date: string; // "YYYY-MM-DD"
    order_idx: number;
};

export type AdminCompletePayload = {
    approved_amount: number;
    broker_amount: number | null;
    total_amount: number | null;
    comment?: string;
};

type Props = {
    open: boolean;
    onClose: () => void;
    creditId: string;

    /** submit approved_amount + broker_amount + comment */
    onSubmit: (data: AdminCompletePayload) => void | Promise<void>;
    loading?: boolean;

    /** initial values */
    initial?: Partial<AdminCompletePayload>;

    /** payment items table */
    paymentItems: CreditPaymentItemRow[];
    itemsLoading?: boolean;
    onAddBank: () => void;
    onEditBank: (item: CreditPaymentItemRow) => void;
    onDeleteBank: (item: CreditPaymentItemRow) => void;

    title?: string;
};

function sumIssued(items: CreditPaymentItemRow[]) {
    return (items ?? []).reduce((acc, it) => acc + (Number(it.approved_amount) || 0), 0);
}

function formatRUB(n: number) {
    try {
        return new Intl.NumberFormat("ru-RU", {
            style: "currency",
            currency: "RUB",
            maximumFractionDigits: 0,
        }).format(n);
    } catch {
        return `${n} ₽`;
    }
}

function parseOptionalNumber(value: string): number | null {
    const normalized = value.replace(",", ".").trim();
    if (!normalized) return null;

    const num = Number(normalized);
    if (Number.isNaN(num)) return null;

    return num;
}

/* ---------------- Main modal ---------------- */
export default function AdminCompleteModal({
                                               open,
                                               onClose,
                                               creditId,
                                               onSubmit,
                                               loading,
                                               initial,
                                               title = "Data for the “Issued” status",
                                               paymentItems,
                                               itemsLoading,
                                               onAddBank,
                                               onEditBank,
                                               onDeleteBank,
                                           }: Props) {
    const [approvedAmount, setApprovedAmount] = useState<string>(
        initial?.approved_amount?.toString() ?? ""
    );
    const [brokerAmount, setBrokerAmount] = useState<string>(
        initial?.broker_amount != null ? String(initial.broker_amount) : ""
    );
    const [totalAmount, setTotalAmount] = useState<string>(
        initial?.total_amount != null ? String(initial.total_amount) : ""
    );
    const [comment, setComment] = useState<string>(initial?.comment ?? "");
    const [askDelete, setAskDelete] = useState<null | CreditPaymentItemRow>(null);

    const confirmDelete = () => {
        if (!askDelete) return;
        onDeleteBank(askDelete);
        setAskDelete(null);
    };

    useEffect(() => {
        if (!open) return;

        setApprovedAmount(initial?.approved_amount?.toString() ?? "");
        setBrokerAmount(initial?.broker_amount != null ? String(initial.broker_amount) : "");
        setTotalAmount(initial?.total_amount != null ? String(initial.total_amount) : "");
        setComment(initial?.comment ?? "");
    }, [open, creditId]);

    const errors = useMemo(() => {
        const approved = Number(approvedAmount);
        const broker = parseOptionalNumber(brokerAmount);
        const total = Number(totalAmount)

        return {
            approved_amount: !approvedAmount || Number.isNaN(approved) || approved <= 0,
            broker_amount:
                brokerAmount.trim().length > 0 &&
                (broker === null || broker < 0 || (!Number.isNaN(approved) && approved > 0 && broker > approved)),
            total_amount: !totalAmount || Number.isNaN(total) || total <= 0 || total < approved,

        };
    }, [approvedAmount, brokerAmount, totalAmount]);
    
    const disabled =
        (loading ?? false) ||
        errors.approved_amount ||
        errors.broker_amount;

    const submit = () => {
        if (disabled) return;

        onSubmit({
            approved_amount: Number(approvedAmount),
            broker_amount: parseOptionalNumber(brokerAmount),
            total_amount: Number(totalAmount),
            comment: comment.trim() || undefined,
        });
    };

    const totalIssued = useMemo(() => sumIssued(paymentItems), [paymentItems]);

    const inputBase = clsx(
        "w-full rounded-2xl border bg-white px-4 py-3 text-sm text-slate-800 shadow-sm outline-none transition",
        "focus:ring-4 focus:ring-[#7144ff]/10 focus:border-[#7144ff]/40"
    );

    return (
        <AnimatePresence>
            {open && (
                <motion.div
                    className="fixed inset-0 z-[80] flex items-center justify-center bg-black/40 backdrop-blur-sm"
                    initial={{opacity: 0}}
                    animate={{opacity: 1}}
                    exit={{opacity: 0}}
                    onClick={onClose}
                    role="dialog"
                    aria-modal
                >
                    <motion.div
                        className={clsx(
                            "w-[min(980px,96vw)] h-auto",
                            "rounded-[32px] border border-slate-200 bg-white shadow-2xl overflow-hidden"
                        )}
                        initial={{scale: 0.96, opacity: 0, y: 10}}
                        animate={{scale: 1, opacity: 1, y: 0}}
                        exit={{scale: 0.96, opacity: 0, y: 10}}
                        onClick={(e) => e.stopPropagation()}
                    >
                        {/* Header */}
                        <div
                            className="sticky top-0 z-10 border-b border-slate-200 bg-white/90 backdrop-blur px-6 py-4">
                            <div className="flex items-start justify-between gap-3">
                                <div>
                                    <h3 className="mt-1 text-2xl font-extrabold text-[#2B3674]">
                                        {title}
                                    </h3>
                                </div>

                                <button
                                    type="button"
                                    className="inline-flex items-center px-2 py-2 cursor-pointer"
                                    onClick={onClose}
                                >
                                    <X size={16}/>
                                </button>
                            </div>
                        </div>

                        {/* Body */}
                        <div className="h-auto overflow-y-auto px-6 py-6">
                            <div className="rounded-3xl border border-slate-200 bg-white shadow-sm">
                                <div className="px-5 py-4">
                                    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                                        <Field label="System commission" required invalid={errors.approved_amount}>
                                            <input
                                                type="number"
                                                min={0}
                                                step="0.01"
                                                className={clsx(
                                                    inputBase,
                                                    errors.approved_amount
                                                        ? "border-rose-300 focus:border-rose-400 focus:ring-rose-200/30"
                                                        : "border-slate-200"
                                                )}
                                                value={approvedAmount}
                                                onChange={(e) => setApprovedAmount(e.currentTarget.value)}
                                                placeholder="For example, 1 500 000"
                                            />
                                        </Field>

                                        <Field label="Broker commission" invalid={errors.broker_amount}>
                                            <input
                                                type="number"
                                                min={0}
                                                step="0.01"
                                                className={clsx(
                                                    inputBase,
                                                    errors.broker_amount
                                                        ? "border-rose-300 focus:border-rose-400 focus:ring-rose-200/30"
                                                        : "border-slate-200"
                                                )}
                                                value={brokerAmount}
                                                onChange={(e) => setBrokerAmount(e.currentTarget.value)}
                                                placeholder="For example, 150 000"
                                            />
                                        </Field>

                                        <div className="sm:col-span-2">
                                            <Field label="Total issued" invalid={errors.total_amount}>
                                                <div className="flex flex-col gap-2">
                                                    <input
                                                        type="number"
                                                        min={0}
                                                        step="0.01"
                                                        className={clsx(
                                                            inputBase,
                                                            errors.total_amount
                                                                ? "border-rose-300 focus:border-rose-400 focus:ring-rose-200/30"
                                                                : "border-slate-200"
                                                        )}
                                                        value={totalAmount}
                                                        onChange={(e) => setTotalAmount(e.currentTarget.value)}
                                                        placeholder="For example, 150 000"
                                                    />

                                                    <div className="flex items-center justify-between gap-3">
            <span className="text-xs text-slate-500">
                Amount by bank: {formatRUB(totalIssued)}
            </span>

                                                        <button
                                                            type="button"
                                                            onClick={() => setTotalAmount(String(totalIssued || ""))}
                                                            className={clsx(
                                                                "rounded-2xl border border-slate-200 bg-white px-3 py-2",
                                                                "text-xs font-semibold text-[#2B3674] shadow-sm transition",
                                                                "hover:bg-[#F4F7FE] hover:border-[#7144ff]/30 cursor-pointer"
                                                            )}
                                                        >
                                                            Enter amounts by bank
                                                        </button>
                                                    </div>
                                                </div>
                                            </Field>
                                            <Field label="Comment">
                                            <input
                                                className={clsx(inputBase, "border-slate-200")}
                                                value={comment}
                                                onChange={(e) => setComment(e.currentTarget.value)}
                                                placeholder="Optional"
                                            />
                                        </Field>
                                        </div>
                                    </div>
                                </div>
                            </div>

                            <div className="mt-5 rounded-3xl border border-slate-200 bg-white shadow-sm">
                                <div
                                    className="flex items-center justify-between gap-3 px-5 py-4 border-b border-slate-200 bg-[#F9FAFF]">
                                    <div className="flex items-center gap-3">
                                        <div
                                            className="grid h-10 w-10 place-items-center rounded-2xl border border-slate-200 bg-white shadow-sm">
                                            <Landmark size={18} className="text-[#2B3674]"/>
                                        </div>
                                        <div>
                                            <div className="text-xs font-semibold text-[#8F9BBA]">Banks</div>
                                            <div className="text-sm font-bold text-[#2B3674]">Issuance breakdown</div>
                                        </div>
                                    </div>

                                    <div className="hidden sm:flex items-center gap-2">
                                        <span className="text-xs font-semibold text-[#8F9BBA]">Total issued:</span>
                                        <span
                                            className="rounded-full border border-[#7144ff]/25 bg-[#7144ff]/10 px-3 py-1 text-sm font-bold text-[#2B3674]">
                                            {formatRUB(totalIssued)}
                                        </span>
                                    </div>
                                </div>

                                <PaymentItemsTable
                                    items={paymentItems}
                                    loading={itemsLoading}
                                    editable
                                    onClickRow={onEditBank}
                                    onDelete={(it) => setAskDelete(it)}
                                />
                            </div>
                        </div>

                        {/* Footer */}
                        <div
                            className="flex items-center justify-between border-t border-slate-200 bg-white/90 backdrop-blur px-4 py-4">
                            <div>
                                <button
                                    type="button"
                                    onClick={onAddBank}
                                    className={clsx(
                                        "inline-flex items-center rounded-2xl bg-[#7144ff] px-4 py-2",
                                        "text-sm font-semibold text-white shadow-sm hover:brightness-110 transition cursor-pointer"
                                    )}
                                >
                                    <Plus size={18}/> Add bank
                                </button>
                            </div>

                            <div>
                                <button
                                    className={clsx(
                                        "rounded-2xl bg-[#7144ff] px-4 py-2 text-sm font-semibold text-white shadow-sm transition",
                                        "hover:brightness-110 cursor-pointer",
                                        "disabled:opacity-60 disabled:cursor-not-allowed"
                                    )}
                                    disabled={disabled}
                                    onClick={submit}
                                >
                                    Confirm
                                </button>
                            </div>
                        </div>
                    </motion.div>

                    <ConfirmModal
                        open={!!askDelete}
                        title="Delete bank?"
                        text="This action cannot be undone. Are you sure?"
                        confirmLabel="Delete"
                        accent="danger"
                        icon={<Trash2 size={16}/>}
                        onClose={() => setAskDelete(null)}
                        onConfirm={confirmDelete}
                        loading={loading}
                    />
                </motion.div>
            )}
        </AnimatePresence>
    );
}

/* ---------------- UI-only Field wrapper ---------------- */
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
            <div className="mb-1 text-xs font-semibold text-[#8F9BBA]">
                {label}
                {required && <span className="ml-1 text-rose-500">*</span>}
            </div>
            {children}
            {invalid ? <div className="sr-only">The field is invalid</div> : null}
        </div>
    );
}