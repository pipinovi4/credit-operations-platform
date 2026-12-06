// src/lib/http.ts
import {api} from "@/lib/api";

/** ---------------- Error ---------------- */
export class HttpError extends Error {
    constructor(
        public status: number,
        public bodyText: string,
        public url?: string,
        public method?: string,
        public requestId?: string
    ) {
        super(`${status}: ${bodyText}`);
        this.name = "HttpError";
    }
}

type Json = Record<string, any>;

type HttpInit = RequestInit & {
    json?: Json;
    /** override timeout (ms) */
    timeoutMs?: number;
    /** if true, won't try refresh/retry on 401 */
    noAuthRetry?: boolean;
    /** optional tag to show in logs */
    tag?: string;
};

const DEFAULT_TIMEOUT_MS = 20_000;

/** Change to your real endpoint */
const REFRESH_PATH = "/api/session/refresh";

/** enable debug logs (dev only) */
const DEBUG =
    typeof window !== "undefined" &&
    (process.env.NODE_ENV !== "production") &&
    (globalThis as any).__HTTP_DEBUG__ !== false; // you can set window.__HTTP_DEBUG__ = false

let refreshPromise: Promise<boolean> | null = null;

export function resetAuthExpiredFlag() {
    fired = false;
}

/** ---------------- Helpers ---------------- */
function isAbsoluteUrl(s: string) {
    return /^https?:\/\//i.test(s);
}

function safeJsonStringify(v: any) {
    try {
        return JSON.stringify(v);
    } catch {
        return "[unserializable json]";
    }
}

