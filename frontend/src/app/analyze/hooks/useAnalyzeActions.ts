// src/app/analyze/hooks/useAnalyzeActions.ts
import {useEffect, useRef, useState} from "react";

import {
    adminAssignBroker,
    adminAssignWorker,
    adminEditApplication,
    adminEditBroker,
    adminEditWorker,
    adminRestore,
    adminSoftDelete,
    brokerSignApplication,
    brokerUnsignApplication,
} from "@/app/analyze/config/api";

import {
    ASSIGN_BROKER_KEYS,
    ASSIGN_WORKER_KEYS,
    EDIT_ALLOWLIST,
} from "@/app/analyze/config/config";

import {getUserId} from "@/app/analyze/config/utils";

import type {
    AssignOpenType,
    ConfirmMode,
    EntityKey,
    RoleKey,
    UserRow,
} from "@/app/analyze/config/types";

type BucketLike = {
    rows: UserRow[];
    setRows: (rows: UserRow[]) => void;
};

type Params = {
    role: RoleKey;
    activeEntityKey: EntityKey;

    bucket: BucketLike;

    selectedId: string | null;
    setSelectedId: React.Dispatch<React.SetStateAction<string | null>>;

    detailData: Record<string, any> | null;

    fetchDetail: (id: string) => Promise<void>;
    refetchDetail: () => Promise<void>;
};

