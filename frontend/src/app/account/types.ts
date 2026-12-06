import type { ReactNode } from 'react';

export type Role = 'admin' | 'worker' | 'broker' | 'team_lead';

export type UserRec = Record<string, any>;

export type RoleUiConfig = {
    label: string;
    icon: ReactNode;
    badgeClass: string;
    glowClass: string;
    panelClass: string;
    accentText: string;
    subtitle: string;
};