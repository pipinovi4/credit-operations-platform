// src/app/analyze/hooks/useAnalyzeListState.ts
import React, {useEffect, useMemo, useRef, useState} from "react";
import {DropdownOption} from "@/components/ui/Select";
import useLazyBucket from "@/lib/hooks/useLazyBucket";
import {useDebounce} from "@/lib/hooks/useDebounce";

import {ANALYZE_CFG} from "@/app/analyze/config/config";
import {loadUIState, saveUIState} from "@/app/analyze/config/utils";
import type {
    EntityKey,
    RoleKey,
    StatusFilter,
    UserRow,
    ViewModeType,
} from "@/app/analyze/config/types";

type Params = {
    role: RoleKey;
    viewMode: ViewModeType;
};

export default function useAnalyzeListState({role, viewMode}: Params) {
    const roleCfg = ANALYZE_CFG[role];

    const entityKeys = Object.keys(roleCfg.entities) as EntityKey[];

    const persisted = loadUIState();

    const [entityIx, setEntityIx] = useState(
        Math.max(0, Math.min(persisted?.entity ?? 0, entityKeys.length - 1))
    );
    const [fieldIx, setFieldIx] = useState(persisted?.field ?? 0);
    const [query, setQuery] = useState(persisted?.query ?? "");
    const [status, setStatus] = useState<StatusFilter>(
        persisted?.status ?? "active"
    );

    const safeEntityIx = Math.max(0, Math.min(entityIx, entityKeys.length - 1));
    const activeEntityKey = entityKeys[safeEntityIx];

    const entityCfg = roleCfg.entities[activeEntityKey]!;

    const debouncedQuery = useDebounce(query, 350);

    const is_deleted =
        role !== "admin"
            ? null
            : status === "deleted"
                ? true
                : status === "active"
                    ? false
                    : null;

    const safeFieldIx = Math.max(
        0,
        Math.min(fieldIx, entityCfg.fields.length - 1)
    );

    const field = entityCfg.fields[safeFieldIx];

    useEffect(() => {
        setEntityIx((ix) => Math.max(0, Math.min(ix, entityKeys.length - 1)));
    }, [role, entityKeys.length]);

    useEffect(() => {
        setFieldIx(0);
    }, [safeEntityIx]);

    useEffect(() => {
        saveUIState({
            entity: entityIx,
            field: fieldIx,
            query,
            status,
        });
    }, [entityIx, fieldIx, query, status]);

    const fieldOptions: DropdownOption<string>[] = entityCfg.fields.map((f, i) => ({
        value: String(i),
        label: f.label,
    }));

    const entityOptions: DropdownOption<string>[] = entityKeys.map((k, i) => ({
        value: String(i),
        label: roleCfg.entities[k]!.entityLabel,
    }));

    const extraParams = useMemo(() => {
        const p: Record<string, any> = {};

        if (is_deleted !== null) {
            p.is_deleted = is_deleted;
        }

        const q = debouncedQuery.trim();

        if (q) {
            p[field.param] = q;
        }

        return p;
    }, [debouncedQuery, field.param, is_deleted]);

    const bucket = useLazyBucket<UserRow>({
        baseUrl: entityCfg.endpoint,
        pageSize: roleCfg.pageSize,
        enabled: viewMode === "list" && !!entityCfg.endpoint,

        parseResponse: (json) => {
            const listKey = Object.keys(json ?? {}).find((k) =>
                Array.isArray(json?.[k])
            );
            const list = listKey ? json[listKey] : [];
            const total = Number(json?.total ?? list.length ?? 0);

            return {
                list,
                total,
            };
        },

        extraParams,

        mapRow: (u: any) => ({
            ...u,
            created_at: u.created_at || "",
        }),

        tag: `analyze:${role}:${activeEntityKey}:${field.param}:${status}`,
    });

    const sentinelRef = useRef<HTMLDivElement | null>(null);
    const gateRef = useRef(false);

    useEffect(() => {
        if (!bucket.loading) {
            gateRef.current = false;
        }
    }, [bucket.loading]);

    useEffect(() => {
        if (viewMode !== "list") return;
        if (bucket.loading || bucket.done) return;

        const target = sentinelRef.current;
        if (!target) return;

        const io = new IntersectionObserver(
            async (entries) => {
                if (!entries[0]?.isIntersecting) return;
                if (gateRef.current) return;

                gateRef.current = true;
                await bucket.loadMore();
            },
            {
                root: null,
                rootMargin: "600px",
                threshold: 0.01,
            }
        );

        io.observe(target);

        return () => io.disconnect();
    }, [viewMode, bucket.loading, bucket.done, bucket.loadMore]);

    const onSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        await bucket.refetch();
    };

    return {
        roleCfg,
        entityKeys,

        entityIx,
        setEntityIx,

        fieldIx,
        setFieldIx,

        query,
        setQuery,

        status,
        setStatus,

        safeEntityIx,
        safeFieldIx,

        activeEntityKey,
        entityCfg,

        fieldOptions,
        entityOptions,

        bucket,
        sentinelRef,
        onSubmit,
    };
}