import React from 'react';

export type ChangeEmailStep = 'email' | 'code' | 'confirm_email';

export type AuthShellProps = {
    sidebarTitle: string;
    sidebarDescription: string;
    sidebarBadgeTitle: string;
    sidebarBadgeText: string;
    children: React.ReactNode;
};