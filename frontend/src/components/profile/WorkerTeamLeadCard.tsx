'use client';

import {useEffect, useMemo, useState} from 'react';
import {
    Check,
    UsersRoundIcon,
    Clock3,
    CheckCircle2,
    XCircle,
    Ban,
    RefreshCw,
    Search,
} from 'lucide-react';

type UserRec = Record<string, any>;

type TeamLeadRequestStatus = 'pending' | 'approved' | 'rejected' | 'cancelled' | null;

const TEAMLEAD_STATUS_UI: Record<
    Exclude<TeamLeadRequestStatus, null> | 'not_attached',
    {
        label: string;
        className: string;
        icon: React.ReactNode;
    }
> = {
    pending: {
        label: 'Pending',
        className: 'border-amber-200 bg-amber-50 text-amber-700',
        icon: <Clock3 size={15}/>,
    },
    approved: {
        label: 'Approved',
        className: 'border-emerald-200 bg-emerald-50 text-emerald-700',
        icon: <CheckCircle2 size={15}/>,
    },
    rejected: {
        label: 'Rejected',
        className: 'border-rose-200 bg-rose-50 text-rose-700',
        icon: <XCircle size={15}/>,
    },
    cancelled: {
        label: 'Cancelled',
        className: 'border-slate-200 bg-slate-50 text-slate-600',
        icon: <Ban size={15}/>,
    },
    not_attached: {
        label: 'Not assigned',
        className: 'border-slate-200 bg-slate-50 text-slate-600',
        icon: <UsersRoundIcon size={15}/>,
    },
};

const getTeamLeadUsername = (user: UserRec) => {
    return (
        user?.team_lead?.username ??
        user?.teamLead?.username ??
        user?.team_lead_username ??
        user?.teamLeadUsername ??
        null
    );
};

const getTeamLeadStatus = (user: UserRec): TeamLeadRequestStatus => {
    const raw =
        user?.team_lead_request_status ??
        user?.teamLeadRequestStatus ??
        user?.join_request_status ??
        user?.joinRequestStatus ??
        null;

    if (!raw) {
        if (user?.team_lead_id || user?.teamLeadId || getTeamLeadUsername(user)) {
            return 'approved';
        }

        return null;
    }

    const normalized = String(raw).toLowerCase();

    if (
        normalized === 'pending' ||
        normalized === 'approved' ||
        normalized === 'rejected' ||
        normalized === 'cancelled'
    ) {
        return normalized;
    }

    return null;
};