export default function useAnalyzeActions({
                                              role,
                                              activeEntityKey,
                                              bucket,
                                              selectedId,
                                              setSelectedId,
                                              detailData,
                                              fetchDetail,
                                              refetchDetail,
                                          }: Params) {
    const [confirmOpen, setConfirmOpen] = useState(false);
    const [confirmMode, setConfirmMode] = useState<ConfirmMode>("delete");
    const [assignOpen, setAssignOpen] = useState<AssignOpenType>(null);
    const [editOpen, setEditOpen] = useState(false);

    const userId = getUserId();

    const rowsRef = useRef<UserRow[]>([]);

    useEffect(() => {
        rowsRef.current = bucket.rows;
    }, [bucket.rows]);

    const updateRows = (updater: (rows: UserRow[]) => UserRow[]) => {
        const next = updater(rowsRef.current);
        rowsRef.current = next;
        bucket.setRows(next);
    };

    const openConfirm = (mode: ConfirmMode, id?: string) => {
        if (id) {
            setSelectedId(id);
        }

        setConfirmMode(mode);
        setConfirmOpen(true);
    };

    const handleTableAction = async (action: string, row: UserRow) => {
        try {
            if (action === "broker:sign") {
                if (!userId) {
                    throw new Error("No userId");
                }

                await brokerSignApplication(row.id, userId);

                const user = JSON.parse(localStorage.getItem("user") ?? "{}");
                user.applications = [...(user.applications ?? []), {id: row.id}];
                localStorage.setItem("user", JSON.stringify(user));

                return;
            }

            if (action === "broker:unsign") {
                await brokerUnsignApplication(row.id);

                const user = JSON.parse(localStorage.getItem("user") ?? "{}");
                user.applications = (user.applications ?? []).filter(
                    (c: any) => c.id !== row.id
                );
                localStorage.setItem("user", JSON.stringify(user));

                return;
            }

            if (action === "admin:assign-worker") {
                setSelectedId(row.id);
                setAssignOpen("worker");
                return;
            }

            if (action === "admin:assign-broker") {
                setSelectedId(row.id);
                setAssignOpen("broker");
                return;
            }

            if (action === "admin:edit") {
                setSelectedId(row.id);
                await fetchDetail(row.id);
                setEditOpen(true);
                return;
            }

            if (action === "admin:delete") {
                openConfirm("delete", row.id);
                return;
            }

            if (action === "admin:restore") {
                openConfirm("restore", row.id);
                return;
            }
        } catch (e: any) {
            alert(e.message || "Error");
        }
    };

    const handleConfirm = async () => {
        if (!selectedId) return;

        try {
            if (confirmMode === "delete") {
                await adminSoftDelete(activeEntityKey, selectedId);

                updateRows((rows) =>
                    rows.map((r) =>
                        r.id === selectedId ? {...r, is_deleted: true} : r
                    )
                );
            } else {
                await adminRestore(activeEntityKey, selectedId);

                updateRows((rows) =>
                    rows.map((r) =>
                        r.id === selectedId ? {...r, is_deleted: false} : r
                    )
                );
            }

            setConfirmOpen(false);
        } catch (e: any) {
            alert(e.message || "Error");
        }
    };

    const handleSaveEdit = async (patch: Record<string, any>) => {
        if (!selectedId || !detailData) return;
        if (Object.keys(patch).length === 0) return;

        if (role !== "admin") {
            alert("Editing is not allowed");
            return;
        }

        const allow = EDIT_ALLOWLIST[activeEntityKey] ?? new Set<string>();

        const entries = Object.entries(patch);
        const [k0, v0] = entries[0];

        const isDataPatch =
            k0 === "data" &&
            v0 &&
            typeof v0 === "object" &&
            !Array.isArray(v0);

        let allowed: boolean;

        if (!isDataPatch) {
            allowed = allow.has(k0);
        } else if (allow.has("data")) {
            allowed = true;
        } else {
            const subKeys = Object.keys(v0 as Record<string, any>);
            allowed = subKeys.every((sk) => allow.has(`data.${sk}`));
        }

        if (!allowed) {
            alert(`Editing is not allowed: ${isDataPatch ? "data.*" : k0}`);
            return;
        }

        const [[key, value]] = entries;

        const identifier: string | null =
            value == null || String(value).trim() === ""
                ? null
                : String(value).trim();

        try {
            if (activeEntityKey === "applications") {
                if (ASSIGN_WORKER_KEYS.has(key)) {
                    await adminAssignWorker(selectedId, identifier);
                    await refetchDetail();

                    updateRows((rows) =>
                        rows.map((r) =>
                            r.id === selectedId ? {...r, [key]: identifier} : r
                        )
                    );

                    return;
                }

                if (ASSIGN_BROKER_KEYS.has(key)) {
                    await adminAssignBroker(selectedId, identifier);
                    await refetchDetail();

                    updateRows((rows) =>
                        rows.map((r) =>
                            r.id === selectedId ? {...r, [key]: identifier} : r
                        )
                    );

                    return;
                }

                await adminEditApplication(selectedId, patch);
                await refetchDetail();

                updateRows((rows) =>
                    rows.map((r) => {
                        if (r.id !== selectedId) return r;

                        if (patch.data && typeof patch.data === "object") {
                            return {
                                ...r,
                                ...patch,
                                data: {
                                    ...(r as any).data,
                                    ...patch.data,
                                },
                            };
                        }

                        return {
                            ...r,
                            ...patch,
                        };
                    })
                );

                return;
            }

            if (activeEntityKey === "brokers") {
                await adminEditBroker(selectedId, patch);
            }

            if (activeEntityKey === "workers") {
                await adminEditWorker(selectedId, patch);
            }

            await refetchDetail();

            updateRows((rows) =>
                rows.map((r) => {
                    if (r.id !== selectedId) return r;

                    if (patch.data && typeof patch.data === "object") {
                        return {
                            ...r,
                            ...patch,
                            data: {
                                ...(r as any).data,
                                ...patch.data,
                            },
                        };
                    }

                    return {
                        ...r,
                        ...patch,
                    };
                })
            );
        } catch (e: any) {
            alert(e?.message || "Could not save");
        }
    };

    return {
        confirmOpen,
        setConfirmOpen,

        confirmMode,
        setConfirmMode,

        assignOpen,
        setAssignOpen,

        editOpen,
        setEditOpen,

        openConfirm,

        handleTableAction,
        handleConfirm,
        handleSaveEdit,
    };
}