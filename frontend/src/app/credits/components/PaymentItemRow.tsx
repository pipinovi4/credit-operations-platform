// PaymentItemRow.tsx
"use client";

import React from "react";
import clsx from "clsx";
import {Trash2} from "lucide-react";
import type {CreditPaymentItemOut} from "@/app/credits/configs/types";
import {formatMoney} from "@/app/credits/configs/types";

function fmtDate(s?: string | null) {
    if (!s) return "—";
    try {
        return new Date(`${s}T00:00:00`).toLocaleDateString("ru-RU");
    } catch {
        return s;
    }
}

type RowProps = {
    it: CreditPaymentItemOut;
    gridCols: string;
    editable: boolean;                 // ✅ NEW
    onClickRow?: (it: CreditPaymentItemOut) => void;
    onDelete?: (it: CreditPaymentItemOut) => void;
};

export default function PaymentItemRow({it, gridCols, editable, onClickRow, onDelete}: RowProps) {
    const clickable = editable && !!onClickRow;
    const hasActions = editable && !!onDelete;

    return (
        <div
            className={clsx(
                gridCols,
                "px-4 py-3 text-sm text-slate-700 transition-colors",
                "hover:bg-[#F4F7FE]/60",
                clickable ? "cursor-pointer" : "cursor-default"
            )}
            onClick={clickable ? () => onClickRow?.(it) : undefined}
            role={clickable ? "button" : undefined}
            tabIndex={clickable ? 0 : undefined}
            onKeyDown={
                clickable
                    ? (e) => {
                        if (e.key === "Enter" || e.key === " ") onClickRow?.(it);
                    }
                    : undefined
            }
        >
            <div className={clsx("truncate font-extrabold text-[#2B3674]")}>{it.bank_name}</div>

            <div className={clsx(!hasActions && "text-center")}>
        <span
            className="truncate rounded-full border border-slate-200 bg-slate-50 px-2 py-1 text-xs font-semibold text-slate-700">
          {formatMoney(it.approved_amount)}
        </span>
            </div>

            <div className={clsx(!hasActions && "text-center")}>
        <span
            className="truncate rounded-full border border-slate-200 bg-slate-50 px-2 py-1 text-xs font-semibold text-slate-700">
          {formatMoney(it.monthly_payment)}
        </span>
            </div>

            <div className={clsx(!hasActions && "text-center", "font-semibold text-slate-700")}>
                {fmtDate(it.payment_date)}
            </div>

            {hasActions && (
                <div className="flex justify-center" onClick={(e) => e.stopPropagation()}>
                    <button
                        type="button"
                        onClick={() => onDelete?.(it)}
                        className="group inline-flex items-center gap-1 rounded-xl border border-rose-200 bg-rose-50 px-2.5 py-1.5 text-xs font-semibold text-rose-700 hover:bg-rose-100 transition cursor-pointer"
                    >
                        <Trash2 size={14} className="opacity-80 group-hover:opacity-100"/>
                        Delete
                    </button>
                </div>
            )}
        </div>
    );
}