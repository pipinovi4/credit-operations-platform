// src/app/dashboard/components/CreditsNode/CreditsNode.tsx
"use client";

import React, {useCallback, useEffect, useMemo, useRef, useState} from "react";
import {AnimatePresence, motion} from "framer-motion";
import {AlertCircle, FileText, Loader2, RefreshCw, Trash2, Users} from "lucide-react";

import {
    adminDeleteApplication,
    adminDeleteCredit,
    adminRestoreApplication,
    adminHardDeleteApplication,
} from "@/app/credits/configs/api";

import CreditRow from "@/app/credits/components/CreditRow";
import ApplicationRow from "@/app/credits/components/ApplicationRow";
import ConfirmModal from "@/app/credits/components/modals/CofirmModal";
import EntityModal from "@/app/credits/components/modals/EntityModal";
import CreateCreditModal from "@/app/credits/components/modals/CreateCreditModal";

import type {
    ApplicationOut,
    CreditStatus,
    Role,
} from "@/app/credits/configs/types";

import getNiceErrorMessage from "@/lib/getNiceErrorMessage";
import {
    CELL_BASE,
    DeletedFilter,
    GRID,
    OpenEntity,
    Tab,
} from "@/app/credits/configs/config";
import CreditReminderModal from "@/app/credits/components/modals/CreditReminderModal";

type Props = {
    session: {
        role: Role;
    };

    filters: {
        tab: Tab;
        setTab: React.Dispatch<React.SetStateAction<Tab>>;
        search: string;
        statusFilter: CreditStatus | "all";
        deleted: DeletedFilter;
    };

    data: {
        rows: any[];
        setRows: React.Dispatch<React.SetStateAction<any[]>>;

        skip: number;
        setSkip: React.Dispatch<React.SetStateAction<number>>;

        loading: boolean;

        hasMore: boolean;
        setHasMore: React.Dispatch<React.SetStateAction<boolean>>;

        error: string | null;
        setError: React.Dispatch<React.SetStateAction<string | null>>;
    };

    actions: {
        refresh: () => void;
        load: (fromStart?: boolean) => Promise<void>;
    };

    refs: {
        inflightRef: React.MutableRefObject<boolean>;
        reqIdRef: React.MutableRefObject<number>;
    };
};

const TABLE_HEAD_BASE =
    "grid gap-3 px-5 py-4 text-xs font-extrabold uppercase tracking-[0.08em] text-[#8F9BBA]";

