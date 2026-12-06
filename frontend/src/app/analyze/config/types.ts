export type UserRow = {
    id: string;
    full_name?: string;
    company_name?: string;
    email?: string;
    phone?: string;
    region?: string;
    username?: string;
    created_at?: string;
    worker_username?: string;
    broker_username?: string;
    is_deleted?: boolean;
    is_active?: boolean;
};

export type SearchField = { label: string; param: string };
export type Column = { label: string; key: string };

export type EntityKey = 'applications' | 'brokers' | 'workers' | 'team_leads' | 'credits' | 'users';
export type RoleKey = 'worker' | 'broker' | 'admin' | 'team_lead';

export type ViewModeType = 'list' | 'detail';
export type StatusFilter = 'all' | 'active' | 'deleted';
export type ConfirmMode = 'delete' | 'restore';
export type AssignOpenType = null | 'worker' | 'broker'

export interface PersistedUI {
    entity: number;
    field: number;
    query: string;
    status: 'all' | 'active' | 'deleted';
}

