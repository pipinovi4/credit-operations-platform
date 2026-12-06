// PaymentItemsTable.tsx
"use client";

import React from "react";
import clsx from "clsx";
import type {CreditPaymentItemOut} from "@/app/credits/configs/types";
import PaymentItemRow from "@/app/credits/components/PaymentItemRow";

type Props = {
    items: CreditPaymentItemOut[];
    loading?: boolean;
    editable?: boolean; // ✅ NEW
    onClickRow?: (it: CreditPaymentItemOut) => void; // edit open
    onDelete?: (it: CreditPaymentItemOut) => void;
};

export default function PaymentItemsTable({
                                              items,
                                              loading,
                                              editable = false,
                                              onClickRow,
                                              onDelete,
                                          }: Props) {
    const hasActions = editable && !!onDelete; // ✅ only if editable
    const gridCols = clsx("grid gap-3", hasActions ? "grid-cols-5" : "grid-cols-4");
    const isScrollable = items.length > 4;

    return (
        <div className="height-auto">
            {loading ? (
                <div
                    className="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-500 shadow-sm">
                    Loading…
                </div>
            ) : items.length === 0 ? (
                <div
                    className="rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-500 shadow-sm">
                    No banks added
                </div>
            ) : (
                <div className="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden">
                    <div
                        className={clsx(
                            gridCols,
                            "bg-[#F4F7FE]/95 backdrop-blur px-4 py-3 text-xs font-extrabold tracking-tight text-[#8F9BBA] border-b border-slate-200"
                        )}
                    >
                        <div className="text-left">Bank</div>
                        <div className={clsx(!hasActions && "text-center")}>Issued</div>
                        <div className={clsx(!hasActions && "text-center")}>Monthly payment</div>
                        <div className={clsx(!hasActions && "text-center")}>First payment</div>
                        {hasActions && <div className="text-center">Actions</div>}
                    </div>

                    <div
                        className={clsx(
                            "divide-y divide-slate-200",
                            isScrollable && "max-h-[260px] overflow-y-auto custom-scrollbars"
                        )}
                    >
                        {items.map((it) => (
                            <PaymentItemRow
                                key={it.id}
                                it={it}
                                gridCols={gridCols}
                                editable={editable}              // ✅ pass down
                                onClickRow={editable ? onClickRow : undefined} // ✅ disable click if not editable
                                onDelete={editable ? onDelete : undefined}     // ✅ hide delete if not editable
                            />
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}