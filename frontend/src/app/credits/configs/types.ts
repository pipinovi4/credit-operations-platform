"use client";

/* Shared types and tiny helpers */

export type Role = "admin" | "broker" | "worker" | "team_lead";

// statuses (updated)
export type CreditStatus = "new" | "treatment" | "approved" | "completed" | "rejected";

export type CreditOut = {
    id: string;
    application_id: string;
    broker_id?: string | null;
    worker_id?: string | null;
    full_name: string;
    phone: string;
    issued_at: string;
    amount: number;
    approved_amount?: number | null;
    bank_approved_amount?: number | null;
    bank_monthly_payment?: number | null;
    broker_amount: number | null;
    total_amount: number | null;
    bank_name?: string | null;
    bank_payment_date?: string | null;
    status: CreditStatus;
    comment?: string | null;
    comments?: { text: string; created_at?: string }[];
    is_deleted?: boolean;
    my_reminder?: CreditReminderOut | null;
    worker_username?: string | null;
};

export type ApplicationOut = {
    id: string;
    data: {
        full_name?: string | null;
        email?: string | null;
        phone?: string | null;
        reg_address?: string | null;
    };
    created_at?: string | null;
    is_deleted?: boolean;
    worker_username?: string | null;
};

export const statusLabel: Record<CreditStatus, string> = {
    new: "New",
    approved: "Approved",
    treatment: "Needs revision",
    completed: "Issued",
    rejected: "Rejected",
};

// allowed transitions (the backend also enforces them)
export const allowChangeByRole: Record<
    Role,
    Partial<Record<CreditStatus, CreditStatus[]>>
> = {
    broker: {
        new: ["approved", "treatment", "rejected"],
        approved: ["treatment", "rejected"],
        treatment: ["approved", "rejected"],
        completed: ["rejected"],
        rejected: ["new"]
    },
    admin: {
        new: ["approved", "treatment", "completed", "rejected"],
        approved: ["treatment", "completed", "rejected"],
        treatment: ["approved", "completed", "rejected"],
        completed: ["rejected"],
        rejected: ["new"],
    },
    worker: {new: [], treatment: [], approved: [], completed: []},
    team_lead: {new: [], treatment: [], approved: [], completed: []}
};

// money formatter
export function formatMoney(n?: number | null) {
    return typeof n === "number"
        ? n.toLocaleString("ru-RU", {
            style: "currency",
            currency: "RUB",
            maximumFractionDigits: 0,
        })
        : "—";
}

// date helpers
export const toRuDate = (iso?: string | null) =>
    iso ? new Date(iso).toLocaleDateString("ru-RU") : "—";
export const toRuDateTime = (iso?: string | null) =>
    iso ? new Date(iso).toLocaleString("ru-RU") : "—";

export type CreditPaymentItemOut = {
    id: string;
    bank_name: string;
    approved_amount: number;
    monthly_payment: number;
    payment_date: string; // "YYYY-MM-DD"
    order_idx: number;
};

export type CreditPaymentItemCreate = {
    bank_name: string;
    approved_amount: number;
    monthly_payment: number;
    payment_date: string;
    order_idx?: number;
};

export type CreditPaymentItemUpdate = Partial<CreditPaymentItemCreate>;

/** --- API DTO after the database rename --- */
export type CreditPaymentItemOutApi = {
    id: string;
    bank_name: string;
    bank_approved_amount: number;
    bank_monthly_payment: number;
    bank_payment_date: string; // "YYYY-MM-DD"
    order_idx: number;
};

export type CreditPaymentItemCreateApi = {
    bank_name: string;
    bank_approved_amount: number;
    bank_monthly_payment: number;
    bank_payment_date: string;
    order_idx?: number;
};

export type CreditPaymentItemUpdateApi = Partial<CreditPaymentItemCreateApi>;

/** --- mappers --- */
export function paymentItemFromApi(it: CreditPaymentItemOutApi): CreditPaymentItemOut {
    return {
        id: it.id,
        bank_name: it.bank_name,
        approved_amount: it.bank_approved_amount,
        monthly_payment: it.bank_monthly_payment,
        payment_date: it.bank_payment_date,
        order_idx: it.order_idx,
    };
}

export function paymentItemToCreateApi(p: CreditPaymentItemCreate): CreditPaymentItemCreateApi {
    return {
        bank_name: p.bank_name,
        bank_approved_amount: p.approved_amount,
        bank_monthly_payment: p.monthly_payment,
        bank_payment_date: p.payment_date,
        order_idx: p.order_idx,
    };
}

export function paymentItemToUpdateApi(p: CreditPaymentItemUpdate): CreditPaymentItemUpdateApi {
    const out: CreditPaymentItemUpdateApi = {};
    if (p.bank_name !== undefined) out.bank_name = p.bank_name
    if (p.approved_amount !== undefined) out.bank_approved_amount = p.approved_amount;
    if (p.monthly_payment !== undefined) out.bank_monthly_payment = p.monthly_payment;
    if (p.payment_date !== undefined) out.bank_payment_date = p.payment_date;
    if (p.order_idx !== undefined) out.order_idx = p.order_idx;
    return out;
}

export type ReminderStatus = "new" | "in_progress" | "done" | "overdue";

export type CreditReminderOut = {
    id: string;
    credit_id: string;
    created_by: string;
    remind_at: string | null;
    status: ReminderStatus;
    comment: string | null;
    created_at: string;
};