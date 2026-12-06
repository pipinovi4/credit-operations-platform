import {useCallback, useEffect, useMemo, useRef, useState} from "react";
import {http} from "@/lib/http";

type BucketState<T> = {
    rows: T[];
    total: number;
    skip: number;
    serverSkip: number;
    loading: boolean;
    done: boolean;
    error: string | null;
};

type LazyBucketParams<T> = {
    /** base url: "/api/.../filter/bucket/" or absolute */
    baseUrl?: string;

    /** array key in the response: "applications" | "workers" | "promotions" ... */
    listKey?: string;

    /** total key in the response (default: “total”) */
    totalKey?: string;

    pageSize: number;
    initialSkip?: number;

    searchTerm?: string;
    extraParams?: Record<string, string | number | boolean | undefined | null>;

    /** when /:id must be substituted */
    resolveUrl?: (baseUrl: string) => string;

    mapRow?: (raw: any) => T;

    /** for a non-standard backend response */
    parseResponse?: (json: any) => { list: any[]; total: number };

    enabled?: boolean;

    /** deduplication */
    getRowId?: (row: T) => string | number | null | undefined;

    /** pass http() options */
    timeoutMs?: number;
    noAuthRetry?: boolean;
    tag?: string;
};

export default function useLazyBucket<T = any>({
                                                   baseUrl,
                                                   listKey,
                                                   totalKey = "total",
                                                   pageSize,
                                                   initialSkip = 0,
                                                   searchTerm = "",
                                                   extraParams,
                                                   resolveUrl,
                                                   mapRow,
                                                   parseResponse,
                                                   enabled = true,
                                                   getRowId = (r: any) => r?.id,

                                                   timeoutMs,
                                                   noAuthRetry,
                                                   tag = "lazy-bucket",
                                               }: LazyBucketParams<T>) {
    const [state, setState] = useState<BucketState<T>>({
        rows: [],
        total: 0,
        skip: initialSkip,
        serverSkip: initialSkip,
        loading: false,
        done: false,
        error: null,
    });
    const inFlightRef = useRef(false);
    const stateRef = useRef(state);
    useEffect(() => {
        stateRef.current = state;
    }, [state]);

    const buildUrl = useCallback(
        (skip: number) => {
            if (!baseUrl) return null;

            const finalBase = resolveUrl ? resolveUrl(baseUrl) : baseUrl;

            const params = new URLSearchParams();
            params.set("skip", String(skip));
            params.set("limit", String(pageSize));

            const q = searchTerm.trim();
            if (q) params.set("q", q);

            if (extraParams) {
                Object.entries(extraParams).forEach(([k, v]) => {
                    if (v === undefined || v === null || v === "") return;
                    params.set(k, String(v));
                });
            }

            return `${finalBase}?${params.toString()}`;
        },
        [baseUrl, resolveUrl, pageSize, searchTerm, extraParams]
    );

    const parse = useCallback(
        (json: any): { list: any[]; total: number } => {
            if (parseResponse) return parseResponse(json);

            if (!listKey) {
                throw new Error("useLazyBucket: listKey or parseResponse is required");
            }

            const list = Array.isArray(json?.[listKey]) ? json[listKey] : [];
            const total = Number(json?.[totalKey] ?? 0);

            return {list, total};
        },
        [parseResponse, listKey, totalKey]
    );

    const fetchPage = useCallback(
        async (reset = false) => {
            if (!enabled || !baseUrl) return;

            // sync lock
            if (inFlightRef.current) return;
            inFlightRef.current = true;

            try {
                const current = stateRef.current;
                if (!reset && current.done) return;

                const nextSkip = reset ? 0 : current.serverSkip;
                console.log("FETCH", { reset, nextSkip, pageSize });
                const url = buildUrl(nextSkip);
                if (!url) return;

                // pre-request state
                setState((prev) => ({
                    ...prev,
                    loading: true,
                    error: null,
                    ...(reset ? {rows: [], skip: 0, serverSkip: 0, total: 0, done: false} : {}),
                }));

                const json = await http<any>(url, {method: "GET", timeoutMs, noAuthRetry, tag});
                const {list, total} = parse(json);
                const mapped: T[] = mapRow ? list.map(mapRow) : (list as T[]);

                setState((prev) => {
                    const oldRows = reset ? [] : prev.rows;

                    // dedup (safe for undefined ids)
                    const oldIds = new Set(
                        oldRows
                            .map((r) => getRowId(r))
                            .filter((id) => id !== null && id !== undefined)
                            .map(String)
                    );

                    const uniq = mapped.filter((r) => {
                        const id = getRowId(r);
                        if (id === null || id === undefined) return true;
                        const key = String(id);
                        if (oldIds.has(key)) return false;
                        oldIds.add(key);
                        return true;
                    });

                    const rows = [...oldRows, ...uniq];

                    // ✅ serverSkip = how many records the backend actually returned (independent of deduplication)
                    const nextServerSkip = (reset ? 0 : prev.serverSkip) + mapped.length;

                    const done =
                        mapped.length < pageSize ||
                        rows.length >= (total || prev.total);

                    return {
                        ...prev,
                        loading: false,
                        rows,
                        total: total || prev.total,
                        skip: rows.length,              // UI count
                        serverSkip: nextServerSkip,     // ✅ important
                        done,
                        error: null,
                    };
                });
            } catch (e: any) {
                setState((prev) => ({
                    ...prev,
                    loading: false,
                    error: e?.bodyText ?? e?.message ?? "Fetch error",
                }));
            } finally {
                inFlightRef.current = false;
            }
        },
        [enabled, baseUrl, buildUrl, parse, mapRow, getRowId, pageSize, timeoutMs, noAuthRetry, tag]
    );

    // reset when request parameters change
    const depsKey = useMemo(() => {
        return JSON.stringify({
            baseUrl,
            pageSize,
            searchTerm: searchTerm.trim(),
            extraParams,
            listKey,
            totalKey,
            enabled,
        });
    }, [baseUrl, pageSize, searchTerm, extraParams, listKey, totalKey, enabled]);

    useEffect(() => {
        if (!enabled) return;
        fetchPage(true);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [depsKey]);

    return {
        ...state,
        refetch: () => fetchPage(true),
        loadMore: () => fetchPage(false),
        setRows: (rows: T[]) =>
            setState((prev) => ({...prev, rows, skip: rows.length})),
    };
}