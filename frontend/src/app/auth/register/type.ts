import React from "react";

export type RegisterShellProps = {
    sidebarTitle: string;
    sidebarDescription: string;
    sidebarBadgeTitle: string;
    sidebarBadgeText: string;
    children: React.ReactNode;
};

export type FormValues = {
    username?: string;
    company_name?: string;
    region?: string;
    payout_account?: string;
};

export type RegisterFlowProps = {
    role: 'worker' | 'broker' | 'admin' | "team_lead";
    token: string;
};
