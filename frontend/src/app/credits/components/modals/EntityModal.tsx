"use client";

import React, {useCallback, useEffect, useMemo, useState} from "react";
import {createPortal} from "react-dom";
import {AnimatePresence, motion} from "framer-motion";
import clsx from "clsx";
import {X} from "lucide-react";

import ConfirmModal from "./CofirmModal";
import BrokerCommentModal from "./BrokerCommentModal";
import AdminCompleteModal, {AdminCompletePayload} from "./AdminCompleteModal";
import type {Role, CreditOut, ApplicationOut, CreditStatus} from "@/app/credits/configs/types";
import {statusLabel, allowChangeByRole} from "@/app/credits/configs/types";

import {
    changeStatus,
    adminUpdateCredit,
    adminUpdateApplication,
    fetchApplicationOne,
    addComment, fetchCreditOne,
    listPaymentItems
} from "@/app/credits/configs/api";

import type {FieldDef} from "@/app/credits/configs/fields";
import {creditFields} from "@/app/credits/configs/creditFields";
import {applicationFields} from "@/app/credits/configs/applicationFields";
import {formatMoney} from "@/app/credits/configs/types";

import {
    adminCreatePaymentItem,
    adminPatchPaymentItem,
    adminDeletePaymentItem,
} from "@/app/credits/configs/api";

import type {CreditPaymentItemOut} from "@/app/credits/configs/types";
import BankItemModal, {BankItemForm} from "./BankItemModal";
import PaymentItemsTable from "@/app/credits/components/PaymentItemsTable";

const statusClasses: Record<CreditStatus, string> = {
    new: "bg-blue-50 text-blue-600 border-blue-200",
    approved: "bg-emerald-50 text-emerald-600 border-emerald-200",
    treatment: "bg-amber-50 text-amber-600 border-amber-200",
    completed: "bg-purple-50 text-purple-600 border-purple-200",
    rejected: "bg-rose-50 text-rose-700 border-rose-200",
};

const COMPLETED_ONLY_KEYS = new Set(["approved_amount"]);
const MONEY_KEYS = new Set(["approved_amount"]);

type BaseProps = {
    open: boolean;
    role: Role;
    onClose: () => void;
    onChange: () => void;
    onCloseSaveConfirm?: () => void;
    onCloseBrokerComment?: () => void;
    onCloseAdminComplete?: () => void;
    onCloseBankModal?: () => void;
};

type Props =
    | (BaseProps & { kind: "credit"; entity: CreditOut })
    | (BaseProps & { kind: "application"; entity: ApplicationOut });

function getByPath(obj: any, path: string) {
    if (!obj) return undefined;
    if (!path.includes(".")) return obj?.[path];
    const parts = path.split(".");
    let cur = obj;
    for (const p of parts) {
        if (cur == null) return undefined;
        cur = cur[p];
    }
    return cur;
}

function normalizePatch(p: any) {
    if (!p || typeof p !== "object") return p;

    const out = {...p};

    // convert a numeric phone value to a string
    if (out.phone !== undefined && out.phone !== null) {
        out.phone = String(out.phone);
    }

    return out;
}

function setByPath(obj: any, path: string, value: any) {
    const parts = path.split(".");
    let cur = obj;
    for (let i = 0; i < parts.length - 1; i++) {
        const p = parts[i];
        cur[p] = cur[p] && typeof cur[p] === "object" ? cur[p] : {};
        cur = cur[p];
    }
    cur[parts[parts.length - 1]] = value;
}

export default function EntityModal(props: Props) {
    if (!props.open || typeof document === "undefined") return null;
    return <EntityModalContent {...props} />;
}

