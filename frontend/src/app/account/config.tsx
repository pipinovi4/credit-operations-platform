import { Shield, Briefcase, UserCircle2, UsersRound } from 'lucide-react';
import type { Role, RoleUiConfig } from './types';

export const HIDDEN_GLOBAL = [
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

export const VIEWABLE_FIELDS: Record<Role, string[]> = {
    admin: ['email', 'username'],
    worker: ['email', 'username', 'public_code'],
    broker: ['email', 'username', 'company_name', 'region', 'payout_account'],
    team_lead: ['email', 'username', 'public_code', 'department'],
};

export const EDITABLE_FIELDS: Record<Role, string[]> = {
    admin: ['username'],
    worker: ['username'],
    broker: ['username', 'company_name', 'region', 'payout_account'],
    team_lead: ['username', 'department'],
};

export const FIELD_LABELS: Record<string, string> = {
    email: 'Email',
    username: 'Username',
    company_name: 'Company',
    region: 'Region',
    public_code: 'Public code',
    payout_account: 'Payout account',
    department: 'Community',
};

export const ROLE_UI: Record<Role, RoleUiConfig> = {
    admin: {
        label: 'ADMIN',
        icon: <Shield size={18} />,
        badgeClass:
            'bg-gradient-to-r from-violet-100 to-indigo-100 text-[#4338CA] border border-violet-200',
        glowClass: 'from-violet-500/20 via-indigo-500/10 to-transparent',
        panelClass: 'border-violet-100 bg-violet-50/50',
        accentText: 'text-[#4338CA]',
        subtitle: 'Full access to account and system management.',
    },
    worker: {
        label: 'WORKER',
        icon: <UserCircle2 size={18} />,
        badgeClass:
            'bg-gradient-to-r from-sky-100 to-cyan-100 text-[#0369A1] border border-sky-200',
        glowClass: 'from-sky-500/20 via-cyan-500/10 to-transparent',
        panelClass: 'border-sky-100 bg-sky-50/50',
        accentText: 'text-[#0369A1]',
        subtitle: 'A work profile for daily tasks and dashboard access.',
    },
    broker: {
        label: 'BROKER',
        icon: <Briefcase size={18} />,
        badgeClass:
            'bg-gradient-to-r from-amber-100 to-orange-100 text-[#B45309] border border-amber-200',
        glowClass: 'from-amber-500/20 via-orange-500/10 to-transparent',
        panelClass: 'border-amber-100 bg-amber-50/50',
        accentText: 'text-[#B45309]',
        subtitle: 'Company profile and broker work details.',
    },
    team_lead: {
        label: 'TEAM LEAD',
        icon: <UsersRound size={18} />,
        badgeClass:
            'bg-gradient-to-r from-emerald-100 to-teal-100 text-[#047857] border border-emerald-200',
        glowClass: 'from-emerald-500/20 via-teal-500/10 to-transparent',
        panelClass: 'border-emerald-100 bg-emerald-50/50',
        accentText: 'text-[#047857]',
        subtitle: 'Team lead profile for managing workers and viewing team statistics.',
    },
};

export const prettify = (key: string) =>
    FIELD_LABELS[key] ??
    key.replace(/_/g, ' ').replace(/^\w/, (c) => c.toUpperCase());