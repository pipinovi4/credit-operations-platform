import React from 'react';
import {
    DollarIcon,
    AnalyzeIcon,
    DealIcon,
    CompletedIcon,
} from '@/components/icons';
import {API} from "@/lib/api";

import StatCard from '@/app/dashboard/components/StatCard';
import IncomeChart from '@/app/dashboard/components/IncomeChart';
import DailyTrafficCard from '@/app/dashboard/components/DailyTraffic';
import PieStatusCard from '@/app/dashboard/components/PieStatusCard';
import InviteGenerator from "@/app/dashboard/components/InviteGenerator";
import CreateUser from "@/app/dashboard/components/CreateUser/CreateUser";
import Promotions from "@/app/dashboard/components/Promotion/Promotion";
import TeamLeadJoinRequests from "@/app/dashboard/components/TeamLeadIRequests";

export type DashboardRole = "worker" | "broker" | "admin" | "team_lead"

export type ComponentFactory = () => React.ReactNode;

export type GridSpan = {
    base?: 1 | 2 | 3 | 4;
    sm?: 1 | 2 | 3 | 4;
    md?: 1 | 2 | 3 | 4;
    lg?: 1 | 2 | 3 | 4;
    xl?: 1 | 2 | 3 | 4;
};

export type DashboardWidget = {
    id: string;
    title?: string;
    requiresId: boolean;

    /**
     * The section is not used for component styling;
     * it only divides the dashboard into logical rows and blocks.
     */
    section: "stats" | "charts" | "tables" | "actions" | "credits";

    /**
     * Order within the section.
     */
    order?: number;

    /**
     * Number of grid columns occupied by the component.
     */
    span?: GridSpan;

    render: ComponentFactory;
};

export type RoleConfig = {
    widgets: DashboardWidget[];
};

export type Config = Record<DashboardRole, RoleConfig>;

