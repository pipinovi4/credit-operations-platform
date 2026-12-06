"use client";

import React, {useEffect, useMemo, useRef, useState} from "react";
import {createPortal} from "react-dom";
import {AnimatePresence, motion} from "framer-motion";
import clsx from "clsx";

import {ApplicationOut} from "@/app/credits/configs/types";
import {adminCreateCredit} from "@/app/credits/configs/api";
import getNiceErrorMessage from "@/lib/getNiceErrorMessage";
import useLazyBucket from "@/lib/hooks/useLazyBucket";
import {useDebounce} from "@/lib/hooks/useDebounce";

import SearchInput from "@/components/ui/SearchInput";
import DropdownSelect, {DropdownOption} from "@/components/ui/Select";

// ✅ assign/unassign
import {adminAssignBroker} from "@/app/analyze/config/api";

type Mode = "confirm" | "pickBroker";
type BrokerSearchBy = "company_name" | "region" | "username";

const SEARCH_BY_OPTIONS: DropdownOption<BrokerSearchBy>[] = [
    {value: "company_name", label: "Company"},
    {value: "region", label: "Regions"},
    {value: "username", label: "Username"},
];

type Notice = { type: "success" | "error" | "info"; text: string } | null;

function getAssignedBrokerUsernam(app: any): string | null {
    return (
        app?.broker?.username ??
        app?.broker_username ??
        app?.brokerUsername ??
        app?.broker?.data?.username ??
        null
    );
}

function pillClass(type: NonNullable<Notice>["type"]) {
    if (type === "success") return "border-emerald-200 bg-emerald-50 text-emerald-800";
    if (type === "error") return "border-rose-200 bg-rose-50 text-rose-800";
    return "border-amber-200 bg-amber-50 text-amber-800";
}

