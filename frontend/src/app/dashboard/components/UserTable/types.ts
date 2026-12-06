/* ───────────────────────────── Base types ───────────────────────────── */

export type Row = { id: string } & Record<string, any>;

export type RowMapper = (raw: any) => Row;

/* ───────────────────────────── Modal bucket ──────────────────────────── */

export type ModalBucketState = {
  data: Row[];
  total: number;
  skip: number;        // UI unique count
  serverSkip: number;  // ✅ added
  loading: boolean;
  done: boolean;
  error: string | null;
};

/* ───────────────────────────── Table props ─────────────────────────── */

export type UserTableProps = {
    labels: string[];
    userBucketURL: string[];
    getFullUserURL: string[];
    requiresId: boolean;

    tableHeads: string[][];     // table headers by role
    rowMappers: RowMapper[];    // raw-to-Row converters by role
    colKeys?: string[][];

    pageSize?: number;
    fixed?: boolean;
    expandedModalTitle?: string;
};

/* ──────────────────────────── Mapper functions ─────────────────────────── */

import {formatDate} from './utils';

/* client */
export const mapAdminApplication: RowMapper = (r) => ({
    id: r.id,
    name: r.data?.full_name ?? '—',
    phone: r.data?.phone ?? '—',
    fact_address: r.data?.actual_address ?? r.data?.reg_address ?? '—',
    date: formatDate(r.created_at) ?? '—',
});

export const mapWorkerApplication: RowMapper = (r) => ({
    id: r.id,
    name: r.data?.full_name ?? '—',
    phone: r.data?.phone ?? '—',
    fact_address: r.data?.actual_address ?? r.data?.reg_address ?? '—',
    date: formatDate(r.taken_at_worker) ?? '—',
});

export const mapBrokerApplication: RowMapper = (r) => ({
    id: r.id,
    name: r.data?.full_name ?? '—',
    phone: r.data?.phone ?? '—',
    fact_address: r.data?.actual_address ?? r.data?.reg_address ?? '—',
    date: formatDate(r.taken_at_broker) ?? '—',
});

/* worker */
export const mapWorker: RowMapper = (r) => ({
    id: r.id,
    email: r.email ?? '—',
    user: r.username ?? '—',
    date: formatDate(r.created_at) ?? '-',
});

/* broker */
export const mapBroker: RowMapper = (r) => ({
    id: r.id,
    email: r.email ?? '—',
    company: r.company_name ?? '—',
    region: r.region?.join(', ') ?? '—',
    date: formatDate(r.created_at) ?? '-',
});

/* default when no mapper is provided */
export const defaultMapper: RowMapper = (r) => ({
    id: r.id ?? (typeof crypto?.randomUUID === 'function'
        ? crypto.randomUUID()
        : Math.random().toString(36).slice(2)),
    ...r,
});

/* ───────────────────────────── Helpers ───────────────────────────── */

export const formatMoney = (n?: number | null, currency = "RUB") =>
    typeof n === "number"
        ? n.toLocaleString("ru-RU", {
            style: "currency",
            currency,
            maximumFractionDigits: 0,
        })
        : "—";

// /* credit */
// export const mapCreditRow: RowMapper = (r) => ({
//     id: r.id,
//     date: formatDate(r.issued_at) ?? "-",
//     application: r.application?.data.full_name
//         ?? r.application.data.full_name
//         ?? (r.application_id ? `${String(r.application_id).slice(0, 8)}…` : "—"),
//     amount: formatMoney(r.amount),
//     approved: formatMoney(r.approved_amount),
//     status: r.status ?? "new",
// });

/* ────────────────────────────── Constants ────────────────────────────── */

export const ROW_HEIGHT = 48;
