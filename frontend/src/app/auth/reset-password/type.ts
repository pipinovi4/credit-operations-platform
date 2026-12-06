import React from 'react';

export type AuthShellProps = {
    sidebarTitle: string;
    sidebarDescription: string;
    sidebarBadgeTitle: string;
    sidebarBadgeText: string;
    children: React.ReactNode;
};

export type ResetPasswordStep = 'email' | 'code' | 'password';