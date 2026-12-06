'use client';

import {useEffect, useMemo, useState} from 'react';
import {AnimatePresence, motion} from 'framer-motion';
import {
    Pencil,
    Check,
    X,
    Shield,
    Briefcase,
    UserCircle2,
    Mail,
    KeyRound,
    ChevronRight,
    UsersRoundIcon,
    Clock3,
    CheckCircle2,
    XCircle,
    Ban,
    RefreshCw,
    Search
} from 'lucide-react';
import {useRouter} from 'next/navigation';
import {useProfileModal} from './useProfileModal';
import {roleBasedCrudService} from '@/services/crudService';
import WorkerTeamLeadCard from "@/components/profile/WorkerTeamLeadCard";

/* ──────────────────────────── 1. Constants ──────────────────────────── */

type Role = 'admin' | 'worker' | 'broker' | 'team_lead';
type UserRec = Record<string, any>;

const HIDDEN_GLOBAL = [
    'password',
    'password_hash',
    'accessToken',
    'refreshToken',
    'deleted',
    'created_at',
    'updated_at',
    'deleted_at',
    'id',
];

const VIEWABLE_FIELDS: Record<Role, string[]> = {
    admin: ['email', 'username'],
    worker: ['email', 'username', 'public_code'],
    broker: ['email', 'username', 'company_name', 'region', 'payout_account'],
    team_lead: ['email', 'username', 'public_code'],
};

const EDITABLE_FIELDS: Record<Role, string[]> = {
    admin: ['username'],
    worker: ['username'],
    broker: ['username', 'company_name', 'region', 'payout_account'],
    team_lead: ['username'],
};

const FIELD_LABELS: Record<string, string> = {
    email: 'Email',
    username: 'Username',
    company_name: 'Company',
    region: 'Region',
    public_code: 'Public code',
    payout_account: 'Payout account'
};

const prettify = (k: string) =>
    FIELD_LABELS[k] ?? k.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase());

const ROLE_UI: Record<
    Role,
    {
        label: string;
        icon: React.ReactNode;
        badgeClass: string;
        glowClass: string;
        panelClass: string;
        accentText: string;
        subtitle: string;
    }
> = {
    admin: {
        label: 'ADMIN',
        icon: <Shield size={18}/>,
        badgeClass:
            'bg-gradient-to-r from-violet-100 to-indigo-100 text-[#4338CA] border border-violet-200',
        glowClass: 'from-violet-500/20 via-indigo-500/10 to-transparent',
        panelClass: 'border-violet-100 bg-violet-50/50',
        accentText: 'text-[#4338CA]',
        subtitle: 'Full access to account and system management.',
    },
    worker: {
        label: 'WORKER',
        icon: <UserCircle2 size={18}/>,
        badgeClass:
            'bg-gradient-to-r from-sky-100 to-cyan-100 text-[#0369A1] border border-sky-200',
        glowClass: 'from-sky-500/20 via-cyan-500/10 to-transparent',
        panelClass: 'border-sky-100 bg-sky-50/50',
        accentText: 'text-[#0369A1]',
        subtitle: 'A work profile for daily tasks and dashboard access.',
    },
    broker: {
        label: 'BROKER',
        icon: <Briefcase size={18}/>,
        badgeClass:
            'bg-gradient-to-r from-amber-100 to-orange-100 text-[#B45309] border border-amber-200',
        glowClass: 'from-amber-500/20 via-orange-500/10 to-transparent',
        panelClass: 'border-amber-100 bg-amber-50/50',
        accentText: 'text-[#B45309]',
        subtitle: 'Company profile and broker work details.',
    },
    team_lead: {
        label: 'TEAM LEAD',
        icon: <UsersRoundIcon size={18}/>,
        badgeClass:
            'bg-gradient-to-r from-emerald-100 to-teal-100 text-[#047857] border border-emerald-200',
        glowClass: 'from-emerald-500/20 via-teal-500/10 to-transparent',
        panelClass: 'border-emerald-100 bg-emerald-50/50',
        accentText: 'text-[#047857]',
        subtitle: 'Team lead profile for managing workers and viewing team statistics.',
    },
};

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

    return String(raw).toLowerCase() as TeamLeadRequestStatus;
};

