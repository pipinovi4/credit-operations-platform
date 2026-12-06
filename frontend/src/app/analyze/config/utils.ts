import {
    FIELD_TITLES_RU,
    FIELD_VALUE_LABELS_RU,
    COMMON_VALUE_LABELS_RU,
    LS_CACHE_KEY,
    LS_STATE_KEY,
} from "@/app/analyze/config/config";
import {RoleKey} from "@/app/analyze/config/types";
import {PersistedUI} from "@/app/analyze/config/types";

export function isUrl(s: any) {
  return typeof s === "string" && /^https?:\/\//i.test(s);
}

export function isPrimitive(v: any) {
  return v === null || ["string", "number", "boolean"].includes(typeof v);
}

export function getLabel(k: string) {
    return FIELD_TITLES_RU[k] ?? k.replace(/_/g, " ").replace(/\b\w/g, (ch) => ch.toUpperCase());
}

export function coerceValue(raw: unknown, original: unknown) {
    const s = typeof raw === 'string' ? raw : String(raw ?? '');
    const v = s.trim();

    if (v === '') return null;

    const looksLikeJson =
        (v.startsWith('{') && v.endsWith('}')) ||
        (v.startsWith('[') && v.endsWith(']'));
    if (looksLikeJson) {
        try {
            return JSON.parse(v);
        } catch {
        }
    }

    if (typeof original === 'boolean') {
        if (v.toLowerCase() === 'true') return true;
        if (v.toLowerCase() === 'false') return false;
    }

    if (typeof original === 'number') {
        const n = Number(v);
        if (Number.isFinite(n)) return n;
    }

    if (Array.isArray(original)) {
        return v.split(',').map((x) => x.trim()).filter(Boolean);
    }

    if (original == null) {
        if (/^-?\d+(\.\d+)?$/.test(v)) {
            const n = Number(v);
            if (Number.isFinite(n)) return n;
        }
        if (v.toLowerCase() === 'true') return true;
        if (v.toLowerCase() === 'false') return false;
    }

    return s;
}

export function isIsoDateLike(v: any) {
    return typeof v === "string" && /^\d{4}-\d{2}-\d{2}T/.test(v);
}

export function formatByKey(key: string, v: any) {
    if (v === null || v === undefined || v === "") return "—";

    // do not format IDs as numbers
    if (key === "telegram_id" || key.endsWith("_id")) return String(v);

    if (typeof v === "boolean") return v ? "Yes" : "No";
    if (typeof v === "number") return v.toLocaleString();

    if (isIsoDateLike(v)) {
        const d = new Date(v);
        return isNaN(d.getTime()) ? String(v) : d.toLocaleString();
    }

    return String(v);
}

export const loadUIState = (): PersistedUI | null => {
    try {
        return JSON.parse(localStorage.getItem(LS_STATE_KEY) ?? 'null');
    } catch {
        return null;
    }
};

export const saveUIState = (s: PersistedUI) => localStorage.setItem(LS_STATE_KEY, JSON.stringify(s));

export function getByPath(obj: any, path: string) {
    return String(path)
        .split('.')
        .reduce((acc, k) => (acc == null ? undefined : acc[k]), obj);
}

export function normalizeRole(role?: string | null): RoleKey {
    const value = String(role ?? '').trim().toLowerCase();

    if (value === 'admin') return 'admin';
    if (value === 'worker') return 'worker';
    if (value === 'broker') return 'broker';

    if (
        value === 'team_lead' ||
        value === 'teamlead' ||
        value === 'team-lead' ||
        value === 'team lead'
    ) {
        return 'team_lead';
    }

    return 'worker';
}

/* local helpers */
export function getRole(): RoleKey {
    if (typeof window === 'undefined') {
        return 'worker';
    }

    const rawUser = localStorage.getItem('user');

    if (!rawUser) {
        return 'worker';
    }

    try {
        const user = JSON.parse(rawUser);

        return normalizeRole(user?.role);
    } catch {
        return 'worker';
    }
}

export const getUserId = (): string | null => {
    try {
        return JSON.parse(localStorage.getItem("user") ?? "null")?.id ?? null;
    } catch {
        return null;
    }
};

export function translateFieldValueRu(fieldKey: string, value: unknown): unknown {
    if (typeof value === "string") {
        return FIELD_VALUE_LABELS_RU[fieldKey]?.[value] ?? COMMON_VALUE_LABELS_RU[value] ?? value;
    }

    if (Array.isArray(value)) {
        return value.map((item) =>
            typeof item === "string"
                ? FIELD_VALUE_LABELS_RU[fieldKey]?.[item] ?? COMMON_VALUE_LABELS_RU[item] ?? item
                : item
        );
    }

    return value;
}