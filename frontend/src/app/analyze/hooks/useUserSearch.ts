'use client';

import {useState, useCallback} from 'react';
import UserStorage from '@/services/UserStorage';
import {searchUsersApi} from "@/app/analyze/config/api";
import {SearchField, UserRow} from "@/app/analyze/config/types";

export const useUserSearch = (baseEndpoint: string, field: SearchField, listKey?: string) => {
    const [loading, setLoading] = useState(false);
    const [rows, setRows] = useState<UserRow[]>([]);
    const [error, setError] = useState<string | null>(null);

    // @ts-ignore
    const userId = (UserStorage.get()?.id as string) || null;

    const runSearch = useCallback(
        async (value: string, extraParams?: Record<string, string | boolean | null>) => {
            if (!value.trim()) return [];

            setLoading(true);
            setError(null);

            try {
                const json = await searchUsersApi(
                    baseEndpoint,
                    field.param,
                    value,
                    extraParams,
                );

                const listRaw =
                    Array.isArray(json)
                        ? json
                        : listKey
                            ? (json?.[listKey] ?? [])
                            : (json?.items ?? json?.results ?? json?.users ?? json?.applications ?? json?.clients ?? []);

                const list: UserRow[] = Array.isArray(listRaw) ? listRaw : [];

                const norm = list.map((u) => ({
                    ...u,
                    created_at: u.created_at || "", // ✅ this previously used “or taken_by...”; that was clearly a bug and should not be mixed in
                }));

                setRows(norm);
                return norm;
            } catch (e: any) {
                setError(e?.bodyText ?? e?.message ?? "Network error");
                setRows([]);
                return [];
            } finally {
                setLoading(false);
            }
        },
        [baseEndpoint, field.param, userId, listKey]
    );

    return {loading, rows, error, setRows, runSearch};
};