/* ──────────────────────────── 2. Component ──────────────────────────── */

export default function ProfileModal() {
    const router = useRouter();
    const {isOpen, close} = useProfileModal();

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
    }, [isOpen]);

    const roleUi = role ? ROLE_UI[role] : null;

    useEffect(() => {
        if (!isOpen) {
            setEditing(null);
            return;
        }

        try {
            setUser(JSON.parse(localStorage.getItem('user') ?? '{}'));
        } catch {
            setUser({});
        }
    }, [isOpen]);

    const beginEdit = (k: string) => {
        if (!role || !EDITABLE_FIELDS[role].includes(k)) return;
        setEditing(k);
        setTemp(Array.isArray(user[k]) ? user[k].join(', ') : String(user[k] ?? ''));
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

        const updated = {...user, [editing]: valueToSend};
        setUser(updated);
        localStorage.setItem('user', JSON.stringify(updated));
        setSaving(true);

        try {
            await roleBasedCrudService.update(user.id, {
                [editing]: valueToSend,
            });
        } catch (e) {
            console.error('❌ Could not update the server:', e);
        } finally {
            setSaving(false);
            setEditing(null);
        }
    };

    const goToChangePassword = () => {
        close();
        router.push('/auth/reset-password');
    };

    const goToChangeEmail = () => {
        close();
        router.push('/auth/change-email');
    };

    const viewable = role ? VIEWABLE_FIELDS[role] : [];
    const entries = Object.entries(user).filter(
        ([k]) => !HIDDEN_GLOBAL.includes(k) && viewable.includes(k)
    );

    return (
        <AnimatePresence>
            {isOpen && (
                <>
                    <motion.div
                        className="fixed inset-0 z-[100] bg-black/45 backdrop-blur-md"
                        initial={{opacity: 0}}
                        animate={{opacity: 1}}
                        exit={{opacity: 0}}
                        onClick={close}
                    />

                    <motion.div
                        className="fixed left-1/2 top-1/2 z-[101] flex max-h-[90vh] w-[92vw] max-w-xl
-translate-x-1/2 -translate-y-1/2 flex-col overflow-hidden rounded-[32px]
border border-white/70 bg-white shadow-[0_30px_80px_rgba(15,23,42,0.22)]"
                        initial={{scale: 0.92, opacity: 0, y: 20}}
                        animate={{scale: 1, opacity: 1, y: 0}}
                        exit={{scale: 0.94, opacity: 0, y: 16}}
                        transition={{type: 'spring', stiffness: 260, damping: 22}}
                    >
                        <div className="relative shrink-0 overflow-hidden">
                            <div
                                className={`absolute inset-0 bg-gradient-to-br ${roleUi?.glowClass ?? 'from-[#6C63FF]/20 via-transparent to-transparent'}`}
                            />
                            <div className="relative border-b border-[#EEF2FF] px-6 pb-5 pt-6">
                                <div className="flex items-start justify-between gap-4">
                                    <div className="min-w-0">
                                        <div
                                            className={`inline-flex items-center gap-2 rounded-full px-3 py-1.5 text-sm font-semibold ${roleUi?.badgeClass ?? 'bg-[#F4F7FE] text-[#2B3674]'}`}
                                        >
                                            {roleUi?.icon ?? <UserCircle2 size={18}/>}
                                            <span>{roleUi?.label ?? 'USER'}</span>
                                        </div>

                                        <h2 className="mt-4 text-[26px] font-bold tracking-tight text-[#2B3674]">
                                            Account
                                        </h2>

                                        <p className="mt-2 max-w-md text-sm leading-6 text-[#707EAE]">
                                            {roleUi?.subtitle ??
                                                'View core account details and quick actions.'}
                                        </p>
                                    </div>

                                    <button
                                        onClick={close}
                                        className="flex h-11 w-11 items-center justify-center rounded-2xl border border-[#E6ECF7] bg-white text-[#667299] transition hover:bg-[#F8FAFF] hover:text-[#2B3674]"
                                    >
                                        <X size={21}/>
                                    </button>
                                </div>
                            </div>
                        </div>

                        <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5 pb-8">
                            <div className="grid gap-4">
                                <div
                                    className={`rounded-3xl border p-4 ${roleUi?.panelClass ?? 'border-[#EEF2FF] bg-[#F8FAFF]'}`}
                                >
                                    <div className="mb-3 flex items-center justify-between">
                                        <div>
                                            <div className="text-sm font-semibold text-[#2B3674]">
                                                Quick actions
                                            </div>
                                            <div className="mt-1 text-xs leading-5 text-[#8F9BBA]">
                                                Manage account security.
                                            </div>
                                        </div>
                                    </div>

                                    <div className="grid gap-3 sm:grid-cols-2">
                                        <button
                                            onClick={goToChangeEmail}
                                            className="group flex items-center justify-between rounded-2xl border border-[#E6ECF7] bg-white px-4 py-3 text-left transition hover:border-[#C9D4F0] hover:bg-[#FCFDFF]"
                                        >
                                            <div className="flex items-center gap-3">
                                                <div
                                                    className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#EEF2FF] text-[#6C63FF]">
                                                    <Mail size={18}/>
                                                </div>
                                                <div>
                                                    <div className="text-sm font-semibold text-[#2B3674]">
                                                        Change email
                                                    </div>
                                                    <div className="text-xs text-[#8F9BBA]">
                                                        Confirm new email
                                                    </div>
                                                </div>
                                            </div>
                                            <ChevronRight
                                                size={18}
                                                className="text-[#A3AED0] transition group-hover:text-[#6C63FF]"
                                            />
                                        </button>

                                        <button
                                            onClick={goToChangePassword}
                                            className="group flex items-center justify-between rounded-2xl border border-[#E6ECF7] bg-white px-4 py-3 text-left transition hover:border-[#C9D4F0] hover:bg-[#FCFDFF]"
                                        >
                                            <div className="flex items-center gap-3">
                                                <div
                                                    className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#EEF2FF] text-[#6C63FF]">
                                                    <KeyRound size={18}/>
                                                </div>
                                                <div>
                                                    <div className="text-sm font-semibold text-[#2B3674]">
                                                        Change password
                                                    </div>
                                                    <div className="text-xs text-[#8F9BBA]">
                                                        Update account access
                                                    </div>
                                                </div>
                                            </div>
                                            <ChevronRight
                                                size={18}
                                                className="text-[#A3AED0] transition group-hover:text-[#6C63FF]"
                                            />
                                        </button>
                                    </div>
                                </div>

                                {role === 'worker' && (
                                    <WorkerTeamLeadCard user={user}/>
                                )}

                                <div className="grid gap-3">
                                    {entries.map(([k, v]) => {
                                        const isEdit = editing === k;
                                        const editable = role ? EDITABLE_FIELDS[role].includes(k) : false;

                                        return (
                                            <div
                                                key={k}
                                                className="group rounded-3xl border border-[#EEF2FF] bg-white p-4 shadow-[0_8px_25px_rgba(15,23,42,0.03)] transition hover:border-[#DCE4F6] hover:shadow-[0_12px_30px_rgba(15,23,42,0.05)]"
                                            >
                                                <div className="flex items-start justify-between gap-3">
                                                    <div className="min-w-0 flex-1">
                                                        <div
                                                            className="text-[11px] uppercase tracking-[0.18em] text-[#8F9BBA]">
                                                            {prettify(k)}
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
                                                                className="mt-2 break-all rounded-2xl bg-[#F8FAFF] px-3 py-2 font-mono text-[14px] font-semibold text-[#2B3674]">
                                                                {Array.isArray(v)
                                                                    ? v.join(', ')
                                                                    : String(v ?? '—')}
                                                            </div>
                                                        )}
                                                    </div>

                                                    {!isEdit && editable && (
                                                        <button
                                                            onClick={() => beginEdit(k)}
                                                            className="opacity-0 transition group-hover:opacity-100 flex h-10 w-10 items-center justify-center rounded-2xl border border-[#E6ECF7] bg-white text-[#6C63FF] hover:bg-[#F5F7FF]"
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
                                            className="rounded-3xl border border-dashed border-[#D9E2F2] bg-[#FBFCFF] px-4 py-8 text-center text-sm text-[#8F9BBA]">
                                            No fields are available to display
                                        </div>
                                    )}
                                </div>
                            </div>
                        </div>
                    </motion.div>
                </>
            )}
        </AnimatePresence>
    );
}