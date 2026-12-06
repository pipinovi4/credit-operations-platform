'use client';

import {useEffect, useMemo, useState} from 'react';
import {motion} from 'framer-motion';
import {
    Pencil,
    Check,
    X,
    UserCircle2,
    Mail,
    KeyRound,
    ChevronRight,
    ShieldCheck,
    UsersRound,
    Search,
    Clock3,
    CheckCircle2,
    XCircle,
    Ban,
    RefreshCw,
} from 'lucide-react';
import {useRouter} from 'next/navigation';
import {roleBasedCrudService} from '@/services/crudService';

import type {Role, UserRec} from './types';
import {
    EDITABLE_FIELDS,
    HIDDEN_GLOBAL,
    ROLE_UI,
    VIEWABLE_FIELDS,
    prettify,
} from './config';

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
        icon: <UsersRound size={15}/>,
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

    return String(raw).toLowerCase() as TeamLeadRequestStatus;
};


function WorkerTeamLeadSection({user}: { user: UserRec }) {
    const [publicCode, setPublicCode] = useState('');
    const [lookupResult, setLookupResult] = useState<UserRec | null>(null);
    const [loading, setLoading] = useState(false);

    const teamLeadUsername = getTeamLeadUsername(user);
    const status = getTeamLeadStatus(user);
    const statusKey = status ?? 'not_attached';
    const statusUi = TEAMLEAD_STATUS_UI[statusKey];

    const hasTeamLead = Boolean(teamLeadUsername || user?.team_lead_id || user?.teamLeadId);
    const isPending = status === 'pending';

    const handleLookup = async () => {
        if (!publicCode.trim()) return;

        setLoading(true);

        try {
            // TODO: replace with the actual route later
            // const res = await fetch(`/api/teamlead-join/lookup/${publicCode.trim()}`, {
            //     credentials: 'include',
            // });
            // const data = await res.json();
            // setLookupResult(data);

            setLookupResult({
                username: 'teamlead_preview',
                department: 'Alpha',
                public_code: publicCode.trim(),
            });
        } catch (error) {
            console.error('❌ Could not find the team lead:', error);
            setLookupResult(null);
        } finally {
            setLoading(false);
        }
    };

    const handleSendRequest = async () => {
        if (!publicCode.trim()) return;

        setLoading(true);

        try {
            // TODO: POST /teamlead-join/requests
            // await fetch('/api/teamlead-join/requests', {
            //     method: 'POST',
            //     credentials: 'include',
            //     headers: { 'Content-Type': 'application/json' },
            //     body: JSON.stringify({ public_code: publicCode.trim() }),
            // });

            console.log('Send TeamLead request:', publicCode.trim());
        } catch (error) {
            console.error('❌ Could not send the request:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleCancelRequest = async () => {
        setLoading(true);

        try {
            // TODO: PATCH /teamlead-join/requests/{request_id}/cancel
            console.log('Cancel TeamLead request');
        } catch (error) {
            console.error('❌ Could not cancel the request:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleChangeTeamLead = () => {
        setPublicCode('');
        setLookupResult(null);
    };

    return (
        <section
            className="rounded-[30px] border border-emerald-100 bg-white p-6 shadow-[0_18px_45px_rgba(15,23,42,0.05)]">
            <div className="mb-5 flex items-start justify-between gap-4">
                <div className="flex items-start gap-4">
                    <div
                        className="flex h-13 w-13 shrink-0 items-center justify-center rounded-[22px] bg-emerald-50 text-emerald-600">
                        <UsersRound size={23}/>
                    </div>

                    <div>
                        <h3 className="text-lg font-bold text-[#2B3674]">
                            TeamLead
                        </h3>
                        <p className="mt-1 text-sm leading-6 text-[#8F9BBA]">
                            Team lead assignment, request status, and team changes.
                        </p>
                    </div>
                </div>

                <div
                    className={`inline-flex shrink-0 items-center gap-1.5 rounded-full border px-3 py-1.5 text-xs font-semibold ${statusUi.className}`}
                >
                    {statusUi.icon}
                    {statusUi.label}
                </div>
            </div>

            <div className="grid gap-4 xl:grid-cols-[minmax(260px,0.8fr)_1.4fr]">
                <div className="rounded-[24px] border border-[#EEF2FF] bg-[#FCFDFF] p-5">
                    <div className="text-[11px] uppercase tracking-[0.18em] text-[#8F9BBA]">
                        Current team lead
                    </div>

                    <div className="mt-2 break-all text-[16px] font-bold text-[#2B3674]">
                        {teamLeadUsername ?? 'Not assigned'}
                    </div>

                    {isPending && (
                        <div
                            className="mt-4 rounded-2xl border border-amber-100 bg-amber-50 px-4 py-3 text-sm leading-6 text-amber-800">
                            The application has been sent and is awaiting approval.
                        </div>
                    )}

                    {hasTeamLead && !isPending && (
                        <button
                            onClick={handleChangeTeamLead}
                            disabled={loading}
                            className="mt-4 inline-flex items-center gap-2 rounded-2xl border border-[#D9E2F2] bg-white px-4 py-2.5 text-xs font-semibold text-[#2B3674] transition hover:bg-[#F8FAFF] disabled:opacity-50"
                        >
                            <RefreshCw size={15}/>
                            Enter a new code
                        </button>
                    )}
                </div>

                <div
                    className="rounded-[24px] border border-emerald-100 bg-gradient-to-br from-emerald-50/70 via-white to-teal-50/60 p-5">
                    <div className="mb-4">
                        <div className="text-sm font-bold text-[#2B3674]">
                            Send application
                        </div>
                        <div className="mt-1 text-xs leading-5 text-[#8F9BBA]">
                            Enter the team lead public code to find them and send a request.
                        </div>
                    </div>

                    <div className="flex flex-col gap-3 lg:flex-row">
                        <input
                            value={publicCode}
                            onChange={(e) => setPublicCode(e.target.value)}
                            placeholder="Public code TeamLead"
                            className="h-12 flex-1 rounded-[18px] border border-[#D9E2F2] bg-white px-4 text-sm font-semibold text-[#2B3674] outline-none transition placeholder:font-normal placeholder:text-[#A3AED0] focus:border-emerald-500 focus:shadow-[0_0_0_4px_rgba(16,185,129,0.12)]"
                        />

                        <button
                            onClick={handleLookup}
                            disabled={loading || !publicCode.trim()}
                            className="inline-flex h-12 items-center justify-center gap-2 rounded-[18px] border border-emerald-200 bg-white px-5 text-sm font-bold text-emerald-700 transition hover:bg-emerald-50 disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            <Search size={17}/>
                            Find
                        </button>
                    </div>

                    {lookupResult && (
                        <div className="mt-4 rounded-[20px] border border-emerald-100 bg-white px-4 py-3">
                            <div className="text-xs text-[#8F9BBA]">
                                Team lead found
                            </div>

                            <div className="mt-1 text-sm font-bold text-[#2B3674]">
                                {lookupResult.username ?? '—'}
                            </div>

                            {lookupResult.department && (
                                <div className="mt-1 text-xs text-[#8F9BBA]">
                                    Department: {lookupResult.department}
                                </div>
                            )}
                        </div>
                    )}

                    <div className="mt-4 flex flex-wrap gap-2">
                        <button
                            onClick={handleSendRequest}
                            disabled={loading || !publicCode.trim()}
                            className="inline-flex items-center gap-2 rounded-[18px] bg-gradient-to-r from-emerald-500 to-teal-500 px-5 py-3 text-xs font-bold text-white shadow-[0_10px_25px_rgba(16,185,129,0.22)] transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            <Check size={15}/>
                            {hasTeamLead ? 'Change TeamLead' : 'Send application'}
                        </button>

                        {isPending && (
                            <button
                                onClick={handleCancelRequest}
                                disabled={loading}
                                className="inline-flex items-center gap-2 rounded-[18px] border border-[#D9E2F2] bg-white px-5 py-3 text-xs font-bold text-[#2B3674] transition hover:bg-[#F8FAFF] disabled:opacity-50"
                            >
                                <X size={15}/>
                                Cancel application
                            </button>
                        )}
                    </div>
                </div>
            </div>
        </section>
    );
}

export default function AccountPage() {
    const router = useRouter();

    const [user, setUser] = useState<UserRec>({});
    const [editing, setEditing] = useState<string | null>(null);
    const [temp, setTemp] = useState('');
    const [saving, setSaving] = useState(false);

    const role: Role | null = useMemo(() => {
        try {
            return JSON.parse(localStorage.getItem('user') ?? '{}').role?.toLowerCase() ?? null;
        } catch {
            return null;
        }
    }, []);

    const roleUi = role ? ROLE_UI[role] : null;

    useEffect(() => {
        try {
            setUser(JSON.parse(localStorage.getItem('user') ?? '{}'));
        } catch {
            setUser({});
        }
    }, []);

    const beginEdit = (key: string) => {
        if (!role || !EDITABLE_FIELDS[role].includes(key)) return;

        setEditing(key);
        setTemp(Array.isArray(user[key]) ? user[key].join(', ') : String(user[key] ?? ''));
    };

    const cancelEdit = () => {
        setEditing(null);
        setTemp('');
    };

    const saveEdit = async () => {
        if (!editing || !user.id) return;

        const valueToSend =
            editing === 'region'
                ? temp.split(',').map((s) => s.trim()).filter(Boolean)
                : temp.trim();

        const previousUser = user;
        const updatedUser = {...user, [editing]: valueToSend};

        setUser(updatedUser);
        localStorage.setItem('user', JSON.stringify(updatedUser));
        setSaving(true);

        try {
            console.log('fkfdskjfndsjfndsjfndsf', editing, valueToSend)
            await roleBasedCrudService.update(user.id, {
                [editing]: valueToSend,
            });
        } catch (error) {
            console.error('❌ Could not update the server:', error);
            setUser(previousUser);
            localStorage.setItem('user', JSON.stringify(previousUser));
        } finally {
            setSaving(false);
            setEditing(null);
        }
    };

    const viewable = role ? VIEWABLE_FIELDS[role] : [];
    const entries = Object.entries(user).filter(
        ([key]) => !HIDDEN_GLOBAL.includes(key) && viewable.includes(key)
    );

    const displayName = user.username || user.email || 'User';

    return (
        <div className="min-h-screen w-full bg-[#F8FAFF] px-6 py-6 lg:px-8 xl:px-10">
            <motion.div
                className="flex min-h-[calc(100vh-48px)] w-full flex-col gap-6"
                initial={{opacity: 0, y: 14}}
                animate={{opacity: 1, y: 0}}
                transition={{duration: 0.3}}
            >
                <header className="flex items-end justify-between gap-6">
                    <div>
                        <p className="text-sm font-medium text-[#707EAE]">
                            Pages / Profile
                        </p>
                        <h1 className="mt-1 text-3xl font-bold tracking-tight text-[#2B3674]">
                            Profile
                        </h1>
                    </div>

                    <div
                        className={`hidden items-center gap-2 rounded-full mr-10 px-4 py-2 text-sm font-semibold md:inline-flex ${
                            roleUi?.badgeClass ?? 'bg-white text-[#2B3674] border border-[#E6ECF7]'
                        }`}
                    >
                        {roleUi?.icon ?? <UserCircle2 size={18}/>}
                        {roleUi?.label ?? 'USER'}
                    </div>
                </header>

                <section className="grid gap-6 xl:grid-cols-[360px_1fr]">
                    <aside
                        className="rounded-[30px] border border-[#E6ECF7] bg-white p-6 shadow-[0_18px_45px_rgba(15,23,42,0.05)]">
                        <div
                            className="flex h-16 w-16 items-center justify-center rounded-[24px] bg-[#F1EEFF] text-[#6C63FF]">
                            <UserCircle2 size={34}/>
                        </div>

                        <h2 className="mt-5 break-all text-xl font-bold text-[#2B3674]">
                            {displayName}
                        </h2>

                        <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                            {roleUi?.subtitle ??
                                'Manage profile data and account security.'}
                        </p>

                        <div className="mt-6 rounded-3xl border border-[#EEF2FF] bg-[#FBFCFF] p-4">
                            <div className="flex items-center gap-3">
                                <div
                                    className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#EEF2FF] text-[#6C63FF]">
                                    <ShieldCheck size={20}/>
                                </div>

                                <div>
                                    <div className="text-sm font-bold text-[#2B3674]">
                                        Security
                                    </div>
                                    <div className="text-xs text-[#8F9BBA]">
                                        Account email and password
                                    </div>
                                </div>
                            </div>
                        </div>
                    </aside>

                    <main className="grid gap-2">
                        <section
                            className="rounded-[30px] border border-[#E6ECF7] bg-white p-6 shadow-[0_18px_45px_rgba(15,23,42,0.05)]">
                            <div className="mb-5">
                                <h3 className="text-lg font-bold text-[#2B3674]">
                                    Quick actions
                                </h3>
                                <p className="mt-1 text-sm text-[#8F9BBA]">
                                    Change account access and contact details.
                                </p>
                            </div>

                            <div className="grid gap-4 md:grid-cols-2">
                                <button
                                    onClick={() => router.push('/auth/change-email')}
                                    className="group flex items-center justify-between rounded-[24px] border border-[#E6ECF7] bg-[#FCFDFF] p-5 text-left transition hover:border-[#DCD6FF] hover:bg-[#F7F4FF]"
                                >
                                    <div className="flex items-center gap-4">
                                        <div
                                            className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#EEF2FF] text-[#6C63FF]">
                                            <Mail size={20}/>
                                        </div>

                                        <div>
                                            <div className="text-sm font-bold text-[#2B3674]">
                                                Change email
                                            </div>
                                            <div className="mt-1 text-xs text-[#8F9BBA]">
                                                Confirm new email
                                            </div>
                                        </div>
                                    </div>

                                    <ChevronRight
                                        size={19}
                                        className="text-[#A3AED0] transition group-hover:translate-x-0.5 group-hover:text-[#6C63FF]"
                                    />
                                </button>

                                <button
                                    onClick={() => router.push('/auth/reset-password')}
                                    className="group flex items-center justify-between rounded-[24px] border border-[#E6ECF7] bg-[#FCFDFF] p-5 text-left transition hover:border-[#DCD6FF] hover:bg-[#F7F4FF]"
                                >
                                    <div className="flex items-center gap-4">
                                        <div
                                            className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#EEF2FF] text-[#6C63FF]">
                                            <KeyRound size={20}/>
                                        </div>

                                        <div>
                                            <div className="text-sm font-bold text-[#2B3674]">
                                                Change password
                                            </div>
                                            <div className="mt-1 text-xs text-[#8F9BBA]">
                                                Update account access
                                            </div>
                                        </div>
                                    </div>

                                    <ChevronRight
                                        size={19}
                                        className="text-[#A3AED0] transition group-hover:translate-x-0.5 group-hover:text-[#6C63FF]"
                                    />
                                </button>
                            </div>
                        </section>


                        {role === 'worker' && (
                            <WorkerTeamLeadSection user={user}/>
                        )}

                        <section
                            className="rounded-[30px] border border-[#E6ECF7] bg-white p-6 shadow-[0_18px_45px_rgba(15,23,42,0.05)]">
                            <div className="mb-5 flex items-center justify-between gap-4">
                                <div>
                                    <h3 className="text-lg font-bold text-[#2B3674]">
                                        Profile data
                                    </h3>
                                    <p className="mt-1 text-sm text-[#8F9BBA]">
                                        Core information available for your role.
                                    </p>
                                </div>
                            </div>

                            <div className="grid gap-4 md:grid-cols-2 2xl:grid-cols-3">
                                {entries.map(([key, value]) => {
                                    const isEdit = editing === key;
                                    const editable = role ? EDITABLE_FIELDS[role].includes(key) : false;

                                    return (
                                        <div
                                            key={key}
                                            className="group rounded-[24px] border border-[#EEF2FF] bg-[#FCFDFF] p-5 transition hover:border-[#DCE4F6] hover:bg-white"
                                        >
                                            <div className="flex items-start justify-between gap-3">
                                                <div className="min-w-0 flex-1">
                                                    <div
                                                        className="text-[11px] uppercase tracking-[0.18em] text-[#8F9BBA]">
                                                        {prettify(key)}
                                                    </div>

                                                    {isEdit ? (
                                                        <input
                                                            autoFocus
                                                            value={temp}
                                                            onChange={(e) => setTemp(e.target.value)}
                                                            className="mt-2 h-11 w-full rounded-2xl border border-[#D9E2F2] bg-white px-4 text-sm text-[#2B3674] outline-none transition focus:border-[#6C63FF] focus:shadow-[0_0_0_4px_rgba(108,99,255,0.12)]"
                                                        />
                                                    ) : (
                                                        <div
                                                            className="mt-2 break-all text-[15px] font-bold text-[#2B3674]">
                                                            {Array.isArray(value)
                                                                ? value.join(', ')
                                                                : String(value ?? '—')}
                                                        </div>
                                                    )}
                                                </div>

                                                {!isEdit && editable && (
                                                    <button
                                                        onClick={() => beginEdit(key)}
                                                        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border border-[#E6ECF7] bg-white text-[#6C63FF] transition hover:bg-[#F5F7FF]"
                                                        title="Edit"
                                                    >
                                                        <Pencil size={16}/>
                                                    </button>
                                                )}
                                            </div>

                                            {isEdit && (
                                                <div className="mt-4 flex flex-wrap gap-2">
                                                    <button
                                                        onClick={saveEdit}
                                                        disabled={saving}
                                                        className="flex items-center gap-1.5 rounded-2xl bg-gradient-to-r from-[#6C63FF] to-[#8B5CF6] px-4 py-2 text-xs font-semibold text-white shadow-[0_10px_25px_rgba(108,99,255,0.24)] transition hover:opacity-95 disabled:opacity-50"
                                                    >
                                                        <Check size={14}/>
                                                        Save
                                                    </button>

                                                    <button
                                                        onClick={cancelEdit}
                                                        disabled={saving}
                                                        className="flex items-center gap-1.5 rounded-2xl border border-[#D9E2F2] bg-white px-4 py-2 text-xs font-semibold text-[#2B3674] transition hover:bg-[#F8FAFF]"
                                                    >
                                                        <X size={14}/>
                                                        Cancel
                                                    </button>
                                                </div>
                                            )}
                                        </div>
                                    );
                                })}

                                {entries.length === 0 && (
                                    <div
                                        className="col-span-full rounded-[24px] border border-dashed border-[#D9E2F2] bg-[#FBFCFF] px-4 py-10 text-center text-sm text-[#8F9BBA]">
                                        No fields are available to display
                                    </div>
                                )}
                            </div>
                        </section>
                    </main>
                </section>
            </motion.div>
        </div>
    );
}