export default function CreateCreditModal({
                                              open,
                                              application,
                                              onClose,
                                              onCreated,
                                          }: {
    open: boolean;
    application: ApplicationOut;
    onClose: () => void;
    onCreated: () => void;
}) {
    const [busy, setBusy] = useState(false);
    const [mode, setMode] = useState<Mode>("confirm");

    // ✅ notification
    const [notice, setNotice] = useState<Notice>({type: "info", text: "The application must be assigned to a broker"});

    // ✅ current broker (local state updates immediately after assignment changes)
    const [assignedUsername, setAssignedUsername] = useState<string | null>(null);

    // ✅ 1 input + select
    const [searchBy, setSearchBy] = useState<BrokerSearchBy>("username");
    const [search, setSearch] = useState("");
    const debSearch = useDebounce(search, 350);

    // sentinel for infinite scroll
    const sentinelRef = useRef<HTMLDivElement | null>(null);
    const gateRef = useRef(false);

    // ---- helpers
    const looksLikeNoBroker = (e: any, niceMsg: string) => {
        const status = e?.status;
        const body = String(e?.bodyText ?? "");
        const msg = String(niceMsg ?? "");
        return (
            status === 409 ||
            body.includes("must be assigned") ||
            msg.toLowerCase().includes("assigned to a broker")
        );
    };

    useEffect(() => {
        if (!open) {
            setBusy(false);
            setMode("confirm");
            setNotice(null);
            setSearchBy("username");
            setSearch("");

            // reset local assigned
            setAssignedUsername(null);
            return;
        }

        // when modal opens: read assigned broker from application
        const initialAssigned = getAssignedBrokerUsernam(application);
        setAssignedUsername(initialAssigned);

        // if no broker -> show info (but only when user is going to pick broker)
        setNotice(null);
    }, [open, application]);

    const placeholder = useMemo(() => {
        switch (searchBy) {
            case "company_name":
                return "Search by company…";
            case "region":
                return "Search by region…";
            case "username":
                return "Search by username…";
            default:
                return "Search…";
        }
    }, [searchBy]);

    // ✅ extraParams: only one key
    const extraParams = useMemo(() => {
        const q = debSearch.trim();
        if (!q) return {};
        if (searchBy === "username") return {username: q}; // ⚠️ fallback if the backend does not support username
        return {[searchBy]: q} as Record<string, any>;
    }, [debSearch, searchBy]);

    const brokersBucket = useLazyBucket<any>({
        baseUrl: "/api/dashboard/admin/brokers/filter/bucket/",
        pageSize: 12,
        enabled: open && mode === "pickBroker",
        searchTerm: "",
        extraParams,
        parseResponse: (json) => {
            const list = Array.isArray(json?.brokers) ? json.brokers : [];
            const total = Number(json?.total ?? list.length ?? 0);
            return {list, total};
        },
        tag: `admin.brokers.bucket:${searchBy}`,
    });

    useEffect(() => {
        if (!open) return;

        const handleKeyDown = (e: KeyboardEvent) => {
            if (e.key === "Escape") {
                onClose();
            }
        };

        window.addEventListener("keydown", handleKeyDown);

        return () => {
            window.removeEventListener("keydown", handleKeyDown);
        };
    }, [open, onClose]);

    useEffect(() => {
        if (!brokersBucket.loading) gateRef.current = false;
    }, [brokersBucket.loading]);

    useEffect(() => {
        if (!open || mode !== "pickBroker") return;
        if (brokersBucket.loading || brokersBucket.done) return;

        const target = sentinelRef.current;
        if (!target) return;

        const io = new IntersectionObserver(
            async (entries) => {
                if (!entries[0]?.isIntersecting) return;
                if (gateRef.current) return;
                gateRef.current = true;
                await brokersBucket.loadMore();
            },
            {root: null, rootMargin: "600px", threshold: 0.01}
        );

        io.observe(target);
        return () => io.disconnect();
    }, [open, mode, brokersBucket.loading, brokersBucket.done, brokersBucket.loadMore]);

    const showNoBrokerInfo = () => {
        setNotice({type: "info", text: "The application must be assigned to a broker"});
    };

    const submitCreate = async () => {
        try {
            setBusy(true);
            setNotice(null);

            await adminCreateCredit(application.id);

            onCreated();
            onClose();
        } catch (e: any) {
            const nice = getNiceErrorMessage(e);

            if (looksLikeNoBroker(e, nice)) {
                setMode("pickBroker");
                setAssignedUsername(null);
                showNoBrokerInfo();
            } else {
                setNotice({type: "error", text: nice});
            }
        } finally {
            setBusy(false);
        }
    };

    const assignBroker = async (username: string) => {
        try {
            setBusy(true);
            setNotice(null);

            await adminAssignBroker(application.id, username);
            setAssignedUsername(username);

            setNotice({type: "success", text: `Broker assigned: ${username}`});
        } catch (e: any) {
            setNotice({type: "error", text: getNiceErrorMessage(e)});
        } finally {
            setBusy(false);
        }
    };

    const unassignBroker = async () => {
        try {
            setBusy(true);
            setNotice(null);

            await adminAssignBroker(application.id, null as any);
            setAssignedUsername(null);
            showNoBrokerInfo()
        } catch (e: any) {
            setNotice({type: "error", text: getNiceErrorMessage(e)});
        } finally {
            setBusy(false);
        }
    };

    const headerActionLabel = assignedUsername ? "Change broker" : "Assign broker";

    if (typeof document === "undefined") return null;

    return createPortal(
        <AnimatePresence>
            {open && (
                <motion.div
                    className="fixed inset-0 z-[65] flex items-center justify-center bg-black/40 backdrop-blur-sm"
                    initial={{opacity: 0}}
                    animate={{opacity: 1}}
                    exit={{opacity: 0}}
                    onClick={onClose}
                    role="dialog"
                    aria-modal
                >
                    <motion.div
                        className={clsx(
                            "rounded-3xl border border-slate-200 bg-white p-5 shadow-2xl",
                            "flex flex-col",
                            mode === "confirm"
                                ? "w-[min(820px,92vw)]"
                                : "w-[min(980px,96vw)] h-2/3"
                        )}
                        initial={{scale: 0.94, opacity: 0}}
                        animate={{scale: 1, opacity: 1}}
                        exit={{scale: 0.94, opacity: 0}}
                        onClick={(e) => e.stopPropagation()}
                    >
                        <div className="mb-2 flex items-start justify-between gap-3">
                            <div>
                                <h3 className="text-xl font-extrabold text-[#2B3674]">
                                    {mode === "confirm" ? "Create credit" : headerActionLabel}
                                </h3>
                            </div>
                        </div>

                        {/* NOTICE */}
                        {notice && (
                            <div className={clsx("mt-3 rounded-2xl border px-4 py-3", pillClass(notice.type))}
                                 role="alert">
                                <div className="flex items-center gap-2">
                                    <div
                                        className={clsx(
                                            "h-2 w-2 rounded-full shrink-0",
                                            notice.type === "success"
                                                ? "bg-emerald-500"
                                                : notice.type === "error"
                                                    ? "bg-rose-500"
                                                    : "bg-amber-500"
                                        )}
                                    />
                                    <div className="text-sm font-medium leading-relaxed">{notice.text}</div>
                                </div>
                            </div>
                        )}

                        {mode === "confirm" ? (
                            <>
                                <div className="text-sm text-slate-700">
                                    Are you sure you want to create a credit application for this client?
                                </div>

                                <div className="mt-10 flex items-center justify-between gap-2">
                                    {mode === "confirm" && (
                                        <div className="mt-1 text-xs text-slate-500 font-mono truncate max-w-[520px]">
                                            id: {application?.id}
                                        </div>
                                    )}
                                    <div className="flex items-center justify-between gap-2">
                                        <button
                                            className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50 cursor-pointer"
                                            onClick={onClose}
                                            disabled={busy}
                                        >
                                            Cancel
                                        </button>

                                        <button
                                            className="rounded-xl bg-[#7144ff] px-4 py-2 text-sm font-semibold text-white hover:brightness-110 disabled:opacity-50 cursor-pointer"
                                            onClick={submitCreate}
                                            disabled={busy}
                                        >
                                            Create
                                        </button>
                                    </div>
                                </div>
                            </>
                        ) : (
                            <>
                                {/* SEARCH */}
                                <div className="mt-4 grid grid-cols-3 sm:grid-cols-3 gap-2">
                                    <SearchInput
                                        value={search}
                                        onChange={setSearch}
                                        placeholder={placeholder}
                                        onEnter={() => brokersBucket.refetch()}
                                        onClear={() => setSearch("")}
                                        className="col-span-2"
                                    />
                                    <DropdownSelect<BrokerSearchBy>
                                        value={searchBy}
                                        onChange={(v) => setSearchBy(v)}
                                        options={SEARCH_BY_OPTIONS}
                                        className="col-span-1"
                                    />
                                </div>

                                {/* TABLE */}
                                <div className="mt-4 rounded-2xl border border-slate-200 flex-1 overflow-auto">
                                    <div className="overflow-auto">
                                        {/* header is now inside the scroll area for correct alignment */}
                                        <div
                                            className="sticky top-0 z-10 bg-slate-50 px-4 py-2 border-b border-slate-200 grid grid-cols-4 text-[11px] font-semibold text-slate-500">
                                            <div className="text-left">Company</div>
                                            <div className="text-center">Username</div>
                                            <div className="text-center">Regions</div>
                                            <div className="text-center">Actions</div>
                                        </div>

                                        {/* rows */}
                                        <div className="divide-y divide-slate-200">
                                            {brokersBucket.rows.map((b: any) => {
                                                const username = String(b?.username ?? "");
                                                const isAssigned = !!assignedUsername && username && assignedUsername === username;

                                                return (
                                                    <div
                                                        key={b.id}
                                                        className={clsx(
                                                            "px-4 py-3 grid grid-cols-4",
                                                            isAssigned ? "bg-indigo-50/50" : "bg-white"
                                                        )}
                                                    >
                                                        <div className="text-sm font-semibold text-slate-800 truncate">
                                                            {b.company_name || "—"}
                                                        </div>

                                                        <div className="text-xs text-slate-600 truncate text-center">
                                                            {b.username || "—"}
                                                        </div>

                                                        <div className="text-xs text-slate-600 truncate text-center">
                                                            {Array.isArray(b.region) ? b.region.join(" | ") : (b.region ?? "—")}
                                                        </div>

                                                        <div className="flex items-center justify-center gap-2">
                                                            {isAssigned ? (
                                                                <button disabled={busy} onClick={unassignBroker}
                                                                        className={clsx("rounded-xl px-3 py-2 text-sm font-semibold text-white cursor-pointer", "bg-rose-600 hover:bg-rose-700 disabled:opacity-50")}> Unassign </button>) : (
                                                                <button disabled={busy || !username}
                                                                        onClick={() => assignBroker(username)}
                                                                        className={clsx("rounded-xl px-3 py-2 text-sm font-semibold text-white cursor-pointer", "bg-[#7144ff] hover:brightness-110 disabled:opacity-50")}> {assignedUsername ? "Change" : "Sign"} </button>)}                                                        </div>
                                                    </div>
                                                );
                                            })}

                                            <div ref={sentinelRef} className="p-3 text-center text-xs text-slate-500">
                                                {brokersBucket.loading ? "Loading…" : brokersBucket.done ? "That’s all" : "Scroll down…"}
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                {/* footer actions */}
                                <div className="mt-auto pt-4 flex items-center justify-between gap-2">
                                    <button
                                        className="rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50 cursor-pointer"
                                        onClick={onClose}
                                        disabled={busy}
                                    >
                                        Close
                                    </button>

                                    <div className="flex items-center gap-2">
                                        <button
                                            className="rounded-xl bg-[#7144ff] px-4 py-2 text-sm font-semibold text-white hover:brightness-110 disabled:opacity-50 cursor-pointer"
                                            onClick={submitCreate}
                                            disabled={busy}
                                            title={!assignedUsername ? "If no broker is assigned, the selector will open" : "Try creating a credit"}
                                        >
                                            Create credit
                                        </button>
                                    </div>
                                </div>
                            </>
                        )}
                    </motion.div>
                </motion.div>
            )}
        </AnimatePresence>,
        document.body
    );
}