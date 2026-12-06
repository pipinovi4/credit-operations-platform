'use client';

import React, {useEffect, useMemo, useRef, useState} from 'react';
import {
    Ban,
    CheckCircle2,
    Clock3,
    Inbox,
    Loader2,
    RefreshCw,
    UserCheck,
    UsersRound,
    UserX,
    XCircle,
    Trash2,
} from 'lucide-react';

import useLazyBucket from '@/lib/hooks/useLazyBucket';
import {useDebounce} from '@/lib/hooks/useDebounce';

type JoinRequestStatus = 'pending' | 'approved' | 'rejected' | 'cancelled';

type IncomingJoinRequest = {
    id: string;
    status: JoinRequestStatus;
    created_at?: string;
    updated_at?: string;

    worker?: {
        id?: string;
        username?: string;
        email?: string;
        public_code?: string;
    };

    worker_id?: string;
    workerId?: string;

    worker_username?: string;
    worker_email?: string;
    worker_public_code?: string;
};

type Routes = {
    incoming: string;
    approve: (requestId: string) => string;
    reject: (requestId: string) => string;
    removeWorker: (workerId: string) => string;
};

type Props = {
    title?: string;
    subtitle?: string;
    routes: Routes;
    defaultFilter?: 'pending' | 'all';
    className?: string;
};

const PAGE_SIZE = 20;

const STATUS_UI: Record<
    JoinRequestStatus,
    {
        label: string;
        className: string;
        icon: React.ReactNode;
    }
> = {
    pending: {
        label: 'Pending',
        className: 'border-[#FFE4B5] bg-[#FFF7E8] text-[#B56A00]',
        icon: <Clock3 size={13}/>,
    },
    approved: {
        label: 'Approved',
        className: 'border-[#BFEED6] bg-[#EFFFF7] text-[#079455]',
        icon: <CheckCircle2 size={13}/>,
    },
    rejected: {
        label: 'Rejected',
        className: 'border-[#FFD0D5] bg-[#FFF1F3] text-[#D92D20]',
        icon: <XCircle size={13}/>,
    },
    cancelled: {
        label: 'Cancelled',
        className: 'border-[#E6ECF7] bg-[#F8FAFF] text-[#707EAE]',
        icon: <Ban size={13}/>,
    },
};

const getWorkerName = (request: IncomingJoinRequest) => {
    return request.worker?.username ?? request.worker_username ?? 'Unknown worker';
};

const getWorkerEmail = (request: IncomingJoinRequest) => {
    return request.worker?.email ?? request.worker_email ?? '—';
};

const getWorkerPublicCode = (request: IncomingJoinRequest) => {
    return request.worker?.public_code ?? request.worker_public_code ?? null;
};

const getWorkerId = (request: IncomingJoinRequest) => {
    return request.worker?.id ?? request.worker_id ?? request.workerId ?? null;
};

