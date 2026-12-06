"use client";

import CreditsNode from "@/app/credits/CreditManager";
import React, {useCallback, useRef, useState} from "react";
import type {CreditStatus, Role} from "@/app/credits/configs/types";
import UserStorage from "@/services/UserStorage";
import {fetchApplications, fetchCredits} from "@/app/credits/configs/api";
import CreditsToolbar from "@/app/credits/components/CreditsToolbar";
import {LIMIT, DELETED_OPTIONS, STATUS_OPTIONS, Tab, DeletedFilter} from "@/app/credits/configs/config";

export default function CreditsPage() {
    const session: any = UserStorage.get();
    const adminId = session?.id ?? session?.data?.id;
    const token = session?.access_token ?? session?.data?.access_token;
    const auth = token ? `Bearer ${token}` : "";
    const role: Role = (session?.role ?? session?.data?.role ?? "broker").toLowerCase();

    const [tab, setTab] = useState<Tab>("credits");
    const [input, setInput] = useState("");
    const [search, setSearch] = useState("");
    const [statusFilter, setStatusFilter] = useState<CreditStatus | "all">("all");
    const [deleted, setDeleted] = useState<DeletedFilter>("all");

    // data state
    const [rows, setRows] = useState<any[]>([]);
    const [skip, setSkip] = useState(0);
    const [loading, setLoading] = useState(false);
    const [hasMore, setHasMore] = useState(true);
    const [error, setError] = useState<string | null>(null);


    // guards
    const inflightRef = useRef(false);
    const reqIdRef = useRef(0);

    const triggerSearch = () => setSearch(input.trim());

    const refresh = () => {
        setRows([]);
        setSkip(0);
        setHasMore(true);
        reqIdRef.current++;
        inflightRef.current = false;
        void load(true);
    };

    const load = useCallback(
        async (fromStart = false) => {
            if (inflightRef.current) return;
            if (!fromStart && (!hasMore || loading)) return;

            inflightRef.current = true;
            setLoading(true);
            setError(null);
            const myReq = ++reqIdRef.current;
            const offset = fromStart ? 0 : skip;

            try {
                if (tab === "credits") {
                    const {credits, total} = await fetchCredits(
                        offset,
                        LIMIT,
                        statusFilter === "all" ? undefined : [statusFilter],
                        search || undefined,
                        deleted,
                    );
                    if (myReq !== reqIdRef.current) return;

                    const nextSkip = offset + credits.length;
                    const progressed = nextSkip > offset;

                    setRows((prev) => (offset === 0 ? credits : [...prev, ...credits]));
                    setSkip(nextSkip);
                    setHasMore(progressed && nextSkip < total);
                } else {
                    const {applications, total} = await fetchApplications(
                        offset,
                        LIMIT,
                        search || undefined,
                        deleted,
                    );
                    if (myReq !== reqIdRef.current) return;

                    const nextSkip = offset + applications.length;
                    const progressed = nextSkip > offset;

                    setRows((prev) => (offset === 0 ? applications : [...prev, ...applications]));
                    setSkip(nextSkip);
                    setHasMore(progressed && nextSkip < total);
                }
            } catch (e: any) {
                console.error("[CreditsNode] load error:", e);
                if (myReq === reqIdRef.current) {
                    setHasMore(false);
                    setError(e?.message || "Loading error");
                }
            } finally {
                inflightRef.current = false;
                setLoading(false);
            }
        },
        [tab, auth, search, statusFilter, deleted, skip, hasMore, loading, adminId]
    );

    return (
        <div>
            <header className="px-6 py-4 text-primary">
                <div className="text-sm opacity-80">Pages / Credits</div>
                <h1 className="mt-1 text-2xl font-bold opacity-95">
                    {role === "admin" ? "Admin" : "Broker"} • {tab === "credits" ? "credits" : "clients"}
                </h1>
            </header>

            <main className="flex h-[calc(100vh-96px)] min-h-0 w-full flex-col p-6">
                <CreditsToolbar role={role} tab={tab} setTabAction={setTab} input={input} setInputAction={setInput}
                                setSearchAction={setSearch} triggerSearchAction={triggerSearch}
                                refreshAction={refresh}
                                statusFilter={statusFilter} setStatusFilterAction={setStatusFilter}
                                statusOptions={STATUS_OPTIONS} deleted={deleted} setDeletedAction={setDeleted}
                                deletedOptions={DELETED_OPTIONS}/>


                <CreditsNode
                    session={{
                        role,
                    }}
                    filters={{
                        tab,
                        setTab,
                        search,
                        statusFilter,
                        deleted,
                    }}
                    data={{
                        rows,
                        setRows,
                        skip,
                        setSkip,
                        loading,
                        hasMore,
                        setHasMore,
                        error,
                        setError,
                    }}
                    actions={{
                        refresh,
                        load,
                    }}
                    refs={{
                        inflightRef,
                        reqIdRef,
                    }}
                />
            </main>
        </div>
    );
}