/* ---------- configs ---------- */
const dashboardConfig: Config = {
    /* ─── WORKER ───────────────────────────────────────────── */
    worker: {
        widgets: [
            {
                id: "totalApplications",
                section: "stats",
                order: 10,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DealIcon className="w-11 h-11"/>}
                        labels={["Total clients"]}
                        fetchUrls={[`${API}/api/dashboard/worker/applications/count`]}
                        valueType="number"
                    />
                ),
            },
            {
                id: "totalCredits",
                section: "stats",
                order: 20,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DealIcon className="w-11 h-11"/>}
                        labels={["Total credits"]}
                        fetchUrls={[`${API}/api/dashboard/worker/credits/count`]}
                        valueType="number"
                    />
                ),
            },
            {
                id: "totalEarned",
                section: "stats",
                order: 30,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DollarIcon className="w-11 h-11"/>}
                        labels={["Total issued"]}
                        fetchUrls={[`${API}/api/dashboard/worker/credits/total/system_commission`]}
                        valueType="money"
                    />
                ),
            },
            {
                id: "earnedMonthly",
                section: "stats",
                order: 40,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<AnalyzeIcon className="w-5 h-5 text-primary"/>}
                        labels={["Issued this month"]}
                        fetchUrls={[`${API}/api/dashboard/worker/credits/month/system_commission`]}
                        valueType="money"
                    />
                ),
            },

            {
                id: "incomeChart",
                section: "charts",
                order: 10,
                requiresId: false,
                span: {base: 1, xl: 3},
                render: () => (
                    <IncomeChart
                        labels={["Earned"]}
                        monthUrls={[`${API}/api/dashboard/worker/credits/sum/monthly`]}
                        yearUrls={[`${API}/api/dashboard/worker/credits/sum/yearly`]}
                        requiresId={false}
                    />
                ),
            },
            {
                id: "statusPie",
                section: "charts",
                order: 20,
                requiresId: false,
                span: {base: 1, xl: 1},
                render: () => (
                    <PieStatusCard
                        title="Credit status"
                        url={[`${API}/api/dashboard/worker/credits/count/by-status`]}
                        requiresId={false}
                    />
                ),
            },
        ],
    },

    /* ─── BROKER ───────────────────────────────────────────── */
    broker: {
        widgets: [
            {
                id: "totalCommission",
                section: "stats",
                order: 10,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DollarIcon className="w-11 h-11"/>}
                        labels={["Total commission", "Total amount issued"]}
                        fetchUrls={[
                            `${API}/api/dashboard/broker/credits/sum/total/broker_commission`,
                            `${API}/api/dashboard/broker/credits/sum/month/commission`,
                        ]}
                        valueType="money"
                    />
                ),
            },
            {
                id: "monthCommission",
                section: "stats",
                order: 20,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DollarIcon className="w-11 h-11"/>}
                        labels={["Commission this month", "Amount issued this month"]}
                        fetchUrls={[
                            `${API}/api/dashboard/broker/credits/sum/month/broker_commission`,
                            `${API}/api/dashboard/broker/credits/sum/month/commission`,
                        ]}
                        valueType="money"
                    />
                ),
            },
            {
                id: "commissionsCount",
                section: "stats",
                order: 30,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<AnalyzeIcon className="w-5 h-5 text-primary"/>}
                        labels={["Credits issued (total)", "Credits issued (this month)"]}
                        fetchUrls={[
                            `${API}/api/dashboard/broker/credits/count/total`,
                            `${API}/api/dashboard/broker/credits/count/month`,
                        ]}
                        valueType="number"
                    />
                ),
            },
            {
                id: "creditsStatus",
                section: "stats",
                order: 40,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DealIcon className="w-11 h-11"/>}
                        labels={["Active credits", "Completed credits"]}
                        fetchUrls={[
                            `${API}/api/dashboard/broker/credits/count/active`,
                            `${API}/api/dashboard/broker/credits/count/completed`,
                        ]}
                        valueType="number"
                    />
                ),
            },

            {
                id: "incomeChart",
                section: "charts",
                order: 10,
                requiresId: false,
                span: {base: 1, xl: 2},
                render: () => (
                    <IncomeChart
                        labels={["Earned"]}
                        monthUrls={[`${API}/api/dashboard/broker/credits/sum/monthly`]}
                        yearUrls={[`${API}/api/dashboard/broker/credits/sum/yearly`]}
                        requiresId={false}
                    />
                ),
            },
            {
                id: "dailyTraffic",
                section: "charts",
                order: 20,
                requiresId: false,
                span: {base: 1, xl: 2},
                render: () => (
                    <DailyTrafficCard
                        labels={["New clients"]}
                        fetchUrls={[`${API}/api/dashboard/broker/new-today`]}
                        yesterdayUrls={[`${API}/api/dashboard/broker/new-yesterday/sum`]}
                        requiresId={false}
                    />
                ),
            },

            {
                id: "statusPie",
                section: "tables",
                order: 10,
                requiresId: false,
                span: {base: 1, xl: 4},
                render: () => (
                    <PieStatusCard
                        title="Client status"
                        url={[`${API}/api/dashboard/broker/credits/count/by-status`]}
                        requiresId={false}
                    />
                ),
            },
        ],
    },
    /* ─── ADMIN ────────────────────────────────────────────── */
    admin: {
        widgets: [
            {
                id: "totalCommissions",
                section: "stats",
                order: 10,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DollarIcon className="w-11 h-11"/>}
                        labels={[
                            "Total issued",
                            "Broker commission",
                            "System commission",
                        ]}
                        fetchUrls={[
                            `${API}/api/dashboard/admin/credits/total/commission`,
                            `${API}/api/dashboard/admin/credits/total/broker_commission`,
                            `${API}/api/dashboard/admin/credits/total/system_commission`,
                        ]}
                        valueType="money"
                    />
                ),
            },
            {
                id: "monthlyCommissions",
                section: "stats",
                order: 20,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<AnalyzeIcon className="w-5 h-5 text-primary"/>}
                        labels={[
                            "Total issued this month",
                            "Broker commission this month",
                            "System commission this month",
                        ]}
                        fetchUrls={[
                            `${API}/api/dashboard/admin/credits/month/commission`,
                            `${API}/api/dashboard/admin/credits/month/broker_commission`,
                            `${API}/api/dashboard/admin/credits/month/system_commission`,
                        ]}
                        valueType="money"
                    />
                ),
            },
            {
                id: "totalAccounts",
                section: "stats",
                order: 30,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DealIcon className="w-11 h-11 text-white"/>}
                        labels={[
                            "Total users",
                            "Total clients",
                            "Total brokers",
                            "Total workers",
                        ]}
                        fetchUrls={[
                            `${API}/api/dashboard/admin/users/total`,
                            `${API}/api/dashboard/admin/applications/total`,
                            `${API}/api/dashboard/admin/brokers/total`,
                            `${API}/api/dashboard/admin/workers/total`,
                        ]}
                        valueType="number"
                    />
                ),
            },
            {
                id: "totalDeals",
                section: "stats",
                order: 40,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<CompletedIcon className="w-11 h-11 text-white"/>}
                        labels={["Total commissions"]}
                        fetchUrls={[`${API}/api/dashboard/admin/credits/count`]}
                    />
                ),
            },

            {
                id: "incomeChart",
                section: "charts",
                order: 10,
                requiresId: false,
                span: {base: 1, xl: 2},
                render: () => (
                    <IncomeChart
                        labels={["Issued"]}
                        monthUrls={[`${API}/api/dashboard/admin/credits/sum/monthly`]}
                        yearUrls={[`${API}/api/dashboard/admin/credits/sum/yearly`]}
                        requiresId={false}
                    />
                ),
            },
            {
                id: "dailyTraffic",
                section: "charts",
                order: 20,
                requiresId: false,
                span: {base: 1, xl: 2},
                render: () => (
                    <DailyTrafficCard
                        labels={[
                            "New workers",
                            "New brokers",
                            "New clients (workers)",
                            "New clients (brokers)",
                        ]}
                        fetchUrls={[
                            `${API}/api/dashboard/admin/workers/new-today/`,
                            `${API}/api/dashboard/admin/brokers/new-today/`,
                            `${API}/api/dashboard/admin/workers/applications/new-today/`,
                            `${API}/api/dashboard/admin/brokers/applications/new-today/`,
                        ]}
                        yesterdayUrls={[
                            `${API}/api/dashboard/admin/workers/new-yesterday/`,
                            `${API}/api/dashboard/admin/brokers/new-yesterday/`,
                            `${API}/api/dashboard/admin/workers/applications/new-yesterday/`,
                            `${API}/api/dashboard/admin/brokers/applications/new-today/`,
                        ]}
                        requiresId={false}
                    />
                ),
            },
            {
                id: "statusPie",
                section: "actions",
                order: 10,
                requiresId: false,
                span: {base: 1, xl: 1},
                render: () => (
                    <PieStatusCard
                        title="Credit status"
                        url={[`${API}/api/dashboard/admin/credits/count/by-status`]}
                        requiresId={false}
                    />
                ),
            },
            {
                id: "promotion",
                section: "actions",
                order: 20,
                requiresId: false,
                span: {base: 1, xl: 2},
                render: () => (
                    <Promotions
                        canCreate
                        canDelete
                        canToggleStatus
                        showTopWorkers
                        routes={{
                            list: '/api/dashboard/admin/promotions',
                            create: '/api/dashboard/admin/promotions',
                            delete: (id) => `/api/dashboard/admin/promotions/${id}`,
                            activate: (id) => `/api/dashboard/admin/promotions/${id}/activate`,
                            deactivate: (id) => `/api/dashboard/admin/promotions/${id}/deactivate`,
                            topWorkers: (id) => `/api/dashboard/admin/promotions/${id}/top-workers`,
                        }}
                    />
                ),
            },
            {
                id: "createUser",
                section: "credits",
                order: 30,
                requiresId: false,
                span: {base: 1, xl: 1},
                render: () => (
                    <CreateUser
                        defaultRole="APPLICATIONS"
                        fieldsList={[
                            // ────────── WORKER ──────────
                            [
                                {name: "email", label: "Email", type: "email"},
                                {name: "password", label: "Password", type: "text"},
                                {name: "username", label: "Username", type: "text"},
                                {
                                    name: "community",
                                    label: "Community",
                                    type: "select",
                                    options: ["Alpha", "Beta"],
                                },
                            ],

                            // ────────── BROKER ──────────
                            [
                                {name: "email", label: "Email", type: "email"},
                                {name: "password", label: "Password", type: "text"},
                                {name: "region", label: "Region list", type: "array"},
                                {name: "company_name", label: "Company", type: "text"},
                            ],

                            // ────────── APPLICATION ──────────
                            [
                                {name: "worker_username", label: "Worker username", type: "text"},
                                {name: "full_name", label: "Full name", type: "text"},
                                {name: "phone_number", label: "Phone", type: "text"},
                                {name: "email", label: "Email", type: "email"},
                                {name: "password", label: "Password", type: "password"},

                                {name: "amount", label: "Loan amount", type: "int", optional: true},

                                {
                                    name: "reg_address",
                                    label: "Registered addresses",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "fact_address",
                                    label: "Actual addresses",
                                    type: "text",
                                    optional: true,
                                },

                                {
                                    name: "reg_date",
                                    label: "Registration date",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "family_status",
                                    label: "Marital status",
                                    type: "text",
                                    optional: true,
                                },

                                {
                                    name: "workplace",
                                    label: "Workplace",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "org_legal_address",
                                    label: "Organization legal address",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "org_fact_address",
                                    label: "Organization actual address",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "position",
                                    label: "Job title",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "income",
                                    label: "Income (₽)",
                                    type: "int",
                                    optional: true,
                                },
                                {
                                    name: "income_proof",
                                    label: "Income verification",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "employment_date",
                                    label: "Employment date",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "org_activity",
                                    label: "Organization industry",
                                    type: "text",
                                    optional: true,
                                },

                                {
                                    name: "assets",
                                    label: "Assets",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "extra_income",
                                    label: "Additional income",
                                    type: "text",
                                    optional: true,
                                },

                                {
                                    name: "contact_person",
                                    label: "Contact person",
                                    type: "text",
                                    optional: true,
                                },
                                {
                                    name: "report_files",
                                    label: "Report files",
                                    type: "array",
                                    optional: true,
                                },
                            ],

                            // ────────── ADMIN ───────────
                            [
                                {name: "email", label: "Email", type: "email"},
                                {name: "password", label: "Password", type: "text"},
                                {name: "username", label: "Username", type: "text"},
                            ],
                        ]}
                        registrationUrls={[
                            `${API}/api/entities/create/worker`,
                            `${API}/api/entities/create/broker`,
                            `${API}/api/entities/create/application`,
                            `${API}/api/entities/create/admin`,
                        ]}
                    />
                ),
            },
            {
                id: "generateLink",
                section: "actions",
                order: 30,
                requiresId: false,
                span: {base: 1, xl: 1},
                render: () => (
                    <InviteGenerator
                        title="Invite generation"
                        createInviteUrl="/api/dashboard/admin/create-invite"
                        queryTag="admin.create-invite"
                        registerPath="/auth/register"
                        roles={[
                            {value: 'WORKER', label: 'Worker'},
                            {value: 'BROKER', label: 'Broker'},
                            {value: 'ADMIN', label: 'Admin'},
                            {value: 'TEAM_LEAD', label: 'Team lead'},
                        ]}
                        defaultRole="WORKER"
                    />
                ),
            },
        ],
    },
    team_lead: {
        widgets: [
            {
                id: "totalIssued",
                section: "stats",
                order: 0,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DollarIcon className="w-11 h-11"/>}
                        labels={["Total issued", "Issued this month"]}
                        fetchUrls={[`${API}/api/dashboard/team_lead/credits/total/system_commission`, `${API}/api/dashboard/team_lead/credits/month/system_commission`]}
                        valueType="money"
                    />
                ),
            },
            {
                id: "totalWorkers",
                section: "stats",
                order: 5,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DealIcon className="w-11 h-11"/>}
                        labels={["Total workers"]}
                        fetchUrls={[`${API}/api/dashboard/team_lead/workers/count`]}
                        valueType="number"
                    />
                ),
            },
            {
                id: "totalApplications",
                section: "stats",
                order: 10,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DealIcon className="w-11 h-11"/>}
                        labels={["Total applications"]}
                        fetchUrls={[`${API}/api/dashboard/team_lead/applications/count`]}
                        valueType="number"
                    />
                ),
            },
            {
                id: "totalCredits",
                section: "stats",
                order: 20,
                requiresId: false,
                span: {base: 1, sm: 1, xl: 1},
                render: () => (
                    <StatCard
                        icon={<DealIcon className="w-11 h-11"/>}
                        labels={["Completed credits"]}
                        fetchUrls={[`${API}/api/dashboard/team_lead/credits/count`]}
                        valueType="number"
                    />
                ),
            },
            {
                id: "incomeChart",
                section: "charts",
                order: 10,
                requiresId: false,
                span: {base: 1, xl: 3},
                render: () => (
                    <IncomeChart
                        labels={["Issued"]}
                        monthUrls={[`${API}/api/dashboard/team_lead/credits/sum/monthly`]}
                        yearUrls={[`${API}/api/dashboard/team_lead/credits/sum/yearly`]}
                        requiresId={false}
                    />
                ),
            },
            {
                id: "statusPie",
                section: "charts",
                order: 20,
                requiresId: false,
                span: {base: 1, xl: 1},
                render: () => (
                    <PieStatusCard
                        title="Credit status"
                        url={[`${API}/api/dashboard/team_lead/credits/count/by-status`]}
                        requiresId={false}
                    />
                ),
            },
            {
                id: "generateLink",
                section: "actions",
                order: 20,
                requiresId: false,
                span: {base: 1, xl: 1},
                render: () => (
                    <InviteGenerator
                        title="Worker invite"
                        createInviteUrl="/api/dashboard/team_lead/create-invite"
                        queryTag="teamlead.create-invite"
                        registerPath="/auth/register"
                        roles={[
                            {value: 'WORKER', label: 'Worker'},
                        ]}
                        defaultRole="WORKER"
                    />
                ),
            },
            {
                id: "promotion",
                section: "actions",
                order: 20,
                requiresId: false,
                span: {base: 1, xl: 3},
                render: () => (
                    <Promotions
                        canCreate={false}
                        canDelete={false}
                        canToggleStatus={false}
                        showTopWorkers={false}
                        routes={{
                            list: '/api/dashboard/team_lead/promotions',
                        }}
                    />
                ),
            },
            {
                id: "teamLeadJoinRequests",
                section: "credits",
                order: 10,
                requiresId: false,
                span: {base: 1, xl: 4},
                render: () => (
                    <TeamLeadJoinRequests
                        routes={{
                            incoming: '/api/entities/team_lead/join/incoming',
                            approve: (requestId) => `/api/entities/team_lead/join/incoming/${requestId}/approve`,
                            reject: (requestId) => `/api/entities/team_lead/join/incoming/${requestId}/reject`,
                            removeWorker: (workerId) => `/api/entities/team_lead/join/workers/${workerId}/remove`,
                        }}
                    />),
            },
        ],
    },
};

export default dashboardConfig;
