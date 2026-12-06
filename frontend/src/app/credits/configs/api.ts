// api.ts
import UserStorage from "@/services/UserStorage";
import type {
    CreditPaymentItemCreate,
    CreditPaymentItemUpdate,
    CreditPaymentItemOutApi, CreditReminderOut,
} from "./types";
import {
    paymentItemFromApi,
    paymentItemToCreateApi,
    paymentItemToUpdateApi,
} from "./types";
import {DeletedFilter} from "@/app/credits/configs/config";
import {http} from "@/lib/http";

/* ---------------------------------- helpers ---------------------------------- */

function normSearch(q?: string) {
    const s = q?.replace(/\s+/g, " ").trim();
    return s && s.length ? s : undefined;
}

/* ----------------------------------- lists ----------------------------------- */

export async function fetchCredits(
    skip: number,
    limit: number,
    statuses?: string[],
    search?: string,
    deleted?: DeletedFilter
) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    const qs = new URLSearchParams();
    qs.set("skip", String(skip));
    qs.set("limit", String(limit));

    if (deleted) qs.set("deleted", deleted);
    (statuses ?? []).forEach((s) => qs.append("statuses", s));

    const q = normSearch(search);
    if (q) qs.set("search", q);

    // TODO add to broker server side user_id getting
    const base = `/api/dashboard/${user.role.toLowerCase()}/credits`

    const path = `${base}?${qs.toString()}`;

    const json = await http<any>(path, {
        cache: "no-store",
        tag: "credits.list",
    });

    const credits =
        Array.isArray(json?.credits) ? json.credits :
            Array.isArray(json?.items) ? json.items :
                [];

    const total = Number(json?.total ?? credits.length);
    return {credits, total};
}

export async function fetchApplications(
    skip: number,
    limit: number,
    search?: string,
    deleted?: DeletedFilter
) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    const qs = new URLSearchParams();
    qs.set("skip", String(skip));
    qs.set("limit", String(limit));

    const q = normSearch(search);
    if (q) qs.set("search", q);
    if (deleted) qs.set("deleted", deleted);

    const base = `/api/dashboard/${user.role.toLowerCase()}/applications`

    // const base =
    //     user.role === "ADMIN"
    //         ? `/api/dashboard/admin/applications`
    //         : `/api/dashboard/broker/applications`;

    const path = `${base}?${qs.toString()}`;

    const json = await http<any>(path, {
        cache: "no-store",
        tag: "applications.list",
    });

    const applications =
        Array.isArray(json?.applications) ? json.applications :
            Array.isArray(json?.items) ? json.items :
                [];

    const total = Number(json?.total ?? applications.length);
    return {applications, total};
}

export async function fetchApplicationOne(id: string) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    return http(`/api/dashboard/${user.role.toLowerCase()}/application/${id}`, {
        cache: "no-store",
        tag: "application.one",
    });
}

export async function fetchCreditOne(id: string) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    return http(`/api/dashboard/${user.role.toLowerCase()}/credit/${id}`, {
        cache: "no-store",
        tag: "application.one",
    });
}

export async function adminUpdateCredit(id: string, patch: any) {
    return http(`/api/dashboard/admin/credit/${id}`, {
        method: "PATCH",
        json: patch,
        tag: "admin.credits.update",
    });
}

export async function adminUpdateApplication(id: string, patch: any) {
    return http(`/api/dashboard/admin/application/${id}`, {
        method: "PATCH",
        json: patch,
        cache: "no-store",
        tag: "admin.application.update",
    });
}

export async function changeStatus(credit_id: string, status: string) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    const path =
        user.role === "ADMIN"
            ? `/api/dashboard/admin/credit/${credit_id}/status`
            : `/api/dashboard/broker/credit/${credit_id}/status`;

    return http(path, {
        method: "PATCH",
        json: {status},
        tag: "credits.status",
    });
}