function genRequestId() {
    // lightweight request id for log correlation
    return `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
}

async function readBody(res: Response): Promise<{ text: string; json: any | undefined }> {
    // Prefer JSON if server says JSON, otherwise read text.
    const ct = res.headers.get("content-type") || "";
    if (ct.includes("application/json")) {
        try {
            const j = await res.json();
            return {text: safeJsonStringify(j), json: j};
        } catch {
            // fallback to text
        }
    }
    const text = await res.text().catch(() => "");
    // try to parse json even if content-type is wrong
    try {
        const j = JSON.parse(text);
        return {text, json: j};
    } catch {
        return {text, json: undefined};
    }
}

async function refreshSession(): Promise<boolean> {
    if (!refreshPromise) {
        refreshPromise = (async () => {
            const attempt = async () => {
                const r = await fetch(api(REFRESH_PATH), {
                    method: "POST",
                    credentials: "include",
                });
                return r.ok;
            };

            // 1) first attempt
            if (await attempt()) return true;

            // 2) if another tab just refreshed the cookie, give the browser a moment and retry
            await new Promise((r) => setTimeout(r, 250));
            return await attempt();
        })().finally(() => {
            refreshPromise = null;
        });
    }
    return refreshPromise;
}

let onAuthExpired: null | (() => void | Promise<void>) = null;
let fired = false;

export function setOnAuthExpired(handler: () => void | Promise<void>) {
    onAuthExpired = handler;
}

async function fireAuthExpiredOnce() {
    if (fired) return;
    fired = true;
    try {
        await onAuthExpired?.();
    } catch {
    }
}

function getDefaultHttpMessage(status: number): string {
    switch (status) {
        case 400:
            return "Invalid request.";
        case 401:
            return "Your session has expired. Please sign in again.";
        case 403:
            return "You do not have permission to perform this action.";
        case 404:
            return "The requested resource was not found.";
        case 408:
            return "The request timed out.";
        case 409:
            return "Data conflict. Please refresh the page.";
        case 422:
            return "Data validation error.";
        case 429:
            return "Too many requests. Wait a moment and try again.";
        case 500:
            return "Internal server error.";
        case 502:
            return "The server is temporarily unavailable. Please try again later.";
        case 503:
            return "The service is temporarily unavailable. Please try again later.";
        case 504:
            return "The server is taking too long to respond. Please try again.";
        default:
            return `Request error (${status}).`;
    }
}

function looksLikeHtml(text?: string): boolean {
    if (!text) return false;
    const s = text.trim().toLowerCase();
    return s.startsWith("<!doctype html") || s.startsWith("<html") || s.includes("<body") || s.includes("<title");
}

function extractErrorMessage(
    parsed: unknown,
    text: string | undefined,
    status: number,
): string {
    if (parsed && typeof parsed === "object") {
        const obj = parsed as Record<string, unknown>;

        const candidates = [
            obj.detail,
            obj.message,
            obj.error,
            obj.title,
        ];

        for (const candidate of candidates) {
            if (typeof candidate === "string" && candidate.trim()) {
                return candidate.trim();
            }
        }

        if (Array.isArray(obj.detail) && obj.detail.length > 0) {
            const first = obj.detail[0];
            if (typeof first === "string" && first.trim()) {
                return first.trim();
            }
            if (first && typeof first === "object") {
                const msg =
                    (typeof (first as any).msg === "string" && (first as any).msg) ||
                    (typeof (first as any).message === "string" && (first as any).message);

                if (msg && msg.trim()) {
                    return msg.trim();
                }
            }
        }
    }

    if (typeof text === "string" && text.trim()) {
        if (looksLikeHtml(text) || status >= 500) {
            return getDefaultHttpMessage(status);
        }
        return text.trim();
    }

    return getDefaultHttpMessage(status);
}

export async function http<T = any>(path: string, init: HttpInit = {}): Promise<T> {
    const {
        json,
        headers,
        timeoutMs = DEFAULT_TIMEOUT_MS,
        noAuthRetry = false,
        tag,
        ...rest
    } = init;

    const method = (rest.method || (json ? "POST" : "GET")).toUpperCase();
    const url = isAbsoluteUrl(path) ? path : api(path);

    const requestId = genRequestId();

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);

    const finalHeaders: Record<string, string> = {
        ...(json ? {"Content-Type": "application/json"} : {}),
        ...(headers as any),
        "X-Request-Id": requestId,
    };

    const doFetch = async () => {
        return fetch(url, {
            ...rest,
            method,
            credentials: "include",
            headers: finalHeaders,
            body: json ? JSON.stringify(json) : rest.body,
            signal: controller.signal,
        });
    };

    const log = (...args: any[]) => {
        if (!DEBUG) return;
        console.log("[http]", {requestId, tag, method, url}, ...args);
    };

    try {
        log("→ request", json ? json : undefined);

        let res = await doFetch();

        // 401 handling (access expired)
        if (res.status === 401 && !noAuthRetry) {
            log("401 → trying refresh");
            const ok = await refreshSession();

            if (!ok) {
                await fireAuthExpiredOnce();
                throw new HttpError(
                    401,
                    "Your session has expired. Please sign in again.",
                    url,
                    method,
                    requestId,
                );
            }

            log("refresh OK → retry");
            res = await doFetch();
        }

        // 204
        if (res.status === 204) {
            log("← 204");
            return undefined as T;
        }

        const {text, json: parsed} = await readBody(res);

        if (!res.ok) {
            const msg = extractErrorMessage(parsed, text, res.status);
            log("← error", res.status, msg);
            throw new HttpError(res.status, msg, url, method, requestId);
        }

        log("← ok", res.status);
        return (parsed !== undefined ? parsed : (text as any)) as T;
    } catch (e: any) {
        if (e?.name === "AbortError") {
            throw new HttpError(
                0,
                `Request timeout (${timeoutMs} ms).`,
                url,
                method,
                requestId,
            );
        }

        if (e instanceof HttpError) throw e;

        throw new HttpError(
            0,
            e?.message?.trim?.() || "Network error. Check your connection and try again.",
            url,
            method,
            requestId,
        );
    } finally {
        clearTimeout(timer);
    }
}