export default function CreditsNode(props: Props) {
    const {session, filters, data, actions, refs} = props;

    const {role} = session;
    const {tab, setTab, statusFilter, deleted, search} = filters;
    const {
        loading,
        error,
        setError,
        setRows,
        setSkip,
        skip,
        rows,
        hasMore,
        setHasMore,
    } = data;
    const {refresh, load} = actions;
    const {inflightRef, reqIdRef} = refs;

    const listScrollRef = useRef<HTMLDivElement | null>(null);
    const loadMoreRef = useRef<HTMLDivElement | null>(null);

    const [openEntity, setOpenEntity] = useState<OpenEntity>(null);
    const [openCreateForApplication, setOpenCreateForApplication] = useState<ApplicationOut | null>(null);
    const [confirm, setConfirm] =
        useState<{
            kind: "delete" | "restore" | "hard_delete";
            entity: "credit" | "application";
            row: any;
        } | null>(null);
    const [confirmError, setConfirmError] = useState<string | null>(null);
    const [reminderCredit, setReminderCredit] = useState<any | null>(null);

    const queryKey = useMemo(
        () => `${tab}|${search}|${statusFilter}|${deleted}`,
        [tab, search, statusFilter, deleted]
    );

    const closeEntity = useCallback(() => {
        setOpenEntity(null);
    }, []);

    useEffect(() => {
        setRows([]);
        setSkip(0);
        setHasMore(true);
        reqIdRef.current++;
        inflightRef.current = false;
        void load(true);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [queryKey]);

    useEffect(() => {
        const root = listScrollRef.current;
        const target = loadMoreRef.current;
        if (!root || !target) return;

        const disabled = loading || !hasMore || !!error;
        if (disabled) return;

        const io = new IntersectionObserver(
            async (entries) => {
                const visible = entries.some((entry) => entry.isIntersecting);
                if (visible) {
                    await load(false);
                }
            },
            {
                root,
                rootMargin: "220px 0px 420px 0px",
                threshold: 0.01,
            }
        );

        io.observe(target);
        return () => io.disconnect();
    }, [load, loading, hasMore, error, rows.length]);

    const doConfirmAction = async () => {
        if (!confirm) return;

        const {entity, kind, row} = confirm;

        try {
            setConfirmError(null);

            if (entity === "credit") {
                if (kind === "delete") await adminDeleteCredit(row.id);
            } else {
                if (kind === "delete") await adminDeleteApplication(row.id);
                else if (kind === "restore") await adminRestoreApplication(row.id);
                else if (kind === "hard_delete") await adminHardDeleteApplication(row.id);
            }

            setRows([]);
            setSkip(0);
            setHasMore(true);
            reqIdRef.current++;
            inflightRef.current = false;
            await load(true);

            setConfirm(null);
        } catch (e: any) {
            console.error(e);
            setConfirmError(getNiceErrorMessage(e));
        }
    };

    const isFirstPageLoading = loading && skip === 0;
    const isFetchingMore = loading && skip > 0;

    const isAdmin = role === "admin";
    const isTeamLead = role === "team_lead";
    const canSeeWorkerUsername = isAdmin || isTeamLead;
    const isWorkerOrBroker = role === "worker" || role === "broker";

    const creditGrid = isAdmin
        ? GRID.credit.admin
        : isTeamLead
            ? GRID.credit.teamLead
            : role === "worker"
                ? GRID.credit.worker
                : GRID.credit.broker;

    const appGrid = isAdmin
        ? GRID.app.admin
        : isTeamLead
            ? GRID.app.teamLead
            : role === "worker"
                ? GRID.app.worker
                : GRID.app.broker;

    const title = tab === "credits" ? "Credit application list" : "Client database";
    const subtitle =
        tab === "credits"
            ? "View, filter, and manage credit applications"
            : "View clients and create credits from applications";

    const HeaderIcon = tab === "credits" ? FileText : Users;

    return (
        <section className="relative flex min-h-0 w-full flex-1 flex-col">
            {error && (
                <motion.div
                    initial={{opacity: 0, y: -8}}
                    animate={{opacity: 1, y: 0}}
                    exit={{opacity: 0, y: -8}}
                    className="mb-4 flex items-center justify-between gap-4 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700 shadow-sm"
                >
                    <div className="flex items-center gap-2">
                        <AlertCircle size={17}/>
                        <span>{error}</span>
                    </div>

                    <button
                        onClick={() => {
                            setError(null);
                            refresh();
                        }}
                        className="cursor-pointer rounded-xl border border-rose-200 bg-white px-3 py-1.5 text-xs font-bold text-rose-600 transition hover:bg-rose-100"
                    >
                        Retry
                    </button>
                </motion.div>
            )}

            <div
                className="flex min-h-0 flex-1 flex-col overflow-hidden rounded-[30px] border border-[#E4E9F5] bg-white shadow-[0_18px_45px_rgba(15,23,42,0.07)]">
                <div className="border-b border-[#E4E9F5] bg-gradient-to-r from-white via-[#F8FAFF] to-white px-5 py-4">
                    <div className="flex items-center justify-between gap-4">
                        <AnimatePresence mode="wait">
                            <motion.div
                                key={tab}
                                initial={{opacity: 0, x: -10}}
                                animate={{opacity: 1, x: 0}}
                                exit={{opacity: 0, x: 10}}
                                transition={{duration: 0.18}}
                                className="flex items-center gap-3"
                            >
                                <div
                                    className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#7144ff]/10 text-[#7144ff]">
                                    <HeaderIcon size={20}/>
                                </div>

                                <div>
                                    <h2 className="text-lg font-extrabold text-[#2B3674]">
                                        {title}
                                    </h2>
                                    <p className="mt-0.5 text-xs font-semibold text-[#8F9BBA]">
                                        {subtitle}
                                    </p>
                                </div>
                            </motion.div>
                        </AnimatePresence>

                        <div className="flex items-center gap-3">
                            <div
                                className="hidden rounded-2xl bg-[#F4F7FE] px-3 py-2 text-xs font-bold text-[#8F9BBA] md:block">
                                Found:{" "}
                                <span className="text-[#2B3674]">
                                    {rows.length}
                                </span>
                            </div>

                            <button
                                onClick={refresh}
                                className="cursor-pointer inline-flex h-10 items-center justify-center gap-2 rounded-2xl border border-[#E4E9F5] bg-white px-4 text-xs font-extrabold text-[#7144ff] shadow-sm transition hover:-translate-y-0.5 hover:border-[#7144ff]/40 hover:bg-[#F8FAFF]"
                                title="Refresh"
                            >
                                <RefreshCw size={15} className={loading ? "animate-spin" : ""}/>
                                Refresh
                            </button>
                        </div>
                    </div>
                </div>

                <div className="sticky top-0 z-10 border-b border-[#E4E9F5] bg-white/95 backdrop-blur">
                    {tab === "credits" ? (
                        <div className={`${TABLE_HEAD_BASE} ${creditGrid}`}>
                            {isWorkerOrBroker && <div className={CELL_BASE}>Date</div>}

                            <div className={CELL_BASE}>Full name</div>

                            {isWorkerOrBroker && <div className={CELL_BASE}>Phone</div>}

                            <div className={CELL_BASE}>Status</div>

                            {canSeeWorkerUsername && (
                                <div className={CELL_BASE}>Worker</div>
                            )}

                            {isAdmin && <div className={CELL_BASE}>Reminder</div>}
                            {isAdmin && <div className={`text-right ${CELL_BASE}`}>Actions</div>}
                        </div>
                    ) : (
                        <div className={`${TABLE_HEAD_BASE} ${appGrid}`}>
                            {isWorkerOrBroker && <div className={CELL_BASE}>Date</div>}

                            <div className={CELL_BASE}>Full name</div>

                            {isWorkerOrBroker && <div className={CELL_BASE}>Phone</div>}

                            <div className={CELL_BASE}>Email</div>
                            <div className={CELL_BASE}>Address</div>

                            {canSeeWorkerUsername && (
                                <div className={CELL_BASE}>Worker</div>
                            )}

                            {isAdmin && <div className={`text-right ${CELL_BASE}`}>Actions</div>}
                        </div>
                    )}
                </div>

                <div
                    ref={listScrollRef}
                    className="custom-scrollbars min-h-0 flex-1 overflow-y-auto bg-white"
                >
                    <AnimatePresence mode="wait">
                        <motion.div
                            key={tab}
                            initial={{opacity: 0, y: 8}}
                            animate={{opacity: 1, y: 0}}
                            exit={{opacity: 0, y: -8}}
                            transition={{duration: 0.18}}
                            className="text-sm"
                        >
                            {rows.map((r) =>
                                tab === "credits" ? (
                                    <CreditRow
                                        key={r.id}
                                        row={r}
                                        gridClass={creditGrid}
                                        showActions={isAdmin}
                                        showWorkerUsername={canSeeWorkerUsername}
                                        showDateAndPhone={isWorkerOrBroker}
                                        onOpen={() => setOpenEntity({kind: "credit", data: r})}
                                        onDelete={() => setConfirm({kind: "delete", entity: "credit", row: r})}
                                        onRestore={() => setConfirm({kind: "restore", entity: "credit", row: r})}
                                        onReminderClick={
                                            isAdmin
                                                ? () => setReminderCredit(r)
                                                : undefined
                                        }
                                    />
                                ) : (
                                    <ApplicationRow
                                        key={r.id}
                                        row={r}
                                        gridClass={appGrid}
                                        showActions={isAdmin}
                                        showWorkerUsername={canSeeWorkerUsername}
                                        showDateAndPhone={isWorkerOrBroker}
                                        onOpen={() => setOpenEntity({kind: "application", data: r})}
                                        onCreateCredit={() => setOpenCreateForApplication(r)}
                                        onDelete={
                                            isAdmin
                                                ? () =>
                                                    setConfirm({
                                                        kind: "delete",
                                                        entity: "application",
                                                        row: r,
                                                    })
                                                : undefined
                                        }
                                        onRestore={
                                            isAdmin
                                                ? () =>
                                                    setConfirm({
                                                        kind: "restore",
                                                        entity: "application",
                                                        row: r,
                                                    })
                                                : undefined
                                        }
                                        onHardDelete={
                                            isAdmin
                                                ? () =>
                                                    setConfirm({
                                                        kind: "hard_delete",
                                                        entity: "application",
                                                        row: r,
                                                    })
                                                : undefined
                                        }
                                    />
                                )
                            )}

                            {isFirstPageLoading && (
                                <div className="flex h-56 flex-col items-center justify-center text-[#8F9BBA]">
                                    <Loader2 className="mb-3 h-6 w-6 animate-spin text-[#7144ff]"/>
                                    <div className="text-sm font-bold">Loading data…</div>
                                    <div className="mt-1 text-xs">Please wait</div>
                                </div>
                            )}

                            {!isFirstPageLoading && rows.length === 0 && (
                                <div className="flex h-56 flex-col items-center justify-center text-center">
                                    <div
                                        className="mb-3 flex h-14 w-14 items-center justify-center rounded-3xl bg-[#F4F7FE] text-[#7144ff]">
                                        <FileText size={24}/>
                                    </div>
                                    <div className="text-base font-extrabold text-[#2B3674]">
                                        No data
                                    </div>
                                    <div className="mt-1 max-w-sm text-sm font-medium text-[#8F9BBA]">
                                        Try changing the filters or refreshing the list.
                                    </div>
                                </div>
                            )}
                        </motion.div>
                    </AnimatePresence>

                    <div ref={loadMoreRef} className="h-10 w-full"/>
                </div>

                {isFetchingMore && !!rows.length && (
                    <div
                        className="flex items-center justify-center gap-2 border-t border-[#E4E9F5] bg-[#F8FAFF] py-3 text-xs font-bold text-[#8F9BBA]">
                        <Loader2 className="animate-spin text-[#7144ff]" size={15}/>
                        Loading more records…
                    </div>
                )}
            </div>

            {
                openEntity ? (
                    <EntityModal
                        open={!!openEntity}
                        kind={openEntity.kind}
                        entity={openEntity.data as any}
                        role={role}
                        onChange={refresh}
                        onClose={closeEntity}
                    />
                ) : null
            }

            {
                openCreateForApplication && (
                    <CreateCreditModal
                        open
                        application={openCreateForApplication}
                        onClose={() => setOpenCreateForApplication(null)}
                        onCreated={() => {
                            setOpenCreateForApplication(null);
                            setTab("credits");
                            refresh();
                        }}
                    />
                )
            }

            {
                confirm && (
                    <ConfirmModal
                        open={!!confirm}
                        title={
                            confirm.kind === "hard_delete"
                                ? "Permanently delete client?"
                                : confirm.kind === "delete"
                                    ? confirm.entity === "credit"
                                        ? "Delete credit?"
                                        : "Delete client?"
                                    : "Restore client?"
                        }
                        text={
                            confirm.kind === "hard_delete"
                                ? "The client will be permanently deleted from the database. This action cannot be undone."
                                : confirm.kind === "delete"
                                    ? confirm.entity === "credit"
                                        ? "Credit deletion is permanent. The record will be removed from the database and cannot be restored."
                                        : "This is a soft delete. The record can be filtered and restored."
                                    : "The record will be marked active."
                        }
                        confirmLabel={
                            confirm.kind === "hard_delete"
                                ? "Delete permanently"
                                : confirm.kind === "delete"
                                    ? "Delete"
                                    : "Restore"
                        }
                        accent={
                            confirm.kind === "delete" || confirm.kind === "hard_delete"
                                ? "danger"
                                : "primary"
                        }
                        icon={<Trash2 size={16}/>}
                        error={confirmError}
                        onClose={() => setConfirm(null)}
                        onConfirm={doConfirmAction}
                    />
                )
            }

            {
                reminderCredit && (
                    <CreditReminderModal
                        open
                        credit={reminderCredit}
                        onClose={() => setReminderCredit(null)}
                        onSaved={(reminder: any) => {
                            setRows((prev) =>
                                prev.map((item) =>
                                    item.id === reminderCredit.id
                                        ? {...item, my_reminder: reminder}
                                        : item
                                )
                            );

                            setReminderCredit((prev: any) =>
                                prev ? {...prev, my_reminder: reminder} : prev
                            );
                        }}
                        onDeleted={() => {
                            setRows((prev) =>
                                prev.map((item) =>
                                    item.id === reminderCredit.id
                                        ? {...item, my_reminder: null}
                                        : item
                                )
                            );

                            setReminderCredit(null);
                        }}
                    />
                )
            }
        </section>
    )
        ;
}