export async function adminCreateCredit(application_id: string) {
    return http(`/api/dashboard/admin/credit`, {
        method: "POST",
        json: {application_id},
        tag: "admin.credits.create",
    });
}

export async function adminDeleteCredit(id: string) {
    await http(`/api/dashboard/admin/credit/${id}`, {
        method: "DELETE",
        tag: "admin.credits.delete",
    });
    return true;
}

export async function adminDeleteApplication(id: string) {
    await http(`/api/dashboard/admin/application/${id}/deactivate`, {
        method: "PATCH",
        tag: "admin.user.deactivate",
    });
    return true;
}

export async function adminHardDeleteApplication(id: string) {
    await http(`/api/dashboard/admin/hard/application/${id}`, {
        method: "DELETE",
        tag: "admin.user.deleted",
    });
    return true;
}

export async function adminRestoreApplication(id: string) {
    await http(`/api/dashboard/admin/application/${id}/restore`, {
        method: "PATCH",
        tag: "admin.user.restore",
    });
    return true;
}

export async function addComment(credit_id: string, text: string) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    const path =
        user.role === "ADMIN"
            ? `/api/dashboard/admin/credit/${credit_id}/comment`
            : `/api/dashboard/broker/credit/${credit_id}/comment`;

    return http(path, {
        method: "POST",
        json: {text},
        tag: "credits.comment",
    });
}

/* ------------------------- payment items (banks) ------------------------- */

export async function listPaymentItems(credit_id: string) {
    const user = UserStorage.get();
    if (!user) throw new Error("User not found in storage");

    const items = await http<CreditPaymentItemOutApi[]>(
        `/api/dashboard/${user.role.toLowerCase()}/credit/${credit_id}/payment-items`,
        {
            tag: "credits.payment_items.list",
        }
    );

    return (items ?? []).map(paymentItemFromApi);
}

// keep /admin when creation and editing are restricted to administrators
export async function adminCreatePaymentItem(credit_id: string, payload: CreditPaymentItemCreate) {
    const created = await http<CreditPaymentItemOutApi>(
        `/api/dashboard/admin/credit/${credit_id}/payment-items`,
        {
            method: "POST",
            json: paymentItemToCreateApi(payload),
            tag: "admin.credits.payment_items.create",
        }
    );
    return created ? paymentItemFromApi(created) : (created as any);
}

export async function adminPatchPaymentItem(
    credit_id: string,
    item_id: string,
    patch: CreditPaymentItemUpdate
) {
    const updated = await http<CreditPaymentItemOutApi>(
        `/api/dashboard/admin/credit/${credit_id}/payment-items/${item_id}`,
        {
            method: "PATCH",
            json: paymentItemToUpdateApi(patch),
            tag: "admin.credits.payment_items.patch",
        }
    );
    return updated ? paymentItemFromApi(updated) : (updated as any);
}

export async function adminDeletePaymentItem(credit_id: string, item_id: string) {
    await http<void>(
        `/api/dashboard/admin/credit/${credit_id}/payment-items/${item_id}`,
        {
            method: "DELETE",
            tag: "admin.credits.payment_items.delete",
        }
    );
    return true;
}

export type CreditReminderPayload = {
    remind_at: string | null;
    comment?: string | null;
};

export async function upsertCreditReminder(
    creditId: string,
    payload: CreditReminderPayload,
) {
    return http<CreditReminderOut>(`/api/dashboard/credits/reminders/${creditId}/my`, {
        method: "PUT",
        json: payload,
        tag: "credits.reminders.upsert",
    });
}

export async function markCreditReminderDone(creditId: string) {
    return http<CreditReminderOut>(`/api/dashboard/credits/reminders/${creditId}/my/done`, {
        method: "PATCH",
        tag: "credits.reminders.done",
    });
}

export async function deleteCreditReminder(creditId: string) {
    await http<void>(`/api/dashboard/credits/reminders/${creditId}/my`, {
        method: "DELETE",
        tag: "credits.reminders.delete",
    });

    return true;
}