function EntityModalContent(props: Props) {
    const {open, kind, role, onClose, onChange} = props;

    const isCredit = props.kind === "credit";
    const isApplication = props.kind === "application";

    const [payItems, setPayItems] = useState<CreditPaymentItemOut[]>([]);
    const [payItemsLoading, setPayItemsLoading] = useState(false);
    const [bankModal, setBankModal] = useState<
        | { open: true; mode: "create" }
        | { open: true; mode: "edit"; item: CreditPaymentItemOut }
        | { open: false }
    >({open: false});

    const [creditFull, setCreditFull] = useState<CreditOut | null>(
        isCredit ? (props.entity as CreditOut) : null
    );
    const [appFull, setAppFull] = useState<ApplicationOut | null>(
        isApplication ? (props.entity as ApplicationOut) : null
    );

    const entity = isCredit
        ? (creditFull ?? (() => {
            throw new Error("creditFull null")
        })())
        : (appFull ?? (() => {
            throw new Error("appFull null")
        })());

    const creditStatus = creditFull?.status ?? null;
    const isCompleted = creditStatus === "completed";

    const isAdmin = role === "admin";
    const canInteract = isAdmin || role === "broker";
    const canEdit = isAdmin;
    const canChangeStatus = canInteract && isCredit;

    const [applicationName, setApplicationName] = useState<string>(
        kind === "credit" && creditFull ? creditFull.full_name : ""
    );


    useEffect(() => {
        if (!open) return;

        let cancelled = false;

        (async () => {
            try {
                if (isCredit) {
                    const id = entity.id;
                    if (!id) return;

                    const full = await fetchCreditOne(id);
                    if (cancelled) return;

                    setCreditFull(full);
                    setApplicationName(String(full.full_name || ""));

                    // ✅ payment items only when completed
                    if (full.status === "completed") {
                        setPayItemsLoading(true);
                        try {
                            const items = await listPaymentItems(full.id);
                            if (!cancelled) setPayItems(items);
                        } finally {
                            if (!cancelled) setPayItemsLoading(false);
                        }
                    } else {
                        // clear old bank entries when not completed
                        setPayItems([]);
                    }

                    return;
                }

                // application
                const id = entity.id;
                if (!id) return;

                const full = await fetchApplicationOne(id);
                if (cancelled) return;

                setAppFull(full);
                setApplicationName(String(full.full_name || ""));
            } catch {
                // fallback: leave props.entity unchanged
            }
        })();

        return () => {
            cancelled = true;
        };
    }, [open, isCredit, isApplication, entity.id]);

    const fields: FieldDef<any>[] = useMemo(
        () => (kind === "credit" ? creditFields() : applicationFields),
        [kind]
    );
    const visibleFields = useMemo(() => {
        if (kind !== "credit") return fields;
        return fields.filter((f) => isCompleted || !COMPLETED_ONLY_KEYS.has(f.key));
    }, [fields, kind, isCompleted]);

    const [draft, setDraft] = useState<Record<string, any>>({});
    const editableKeys = useMemo(() => fields.filter((f) => f.editable).map((f) => f.key), [fields]);

    const patch = useMemo(() => {
        const out: Record<string, any> = {};
        for (const k of editableKeys) {
            const prev = getByPath(entity, k);
            const cur = draft[k];
            if (cur !== prev) out[k] = cur === "" ? null : cur;
        }
        return out;
    }, [editableKeys, draft, entity]);

    const [busy, setBusy] = useState(false);
    const [err, setErr] = useState<string | null>(null);
    const [edit, setEdit] = useState(false);
    const [askSave, setAskSave] = useState(false);
    const [askComment, setAskComment] = useState(false);
    const [commentTargetStatus, setCommentTargetStatus] = useState<CreditStatus | null>(null);
    const [askComplete, setAskComplete] = useState(false);
    const editableBanks = isAdmin && edit; // or use a separate rule

    const canTo = useMemo<CreditStatus[]>(() => {
        if (!(isCredit && creditFull && canChangeStatus)) return [];

        const from = creditFull.status;
        const base: CreditStatus[] = ((allowChangeByRole as any)[role]?.[from] ?? []);

        const extra: CreditStatus[] = [];
        if (from !== "rejected") extra.push("rejected");
        if (from === "rejected") extra.push("new");

        const seen = new Set<CreditStatus>();
        const out: CreditStatus[] = [];
        for (const s of [...base, ...extra]) {
            if (!seen.has(s)) {
                seen.add(s);
                out.push(s);
            }
        }
        return out;
    }, [isCredit, role, creditFull?.status, canChangeStatus]);

    useEffect(() => {
        console.log("edit=", edit, "applicationName=", applicationName, "fields.length=", fields.length);
    }, [edit, applicationName, fields.length]);

    const closeAskSave = useCallback(() => {
        if (busy) return;
        setAskSave(false);
    }, [busy]);

    const closeAskComment = useCallback(() => {
        if (busy) return;
        setAskComment(false);
        setCommentTargetStatus(null);
    }, [busy]);

    const closeAskComplete = useCallback(() => {
        if (busy) return;
        setAskComplete(false);
    }, [busy]);

    const closeBankModal = useCallback(() => {
        if (busy) return;
        setBankModal({open: false});
    }, [busy]);


    useEffect(() => {
        const next: Record<string, any> = {};
        for (const f of fields) {
            if (!f.editable) continue;
            next[f.key] = getByPath(entity, f.key) ?? "";
        }
        setDraft(next);
        setErr(null);
        setEdit(false);
        setAskSave(false);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [kind, entity.id, fields]);

    useEffect(() => {
        const onKey = (e: KeyboardEvent) => {
            if (e.key !== "Escape") return;
            if (bankModal.open) return closeBankModal();
            if (askSave) return closeAskSave();
            if (askComment) return closeAskComment();
            if (askComplete) return closeAskComplete();
            onClose();
        };
        window.addEventListener("keydown", onKey);
        return () => window.removeEventListener("keydown", onKey);
    }, [onClose, bankModal.open, askSave, askComment, askComplete, closeBankModal, closeAskSave, closeAskComment, closeAskComplete]);

    async function save() {
        if (!canEdit) return;

        try {
            setBusy(true);
            setErr(null);

            const payloadPatchRaw = normalizePatch(patch);

            // 👇 expand dotted keys
            const payloadPatch: Record<string, any> = {};
            for (const [k, v] of Object.entries(payloadPatchRaw)) {
                if (k.includes(".")) setByPath(payloadPatch, k, v);
                else payloadPatch[k] = v;
            }

            if (isCredit) await adminUpdateCredit(entity.id, payloadPatch);
            else await adminUpdateApplication(entity.id, payloadPatch);

            onChange();
            onClose();
        } catch (e: any) {
            setErr(e?.message || "Could not save");
        } finally {
            setBusy(false);
            setAskSave(false);
        }
    }

    useEffect(() => {
        if (!open) return;
        setEdit(false);
        setAskSave(false);
        setAskComment(false);
        setAskComplete(false);
        setCommentTargetStatus(null);
    }, [open, kind, entity.id]);

    async function changeStatusHandler(to: CreditStatus) {
        if (!isCredit) return;
        if (!canChangeStatus) return;

        try {
            setErr(null);

            if (to === "treatment" || to === "rejected" || to === "approved") {
                setCommentTargetStatus(to);
                setAskComment(true);
                return;
            }

            if (to === "completed" && isAdmin) {
                setAskComplete(true);
                return;
            }

            setBusy(true);
            await changeStatus(creditFull!.id, to);
            onChange();
            onClose();
        } catch (e: any) {
            setErr(e?.message || "Could not change status");
        } finally {
            setBusy(false);
        }
    }

    async function submitCommentedStatus(commentText: string) {
        if (!isCredit) return;
        if (!canChangeStatus) return;
        if (!commentTargetStatus) return;

        try {
            setBusy(true);
            setErr(null);

            const credit_id = creditFull!.id;

            await addComment(credit_id, commentText);
            await changeStatus(credit_id, commentTargetStatus);

            onChange();
            onClose();
        } catch (e: any) {
            setErr(
                e?.message ||
                (commentTargetStatus === "rejected"
                    ? "Could not change the status to “Rejected”"
                    : "Could not request revision")
            );
        } finally {
            setBusy(false);
            setAskComment(false);
            setCommentTargetStatus(null);
        }
    }


    async function submitComplete(data: AdminCompletePayload) {
        if (!isAdmin) return;
        if (!isCredit) return;

        try {
            setBusy(true);
            setErr(null);
            const credit_id = creditFull!.id;

            await adminUpdateCredit(credit_id, {
                approved_amount: data.approved_amount,
                total_amount: data.total_amount,
                broker_amount: data.broker_amount,
            });

            if (data.comment?.trim()) {
                await addComment(credit_id, data.comment.trim());
            }

            await changeStatus(credit_id, "completed");
            onChange();
            onClose();
        } catch (e: any) {
            setErr(e?.message || "Could not change the status to “Issued”");
        } finally {
            setBusy(false);
            setAskComplete(false);
        }
    }

    const submitBankModal = async (data: BankItemForm) => {
        if (!isAdmin) return;
        if (!isCredit || !creditFull) return;
        const credit_id = creditFull.id;

        try {
            setBusy(true);
            setErr(null);

            if (bankModal.open && bankModal.mode === "edit") {
                await adminPatchPaymentItem(credit_id, bankModal.item.id, {
                    bank_name: data.bank_name,
                    approved_amount: data.approved_amount,
                    monthly_payment: data.monthly_payment,
                    payment_date: data.payment_date,
                    order_idx: bankModal.item.order_idx,
                });
            } else {
                await adminCreatePaymentItem(credit_id, {
                    bank_name: data.bank_name,
                    approved_amount: data.approved_amount,
                    monthly_payment: data.monthly_payment,
                    payment_date: data.payment_date,
                    order_idx: payItems.length,
                });
            }

            setBankModal({open: false});
            await loadPaymentItems(credit_id);
        } catch (e: any) {
            setErr(e?.message || "Could not save the bank");
        } finally {
            setBusy(false);
        }
    };

    function renderField(f: FieldDef<any>) {
        const raw = getByPath(entity, f.key);
        const val = f.editable ? draft[f.key] : raw;

        const isMoney = MONEY_KEYS.has(f.key) || (f.type === "number" && (typeof raw === "number" || raw == null));
        const displayed = f.format ? f.format(raw, entity) : isMoney ? formatMoney(raw) : (raw ?? "—");

        // read mode (or broker)
        if (!f.editable || !isAdmin || !edit) {
            return (
                <FieldWrap key={f.key} label={f.label}>
                    <div
                        className="rounded-2xl border border-slate-200 bg-slate-50/60 px-4 py-3 text-sm text-slate-800 shadow-sm">
                        {displayed ?? "—"}
                    </div>
                </FieldWrap>
            );
        }

        // edit inputs
        const baseInput =
            "w-full rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm text-slate-800 shadow-sm outline-none transition " +
            "focus:border-[#7144ff]/50 focus:ring-4 focus:ring-[#7144ff]/10";

        return (
            <FieldWrap key={f.key} label={f.label}>
                {f.type === "number" ? (
                    <input
                        type="number"
                        className={baseInput}
                        placeholder={f.placeholder}
                        value={val ?? ""}
                        onChange={(e) => {
                            const value = e.currentTarget.value;
                            setDraft((d) => ({...d, [f.key]: value === "" ? null : Number(value)}));
                        }}
                    />
                ) : f.type === "date" ? (
                    <input
                        type="datetime-local"
                        className={baseInput}
                        placeholder={f.placeholder}
                        value={val ?? ""}
                        onChange={(e) => {
                            const value = e.currentTarget.value;
                            setDraft((d) => ({...d, [f.key]: value === "" ? null : value}));
                        }}
                    />
                ) : (
                    <input
                        className={baseInput}
                        placeholder={f.placeholder}
                        value={val ?? ""}
                        onChange={(e) => {
                            const value = e.currentTarget.value; // this is more stable
                            setDraft((d) => ({...d, [f.key]: value})); // <- important: do not use Number()
                        }}
                    />
                )}
            </FieldWrap>
        );
    }

    const loadPaymentItems = async (creditId?: string) => {
        if (!creditId) return;
        try {
            setPayItemsLoading(true);
            const items = await listPaymentItems(creditId);
            setPayItems(items);
        } catch (e: any) {
            setErr(e?.message || "Could not load banks");
        } finally {
            setPayItemsLoading(false);
        }
    };

    const handleAddBank = () => setBankModal({open: true, mode: "create"});
    const handleEditBank = (it: CreditPaymentItemOut) => setBankModal({open: true, mode: "edit", item: it});

    const handleDeleteBank = async (it: CreditPaymentItemOut) => {
        if (!isCredit) return;
        if (!isAdmin) return;

        const creditId = entity.id;
        if (!creditId) return;

        try {
            setBusy(true);
            setErr(null);
            await adminDeletePaymentItem(creditId, it.id);
            await loadPaymentItems(creditId);
        } finally {
            setBusy(false);
        }
    };

    const statusPill = isCredit && creditFull ? (
        <span
            className={clsx(
                "rounded-full px-3 py-1 text-sm font-semibold border shadow-sm",
                statusClasses[creditFull.status]
            )}
        >
        {statusLabel[creditFull.status]}
    </span>
    ) : null;

    return createPortal(
        <>
            <AnimatePresence>
                {open && (
                    <motion.div
                        className="fixed inset-0 z-[70] flex items-center justify-center bg-black/40 backdrop-blur-sm"
                        initial={{opacity: 0}}
                        animate={{opacity: 1}}
                        exit={{opacity: 0}}
                        onClick={onClose}
                        role="dialog"
                        aria-modal
                    >
                        <motion.div
                            className={clsx(
                                "w-[min(980px,96vw)]",
                                "rounded-[32px] border border-slate-200 bg-white shadow-2xl",
                                "overflow-hidden"
                            )}
                            initial={{scale: 0.96, opacity: 0, y: 8}}
                            animate={{scale: 1, opacity: 1, y: 0}}
                            exit={{scale: 0.96, opacity: 0, y: 8}}
                            onClick={(e) => e.stopPropagation()}
                        >
                            {/* Top bar */}
                            <div className="px-6 pt-6">
                                <div className="flex items-start justify-between gap-3">
                                    <div>
                                        <div
                                            className="text-xs font-semibold text-[#8F9BBA]">{kind === "credit" ? "Application" : "Client"}</div>
                                        <div className="mt-1 flex items-center gap-3">
                                            <h3 className="text-2xl font-extrabold text-[#2B3674]">
                                                {kind === "credit" ? "Application" : "Client"}
                                            </h3>
                                            {statusPill}
                                        </div>
                                    </div>

                                    <button
                                        type="button"
                                        onClick={onClose}
                                        className="inline-flex items-center px-3 py-2 transition cursor-pointer"
                                    >
                                        <X size={16}/>
                                    </button>
                                </div>
                            </div>

                            {/* Content */}
                            <div className="px-6 pb-6 pt-5">
                                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                                    {kind === "credit" && <Read label="Full name" value={applicationName}/>}
                                    {visibleFields
                                        .filter((f) => {
                                            const value = getByPath(entity, f.key);
                                            return value !== null && value !== undefined && value !== "";
                                        })
                                        .map(renderField)}
                                    {kind === "credit" && creditStatus === "completed" && (
                                        <div className="sm:col-span-2 flex flex-col gap-2">
                                            <PaymentItemsTable
                                                items={payItems}
                                                loading={payItemsLoading}
                                                editable={editableBanks}
                                                onClickRow={handleEditBank}
                                                onDelete={handleDeleteBank}
                                            />
                                        </div>
                                    )}

                                    {kind === "credit" && canChangeStatus && (
                                        <div className="sm:col-span-2">
                                            <div className="mt-1 text-xs font-semibold text-[#8F9BBA]">Status</div>

                                            {(canTo.length ?? 0) === 0 ? (
                                                <div
                                                    className="mt-1 rounded-2xl border border-slate-200 bg-slate-50/60 px-4 py-3 text-sm text-slate-500 shadow-sm">
                                                    No available actions
                                                </div>
                                            ) : (
                                                <div className="mt-2 flex flex-wrap gap-2">
                                                    {canTo.map((s) => (
                                                        <button
                                                            key={s}
                                                            type="button"
                                                            onClick={() => changeStatusHandler(s)}
                                                            disabled={busy}
                                                            className={clsx(
                                                                "rounded-2xl border border-slate-200 bg-white px-3 py-2 text-sm font-semibold text-[#2B3674] shadow-sm",
                                                                "hover:bg-[#F4F7FE] hover:border-[#7144ff]/30 transition cursor-pointer",
                                                                "disabled:opacity-60 disabled:cursor-not-allowed"
                                                            )}
                                                        >
                                                            {statusLabel[s]}
                                                        </button>
                                                    ))}
                                                </div>
                                            )}
                                        </div>
                                    )}
                                </div>

                                {err && (
                                    <div
                                        className="mt-4 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-700 shadow-sm"
                                        role="alert"
                                    >
                                        {err}
                                    </div>
                                )}

                                {/* Footer */}
                                <div
                                    className="mt-6 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                                    {editableBanks ? (
                                        <button
                                            onClick={handleAddBank}
                                            className={clsx(
                                                "rounded-2xl bg-[#7144ff] px-4 py-2 text-sm font-semibold text-white shadow-sm transition",
                                                "hover:brightness-110 cursor-pointer",
                                                "disabled:opacity-60 disabled:cursor-not-allowed"
                                            )}>
                                            Add bank
                                        </button>
                                    ) : (
                                        <div className="text-xs text-slate-500">
                                            ID: <span className="font-mono">{entity.id}</span>
                                        </div>
                                    )}

                                    <div className="flex gap-2 justify-end">
                                        {isAdmin && (
                                            <>
                                                {!edit ? (
                                                    <button
                                                        type="button"
                                                        onClick={() => setEdit(true)}
                                                        className="rounded-2xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-[#2B3674] shadow-sm hover:bg-[#F4F7FE] transition cursor-pointer"
                                                    >
                                                        Edit
                                                    </button>
                                                ) : (
                                                    <button
                                                        type="button"
                                                        onClick={() => setEdit(false)}
                                                        className="rounded-2xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-[#2B3674] shadow-sm hover:bg-[#F4F7FE] transition cursor-pointer"
                                                    >
                                                        Cancel
                                                    </button>
                                                )}

                                                {edit && (
                                                    <button
                                                        type="button"
                                                        onClick={() => setAskSave(true)}
                                                        disabled={busy || Object.keys(patch).length === 0}
                                                        className={clsx(
                                                            "rounded-2xl bg-[#7144ff] px-4 py-2 text-sm font-semibold text-white shadow-sm transition",
                                                            "hover:brightness-110 cursor-pointer",
                                                            "disabled:opacity-60 disabled:cursor-not-allowed"
                                                        )}
                                                    >
                                                        Save
                                                    </button>
                                                )}
                                            </>
                                        )}
                                    </div>
                                </div>
                            </div>
                        </motion.div>
                    </motion.div>
                )}
            </AnimatePresence>
            {/* Confirm save modal */}
            {isAdmin && (
                <ConfirmModal
                    open={askSave}
                    title="Confirmation"
                    text="Are you sure you want to update the data?"
                    confirmLabel="Refresh"
                    onClose={closeAskSave}
                    onConfirm={save}
                    loading={busy}
                />
            )}

            {/* Broker comment modal — broker only */}
            <BrokerCommentModal
                open={askComment}
                onClose={closeAskComment}
                onSubmit={submitCommentedStatus}
                loading={busy}
                title={
                    commentTargetStatus === "rejected"
                        ? "Rejection reason"
                        : commentTargetStatus === "approved"
                            ? "Approval comment"
                            : "Revision reason"
                }
                placeholder={
                    commentTargetStatus === "rejected"
                        ? "Describe the rejection reason…"
                        : commentTargetStatus === "approved"
                            ? "Add an approval comment…"
                            : "Describe what needs to be corrected…"
                }/>

            {/* Complete modal — admin only */}
            {isAdmin && (
                <AdminCompleteModal
                    open={askComplete}
                    onClose={closeAskComplete}
                    creditId={creditFull!.id}
                    loading={busy}
                    initial={{
                        approved_amount: creditFull?.approved_amount ?? undefined,
                        broker_amount: creditFull?.broker_amount ?? null,
                        total_amount: creditFull?.total_amount ?? null,
                        comment: creditFull?.comment ?? "",
                    }}
                    paymentItems={payItems}
                    itemsLoading={payItemsLoading}
                    onAddBank={handleAddBank}
                    onEditBank={handleEditBank}
                    onDeleteBank={handleDeleteBank}
                    onSubmit={submitComplete}
                />
            )}

            {/* Bank item modal — admin only */}
            {isAdmin && (
                <BankItemModal
                    open={bankModal.open}
                    mode={bankModal.open ? bankModal.mode : "create"}
                    loading={busy}
                    onClose={closeBankModal}
                    onSubmit={submitBankModal}
                    onDelete={
                        bankModal.open && bankModal.mode === "edit"
                            ? async () => {
                                await handleDeleteBank(bankModal.item);
                                setBankModal({open: false});
                            }
                            : undefined
                    }
                    initial={
                        bankModal.open && bankModal.mode === "edit"
                            ? {
                                bank_name: bankModal.item.bank_name,
                                approved_amount: bankModal.item.approved_amount,
                                monthly_payment: bankModal.item.monthly_payment,
                                payment_date: bankModal.item.payment_date,
                                order_idx: bankModal.item.order_idx,
                            }
                            : {payment_date: new Date().toISOString().slice(0, 10)}
                    }
                />
            )}
        </>,
        document.body
    );
}

function Read({label, value}: { label: string; value: React.ReactNode }) {
    return (
        <div>
            <div className="mb-1 text-xs font-semibold text-[#8F9BBA]">{label}</div>
            <div
                className="rounded-2xl border border-slate-200 bg-slate-50/60 px-4 py-3 text-sm text-slate-800 shadow-sm">
                {value ?? "—"}
            </div>
        </div>
    );
}

function FieldWrap({label, children}: { label: string; children: React.ReactNode }) {
    return (
        <div>
            <div className="mb-1 text-xs font-semibold text-[#8F9BBA]">{label}</div>
            {children}
        </div>
    );
}