function WorkerTeamLeadCard({user}: { user: UserRec }) {
    const [publicCode, setPublicCode] = useState('');
    const [lookupResult, setLookupResult] = useState<UserRec | null>(null);
    const [myRequests, setMyRequests] = useState<UserRec[]>([]);

    const [loading, setLoading] = useState(false);
    const [requestsLoading, setRequestsLoading] = useState(false);

    const [refreshSuccess, setRefreshSuccess] = useState(false);
    const [lastUpdatedAt, setLastUpdatedAt] = useState<string | null>(null);

    const showRefreshSuccess = () => {
        setRefreshSuccess(true);
        setLastUpdatedAt(
            new Date().toLocaleTimeString('ru-RU', {
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
            })
        );

        window.setTimeout(() => {
            setRefreshSuccess(false);
        }, 1400);
    };

    const fetchMyRequests = async (silent = false) => {
        setRequestsLoading(true);

        try {
            const res = await fetch('/api/entities/team_lead/join/requests/me', {
                method: 'GET',
                credentials: 'include',
            });

            const data = await res.json().catch(() => []);

            if (!res.ok) {
                console.error('❌ Failed to load TeamLead requests:', data);
                return;
            }

            setMyRequests(Array.isArray(data) ? data : []);

            if (!silent) {
                showRefreshSuccess();
            }
        } catch (e) {
            console.error('❌ Failed to load TeamLead requests:', e);
        } finally {
            setRequestsLoading(false);
        }
    };

    useEffect(() => {
        fetchMyRequests(true);
    }, []);

    const pendingRequest = useMemo(() => {
        return myRequests.find((item) => String(item?.status).toLowerCase() === 'pending') ?? null;
    }, [myRequests]);

    const approvedRequest = useMemo(() => {
        return myRequests.find((item) => String(item?.status).toLowerCase() === 'approved') ?? null;
    }, [myRequests]);

    const latestRequest = useMemo(() => {
        return myRequests[0] ?? null;
    }, [myRequests]);

    const actualTeamLead = useMemo(() => {
        return (
            approvedRequest?.team_lead ??
            approvedRequest?.teamLead ??
            user?.team_lead ??
            user?.teamLead ??
            null
        );
    }, [approvedRequest, user]);

    const teamLeadUsername =
        actualTeamLead?.username ??
        approvedRequest?.team_lead_username ??
        approvedRequest?.teamLeadUsername ??
        latestRequest?.team_lead_username ??
        latestRequest?.teamLeadUsername ??
        getTeamLeadUsername(user);

    const status: TeamLeadRequestStatus = useMemo(() => {
        const raw =
            pendingRequest?.status ??
            approvedRequest?.status ??
            latestRequest?.status ??
            getTeamLeadStatus(user);

        if (!raw) return null;

        const normalized = String(raw).toLowerCase();

        if (
            normalized === 'pending' ||
            normalized === 'approved' ||
            normalized === 'rejected' ||
            normalized === 'cancelled'
        ) {
            return normalized;
        }

        return null;
    }, [pendingRequest, approvedRequest, latestRequest, user]);

    const statusKey = status ?? 'not_attached';
    const statusUi = TEAMLEAD_STATUS_UI[statusKey];

    const isPending = status === 'pending';
    const hasTeamLead = status === 'approved' || Boolean(
        teamLeadUsername ||
        user?.team_lead_id ||
        user?.teamLeadId
    );

    const handleLookup = async () => {
        const code = publicCode.trim();
        if (!code) return;

        setLoading(true);
        setLookupResult(null);

        try {
            const res = await fetch(
                `/api/entities/team_lead/join/lookup/${encodeURIComponent(code)}`,
                {
                    method: 'GET',
                    credentials: 'include',
                }
            );

            const data = await res.json().catch(() => null);

            if (!res.ok) {
                console.error('❌ Lookup error:', data);
                alert(data?.detail ?? 'Team lead not found');
                return;
            }

            setLookupResult(data);
        } catch (e) {
            console.error('❌ Could not find the team lead:', e);
            setLookupResult(null);
            alert('Network error while searching for the team lead');
        } finally {
            setLoading(false);
        }
    };

    const handleSendRequest = async () => {
        const code = publicCode.trim();
        if (!code) return;

        setLoading(true);

        try {
            const res = await fetch('/api/entities/team_lead/join/requests', {
                method: 'POST',
                credentials: 'include',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({public_code: code}),
            });

            const data = await res.json().catch(() => null);

            if (!res.ok) {
                console.error('❌ TeamLead request error:', data);

                if (res.status === 409) {
                    alert(data?.detail ?? 'There is already an active request or assigned team lead');
                    await fetchMyRequests(true);
                    return;
                }

                alert(data?.detail ?? 'Could not send the request');
                return;
            }

            console.log('✅ Request created:', data);

            setLookupResult(null);
            setPublicCode('');

            await fetchMyRequests();

            alert(hasTeamLead ? 'Team lead change request sent' : 'Application sent');
        } catch (e) {
            console.error('❌ Network error:', e);
            alert('Network error');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div
            className={`rounded-3xl border bg-gradient-to-br from-emerald-50/80 via-white to-teal-50/60 p-4 shadow-[0_8px_25px_rgba(15,23,42,0.03)] transition ${
                refreshSuccess
                    ? 'border-emerald-300 shadow-[0_0_0_4px_rgba(16,185,129,0.12)]'
                    : 'border-emerald-100'
            }`}
        >
            <div className="flex items-start justify-between gap-4">
                <div className="flex min-w-0 items-start gap-3">
                    <div
                        className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-white text-emerald-600 shadow-[0_8px_20px_rgba(15,23,42,0.06)]">
                        <UsersRoundIcon size={20}/>
                    </div>

                    <div className="min-w-0">
                        <div className="text-sm font-bold text-[#2B3674]">
                            TeamLead
                        </div>

                        <div className="mt-1 text-xs leading-5 text-[#8F9BBA]">
                            Search for a team lead and send an assignment or change request.
                        </div>

                        {lastUpdatedAt && (
                            <div className="mt-1 text-[11px] font-medium text-emerald-600">
                                Updated at {lastUpdatedAt}
                            </div>
                        )}
                    </div>
                </div>

                <div
                    className={`inline-flex shrink-0 items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold ${statusUi.className}`}
                >
                    {requestsLoading ? <RefreshCw size={15} className="animate-spin"/> : statusUi.icon}
                    {requestsLoading ? 'Loading' : refreshSuccess ? 'Updated' : statusUi.label}
                </div>
            </div>

            <div className="mt-4 rounded-2xl border border-white/80 bg-white/80 px-4 py-3">
                <div className="text-[11px] uppercase tracking-[0.18em] text-[#8F9BBA]">
                    Current team lead
                </div>

                <div className="mt-2 text-[15px] font-semibold text-[#2B3674]">
                    {teamLeadUsername ?? 'Not assigned'}
                </div>

                {actualTeamLead?.department && (
                    <div className="mt-1 text-xs text-[#8F9BBA]">
                        Department: {actualTeamLead.department}
                    </div>
                )}
            </div>

            {isPending && (
                <div className="mt-3 rounded-2xl border border-amber-100 bg-amber-50/80 px-4 py-3 text-sm text-amber-800">
                    The application has been sent and is awaiting team lead approval.
                </div>
            )}

            {hasTeamLead && !isPending && (
                <div className="mt-3 rounded-2xl border border-emerald-100 bg-emerald-50/80 px-4 py-3 text-sm text-emerald-800">
                    The worker is already assigned to a team lead. You can request a change using a new public code.
                </div>
            )}

            <div className="mt-4 grid gap-3">
                <div className="flex flex-col gap-2 sm:flex-row">
                    <input
                        value={publicCode}
                        onChange={(e) => setPublicCode(e.target.value)}
                        placeholder={hasTeamLead ? 'New team lead public code' : 'Public code TeamLead'}
                        className="h-11 flex-1 rounded-2xl border border-[#D9E2F2] bg-white px-4 text-sm text-[#2B3674] outline-none transition placeholder:text-[#A3AED0] focus:border-emerald-500 focus:shadow-[0_0_0_4px_rgba(16,185,129,0.12)]"
                    />

                    <button
                        onClick={handleLookup}
                        disabled={loading || !publicCode.trim()}
                        className="inline-flex h-11 items-center justify-center gap-2 rounded-2xl border border-emerald-200 bg-white px-4 text-sm font-semibold text-emerald-700 transition hover:bg-emerald-50 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                        {loading ? <RefreshCw size={16} className="animate-spin"/> : <Search size={16}/>}
                        Find
                    </button>
                </div>

                {lookupResult && (
                    <div className="rounded-2xl border border-emerald-100 bg-white px-4 py-3">
                        <div className="text-xs text-[#8F9BBA]">
                            Team lead found
                        </div>

                        <div className="mt-1 text-sm font-semibold text-[#2B3674]">
                            {lookupResult.username ?? '—'}
                        </div>

                        {lookupResult.department && (
                            <div className="mt-1 text-xs text-[#8F9BBA]">
                                Department: {lookupResult.department}
                            </div>
                        )}

                        {lookupResult.public_code && (
                            <div className="mt-1 text-xs text-[#8F9BBA]">
                                Code: {lookupResult.public_code}
                            </div>
                        )}
                    </div>
                )}

                <div className="flex flex-wrap gap-2">
                    <button
                        onClick={handleSendRequest}
                        disabled={loading || !publicCode.trim() || isPending}
                        className="inline-flex items-center gap-2 rounded-2xl bg-gradient-to-r from-emerald-500 to-teal-500 px-4 py-2.5 text-xs font-semibold text-white shadow-[0_10px_25px_rgba(16,185,129,0.22)] transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                        {loading ? <RefreshCw size={15} className="animate-spin"/> : <Check size={15}/>}
                        {isPending
                            ? 'The application has already been sent'
                            : hasTeamLead
                                ? 'Send change request'
                                : 'Send application'}
                    </button>

                    <button
                        onClick={() => fetchMyRequests()}
                        disabled={requestsLoading}
                        className="inline-flex items-center gap-2 rounded-2xl border border-[#D9E2F2] bg-white px-4 py-2.5 text-xs font-semibold text-[#2B3674] transition hover:bg-[#F8FAFF] disabled:opacity-50"
                    >
                        <RefreshCw size={15} className={requestsLoading ? 'animate-spin' : ''}/>
                        {refreshSuccess ? 'Updated' : 'Refresh'}
                    </button>
                </div>
            </div>
        </div>
    );
}

export default WorkerTeamLeadCard;