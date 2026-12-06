/* utils.ts
 * --------------------------------------------------------------
 *  🔹 formatDate     –  ISO → DD.MM.YYYY
 *  🔹 mapApplication      –  raw → Row   (role "application")
 *  🔹 mapWorker      –  raw → Row   (role "worker")
 *  🔹 mapBroker      –  raw → Row   (role "broker")
 *  🔹 defaultMapper  –  fallback converter
 *  🔹 mapRawToRows   –  thin wrapper around defaultMapper
 *  🔹 parseBucketResponse –  { list, total } from any backend format
 * -------------------------------------------------------------- */

import { Row } from './types';

/* ─────────────── helpers ─────────────── */

/** ISO string → "DD.MM.YYYY" or "—" */
export const formatDate = (iso?: string): string => {
    if (!iso) return '—';
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return '—';
    return `${d.getDate().toString().padStart(2, '0')}.` +
        `${(d.getMonth() + 1).toString().padStart(2, '0')}.` +
        d.getFullYear();
};

/* ─────────────── Row mappers by role ─────────────── */

/** fallback, when no custom mapper is supplied */
export const defaultMapper = (r: any): Row => ({
    ...r,
    id: r.id ??
        (typeof crypto?.randomUUID === 'function'
            ? crypto.randomUUID()
            : Math.random().toString(36).slice(2)),
});

/** Retained for backward compatibility: raw[] → Row[] */
export const mapRawToRows = (raw: any[]): Row[] => raw.map(defaultMapper);

/* ─────────────── backend → { list, total } ─────────────── */

/**
 *  Supported formats:
 *   – plain array (server returned an array directly)
 *   – { applications: [...], total }
 *   – { items: [...], total }
 *   – { workers: [...] }
 *   – { brokers: [...] }
 *   – { value: [...] }
 *   – { results: [...] }  // as a fallback
 */
export const parseBucketResponse = (
    j: any,
): { list: any[]; total: number } => {
    /* 1) server returned an array directly */
    if (Array.isArray(j)) {
        return { list: j, total: j.length };
    }

    /* 2) find the first key containing an array */
    const keys = [
        'applications',
        'items',
        'value',
        'workers',
        'brokers',
        'results',
    ] as const;

    const found = keys.find((k) => Array.isArray(j?.[k]));
    const list: any[] = found ? j[found] : [];

    /* 3) total */
    const total = typeof j?.total === 'number' ? j.total : list.length;

    return { list, total };
};