export default function TeamLeadJoinRequests({
                                                 title = 'Worker applications',
                                                 subtitle = 'View and process requests to join your team',
                                                 routes,
                                                 defaultFilter = 'pending',
                                                 className = '',
                                             }: Props) {
    const [filter, setFilter] = useState<'pending' | 'all'>(defaultFilter);
    const debouncedFilter = useDebounce(filter, 150);

    const [actionLoadingId, setActionLoadingId] = useState<string | null>(null);
    const [actionError, setActionError] = useState<string | null>(null);
    const [updatedAt, setUpdatedAt] = useState<string | null>(null);
    const [refreshOk, setRefreshOk] = useState(false);

    const scrollRef = useRef<HTMLDivElement | null>(null);

    const {
        rows: requests,
        total,
        loading,
        done,
        error,
        refetch,
        loadMore,
        setRows,
    } = useLazyBucket<IncomingJoinRequest>({
        baseUrl: routes.incoming,
        listKey: 'requests',
        totalKey: 'total',
        pageSize: PAGE_SIZE,
        extraParams: {
            status: debouncedFilter === 'pending' ? 'pending' : undefined,
        },
        tag: 'teamlead-incoming-join-requests',
    });

    const pendingCount = useMemo(() => {
        if (filter === 'pending') return total;
        return requests.filter((item) => item.status === 'pending').length;
    }, [requests, filter, total]);

    const shownCount = requests.length;

    const showUpdated = () => {
        setUpdatedAt(
            new Date().toLocaleTimeString('ru-RU', {
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
            })
        );

        setRefreshOk(true);

        window.setTimeout(() => {
            setRefreshOk(false);
        }, 1400);
    };

    const handleRefresh = async () => {
        setActionError(null);
        await refetch();
        showUpdated();
    };

    const handleScroll = () => {
        const el = scrollRef.current;
        if (!el || loading || done) return;

        const distanceToBottom = el.scrollHeight - el.scrollTop - el.clientHeight;

        if (distanceToBottom < 180) {
            loadMore();
        }
    };

    useEffect(() => {
        setActionError(null);
    }, [filter]);

    const approveRequest = async (requestId: string) => {
        setActionLoadingId(requestId);
        setActionError(null);

        try {
            const response = await fetch(routes.approve(requestId), {
                method: 'PATCH',
                credentials: 'include',
            });

            const data = await response.json().catch(() => null);

            if (!response.ok) {
                throw new Error(data?.detail ?? `Approve failed with status ${response.status}`);
            }

            setRows(
                requests.map((item) =>
                    item.id === requestId
                        ? {...item, ...data, status: data?.status ?? 'approved'}
                        : item
                )
            );

            showUpdated();
        } catch (e) {
            console.error('❌ Could not approve the request:', e);
            setActionError('Could not approve the request');
        } finally {
            setActionLoadingId(null);
        }
    };

    const rejectRequest = async (requestId: string) => {
        setActionLoadingId(requestId);
        setActionError(null);

        try {
            const response = await fetch(routes.reject(requestId), {
                method: 'PATCH',
                credentials: 'include',
            });

            const data = await response.json().catch(() => null);

            if (!response.ok) {
                throw new Error(data?.detail ?? `Reject failed with status ${response.status}`);
            }

            setRows(
                requests.map((item) =>
                    item.id === requestId
                        ? {...item, ...data, status: data?.status ?? 'rejected'}
                        : item
                )
            );

            showUpdated();
        } catch (e) {
            console.error('❌ Could not reject the request:', e);
            setActionError('Could not reject the request');
        } finally {
            setActionLoadingId(null);
        }
    };

    const removeWorker = async (request: IncomingJoinRequest) => {
        const workerId = getWorkerId(request);

        if (!workerId) {
            setActionError('Could not determine the worker ID');
            return;
        }

        const ok = window.confirm(`Remove worker "${getWorkerName(request)}" from your team?`);
        if (!ok) return;

        setActionLoadingId(request.id);
        setActionError(null);

        try {
            const response = await fetch(routes.removeWorker(workerId), {
                method: 'PATCH',
                credentials: 'include',
            });

            const data = await response.json().catch(() => null);

            if (!response.ok) {
                throw new Error(data?.detail ?? `Remove failed with status ${response.status}`);
            }

            setRows(
                requests.map((item) =>
                    item.id === request.id
                        ? {...item, status: 'cancelled'}
                        : item
                )
            );

            showUpdated();
        } catch (e) {
            console.error('❌ Could not remove the worker:', e);
            setActionError('Could not remove the worker');
        } finally {
            setActionLoadingId(null);
        }
    };

    const visibleError = actionError ?? error;

    return (
        <div
            className={`relative flex h-[420px] max-h-[420px] min-h-0 flex-col overflow-hidden rounded-[30px] border bg-white shadow-[0_18px_45px_rgba(15,23,42,0.05)] transition sm:h-[440px] sm:max-h-[440px] lg:h-[460px] lg:max-h-[460px] ${refreshOk
                ? 'border-[#BFEED6] shadow-[0_0_0_4px_rgba(7,148,85,0.10)]'
                : 'border-[#E6ECF7]'
            } ${className}`}
        >
            <div className="shrink-0 border-b border-[#EEF2FF] px-6 py-5">
                <div className="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
                    <div className="flex min-w-0 items-start gap-4">
                        <div
                            className="flex h-12 w-12 shrink-0 items-center justify-center rounded-[18px] bg-[#F1EEFF] text-[#6C63FF]">
                            <Inbox size={22}/>
                        </div>

                        <div className="min-w-0">
                            <div className="flex flex-wrap items-center gap-2">
                                <h3 className="text-lg font-bold text-[#2B3674]">
                                    {title}
                                </h3>

                                <span className="rounded-full bg-[#F4F7FE] px-3 py-1 text-xs font-bold text-[#707EAE]">
                                    Found: {shownCount}/{total}
                                </span>

                                {pendingCount > 0 && (
                                    <span
                                        className="rounded-full bg-[#FFF7E8] px-3 py-1 text-xs font-bold text-[#B56A00]">
                                        Pending: {pendingCount}
                                    </span>
                                )}

                                {refreshOk && (
                                    <span
                                        className="rounded-full bg-[#EFFFF7] px-3 py-1 text-xs font-bold text-[#079455]">
                                        Updated
                                    </span>
                                )}
                            </div>

                            <p className="mt-1 text-sm leading-5 text-[#8F9BBA]">
                                {subtitle}
                            </p>

                            {updatedAt && (
                                <div className="mt-1 text-[11px] font-semibold text-[#079455]">
                                    Last updated: {updatedAt}
                                </div>
                            )}
                        </div>
                    </div>

                    <div className="flex flex-wrap gap-2">
                        <div className="inline-flex rounded-[18px] bg-[#F4F7FE] p-1">
                            <button
                                onClick={() => setFilter('pending')}
                                className={`rounded-[14px] px-4 py-2 text-xs font-bold transition ${
                                    filter === 'pending'
                                        ? 'bg-white text-[#2B3674] shadow-[0_8px_18px_rgba(15,23,42,0.08)]'
                                        : 'text-[#8F9BBA] hover:text-[#2B3674]'
                                }`}
                            >
                                Pending
                            </button>

                            <button
                                onClick={() => setFilter('all')}
                                className={`rounded-[14px] px-4 py-2 text-xs font-bold transition ${
                                    filter === 'all'
                                        ? 'bg-white text-[#2B3674] shadow-[0_8px_18px_rgba(15,23,42,0.08)]'
                                        : 'text-[#8F9BBA] hover:text-[#2B3674]'
                                }`}
                            >
                                All
                            </button>
                        </div>

                        <button
                            onClick={handleRefresh}
                            disabled={loading}
                            className="inline-flex items-center gap-2 rounded-[18px] border border-[#E6ECF7] bg-white px-4 py-2 text-xs font-bold text-[#6C63FF] shadow-[0_8px_18px_rgba(15,23,42,0.04)] transition hover:bg-[#F8FAFF] disabled:opacity-50"
                        >
                            {loading ? (
                                <Loader2 size={15} className="animate-spin"/>
                            ) : (
                                <RefreshCw size={15}/>
                            )}
                            {refreshOk ? 'Updated' : 'Refresh'}
                        </button>
                    </div>
                </div>
            </div>

            <div className="flex min-h-0 flex-1 flex-col p-6">
                {visibleError && (
                    <div
                        className="mb-4 shrink-0 rounded-[20px] border border-[#FFD0D5] bg-[#FFF1F3] px-4 py-3 text-sm font-semibold text-[#D92D20]">
                        {visibleError}
                    </div>
                )}

                {loading && requests.length === 0 ? (
                    <div
                        className="flex min-h-[220px] flex-1 items-center justify-center rounded-[24px] border border-dashed border-[#D9E2F2] bg-[#FBFCFF] px-4 py-10 text-sm font-semibold text-[#8F9BBA]">
                        <Loader2 size={18} className="mr-2 animate-spin"/>
                        Loading applications...
                    </div>
                ) : requests.length === 0 ? (
                    <div
                        className="flex min-h-[220px] flex-1 flex-col items-center justify-center rounded-[24px] border border-dashed border-[#D9E2F2] bg-[#FBFCFF] px-4 py-10 text-center">
                        <div
                            className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F1EEFF] text-[#6C63FF]">
                            <Inbox size={22}/>
                        </div>

                        <div className="mt-3 text-sm font-bold text-[#2B3674]">
                            No incoming requests
                        </div>

                        <div className="mt-1 text-xs text-[#8F9BBA]">
                            When a worker sends a request, it will appear here.
                        </div>
                    </div>
                ) : (
                    <div
                        className="flex min-h-0 flex-1 flex-col overflow-hidden rounded-[24px] border border-[#EEF2FF]">
                        <div
                            className="grid shrink-0 grid-cols-[1.2fr_1.2fr_0.8fr_1.1fr] gap-4 border-b border-[#EEF2FF] bg-[#FBFCFF] px-5 py-4 text-[11px] font-bold uppercase tracking-[0.16em] text-[#8F9BBA]">
                            <div>Worker</div>
                            <div>Email</div>
                            <div>Status</div>
                            <div className="text-right">Actions</div>
                        </div>

                        <div
                            ref={scrollRef}
                            onScroll={handleScroll}
                            className="min-h-0 flex-1 overflow-y-auto"
                        >
                            {requests.map((request) => {
                                const statusUi = STATUS_UI[request.status];
                                const isPending = request.status === 'pending';
                                const isApproved = request.status === 'approved';
                                const isActionLoading = actionLoadingId === request.id;
                                const publicCode = getWorkerPublicCode(request);
                                const workerId = getWorkerId(request);

                                return (
                                    <div
                                        key={request.id}
                                        className="grid grid-cols-[1.2fr_1.2fr_0.8fr_1.1fr] items-center gap-4 border-b border-[#EEF2FF] px-5 py-4 transition last:border-b-0 hover:bg-[#FBFCFF]"
                                    >
                                        <div className="flex min-w-0 items-center gap-3">
                                            <div
                                                className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[#F1EEFF] text-[#6C63FF]">
                                                <UsersRound size={19}/>
                                            </div>

                                            <div className="min-w-0">
                                                <div className="break-all text-sm font-bold text-[#2B3674]">
                                                    {getWorkerName(request)}
                                                </div>

                                                <div className="mt-1 flex flex-wrap items-center gap-2">
                                                    {publicCode && (
                                                        <span
                                                            className="rounded-full bg-[#F4F7FE] px-2.5 py-1 font-mono text-[11px] font-bold text-[#707EAE]">
                                                            {publicCode}
                                                        </span>
                                                    )}

                                                    {request.created_at && (
                                                        <span className="text-[11px] text-[#A3AED0]">
                                                            {new Date(request.created_at).toLocaleDateString('ru-RU')}
                                                        </span>
                                                    )}
                                                </div>
                                            </div>
                                        </div>

                                        <div className="min-w-0 break-all text-sm font-semibold text-[#2B3674]">
                                            {getWorkerEmail(request)}
                                        </div>

                                        <div>
                                            <span
                                                className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-bold ${statusUi.className}`}
                                            >
                                                {statusUi.icon}
                                                {statusUi.label}
                                            </span>
                                        </div>

                                        <div className="flex justify-end">
                                            {isPending ? (
                                                <div className="flex flex-wrap justify-end gap-2">
                                                    <button
                                                        onClick={() => approveRequest(request.id)}
                                                        disabled={isActionLoading}
                                                        className="inline-flex items-center gap-2 rounded-[16px] bg-[#6C63FF] px-4 py-2.5 text-xs font-bold text-white shadow-[0_10px_25px_rgba(108,99,255,0.22)] transition hover:bg-[#5B54E8] disabled:opacity-50"
                                                    >
                                                        {isActionLoading ? (
                                                            <Loader2 size={15} className="animate-spin"/>
                                                        ) : (
                                                            <UserCheck size={15}/>
                                                        )}
                                                        Approve
                                                    </button>

                                                    <button
                                                        onClick={() => rejectRequest(request.id)}
                                                        disabled={isActionLoading}
                                                        className="inline-flex items-center gap-2 rounded-[16px] border border-[#FFD0D5] bg-[#FFF1F3] px-4 py-2.5 text-xs font-bold text-[#D92D20] transition hover:bg-[#FFE4E8] disabled:opacity-50"
                                                    >
                                                        {isActionLoading ? (
                                                            <Loader2 size={15} className="animate-spin"/>
                                                        ) : (
                                                            <UserX size={15}/>
                                                        )}
                                                        Reject
                                                    </button>
                                                </div>
                                            ) : isApproved && workerId ? (
                                                <button
                                                    onClick={() => removeWorker(request)}
                                                    disabled={isActionLoading}
                                                    className="inline-flex items-center gap-2 rounded-[16px] border border-[#FFD0D5] bg-white px-4 py-2.5 text-xs font-bold text-[#D92D20] transition hover:bg-[#FFF1F3] disabled:opacity-50"
                                                >
                                                    {isActionLoading ? (
                                                        <Loader2 size={15} className="animate-spin"/>
                                                    ) : (
                                                        <Trash2 size={15}/>
                                                    )}
                                                    Delete
                                                </button>
                                            ) : (
                                                <span className="text-xs font-semibold text-[#A3AED0]">
                                                    —
                                                </span>
                                            )}
                                        </div>
                                    </div>
                                );
                            })}

                            {loading && requests.length > 0 && (
                                <div
                                    className="flex items-center justify-center gap-2 border-t border-[#EEF2FF] px-5 py-4 text-xs font-bold text-[#8F9BBA]">
                                    <Loader2 size={15} className="animate-spin"/>
                                    Loading more...
                                </div>
                            )}

                            {!loading && !done && (
                                <div className="flex justify-center border-t border-[#EEF2FF] px-5 py-4">
                                    <button
                                        onClick={loadMore}
                                        className="rounded-[16px] border border-[#E6ECF7] bg-white px-4 py-2 text-xs font-bold text-[#6C63FF] transition hover:bg-[#F8FAFF]"
                                    >
                                        Load more
                                    </button>
                                </div>
                            )}

                            {done && requests.length > 0 && (
                                <div
                                    className="border-t border-[#EEF2FF] px-5 py-4 text-center text-[11px] font-semibold text-[#A3AED0]">
                                    All applications loaded
                                </div>
                            )}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
}