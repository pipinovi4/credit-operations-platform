/* ------------------------------------------------------------------
 * Analytics page configuration.
 * -----------------------------------------------------------------*/
import {API} from "@/lib/api";
import {DropdownOption} from "@/components/ui/Select";
import {Column, EntityKey, SearchField, StatusFilter, RoleKey} from "@/app/analyze/config/types";

export type EntityCfg = {
    entityLabel: string;
    endpoint: string;
    fields: SearchField[];
    columns: Column[];
    detailEndpoint?: string;
    listKey?: EntityKey;
};

export type RoleCfg = {
    pageSize: number;
    entities: Partial<Record<EntityKey, EntityCfg>>;
};

/* base arrays */

const applicationSearch: SearchField[] = [
    {label: 'E-mail', param: 'email'},
    {label: 'Phone', param: 'phone'},
    {label: 'Full name', param: 'full_name'},
];

const applicationCols: Column[] = [
    {label: 'Full name', key: 'data.full_name'},
    {label: 'Phone', key: 'data.phone'},
    {label: 'Email', key: 'data.email'},
    {label: 'Worker', key: 'worker_username'}
];

const brokerCols: Column[] = [
    {label: 'Email', key: 'email'},
    {label: 'Username', key: 'username'},
    {label: 'Regions', key: 'region'},
    {label: 'Created', key: 'created_at'},
];

const workerCols: Column[] = [
    {label: 'Email', key: 'email'},
    {label: 'Username', key: 'username'},
    {label: 'Created', key: 'created_at'},
];

const teamLeadCols: Column[] = [
    {label: 'Email', key: 'email'},
    {label: 'Username', key: 'username'},
    {label: 'Community', key: 'department'},
    {label: 'Public code', key: 'public_code'},
    {label: 'Created', key: 'created_at'},
];

/* endpoints */

const workerBase = `${API}/api/dashboard/worker/application/filter/bucket`;
const brokerBase = `${API}/api/dashboard/broker/application/filter/bucket`;
const teamleadWrBase = `${API}/api/dashboard/team_lead/workers/filter/bucket`;
const teamleadClBase = `${API}/api/dashboard/team_lead/applications/filter/bucket`;
const adminClBase = `${API}/api/dashboard/admin/applications/filter/bucket`;
const adminBrBase = `${API}/api/dashboard/admin/brokers/filter/bucket`;
const adminWrBase = `${API}/api/dashboard/admin/workers/filter/bucket`;
const adminTlBase = `${API}/api/dashboard/admin/teamleads/filter/bucket`;
/* final cfg */

export const ANALYZE_CFG: Record<RoleKey, RoleCfg> = {
    worker: {
        pageSize: 20,
        entities: {
            applications: {
                entityLabel: 'Applications',
                endpoint: workerBase,
                fields: applicationSearch,
                columns: applicationCols,
                listKey: 'workers',
            },
        },
    },
    broker: {
        pageSize: 20,
        entities: {
            applications: {
                entityLabel: 'Applications',
                endpoint: brokerBase,
                fields: applicationSearch,
                columns: applicationCols,
                detailEndpoint: "/api/dashboard/broker/application/",
                listKey: 'brokers',
            },
        },
    },
    admin: {
        pageSize: 20,
        entities: {
            applications: {
                entityLabel: 'Applications',
                endpoint: adminClBase,
                fields: applicationSearch,
                columns: applicationCols,
                detailEndpoint: `${API}/api/dashboard/admin/application/`,
                listKey: 'applications',
            },
            brokers: {
                entityLabel: 'Brokers',
                endpoint: adminBrBase,
                fields: [
                    {label: 'Email', param: 'email'},
                    {label: 'Company', param: 'company_name'},
                    {label: 'Regions', param: 'region'},
                ],
                detailEndpoint: `${API}/api/dashboard/admin/broker/`,
                columns: brokerCols,
                listKey: 'brokers',
            },
            workers: {
                entityLabel: 'Workers',
                endpoint: adminWrBase,
                fields: [
                    {label: 'Email', param: 'email'},
                    {label: 'Username', param: 'username'},
                ],
                detailEndpoint: `${API}/api/dashboard/admin/worker/`,
                columns: workerCols,
                listKey: 'workers',
            },
            team_leads: {
                entityLabel: 'Team leads',
                endpoint: adminTlBase,
                fields: [
                    {label: 'Email', param: 'email'},
                    {label: 'Username', param: 'username'},
                    {label: 'Community', param: 'department'},
                    {label: 'Public code', param: 'public_code'},
                ],
                detailEndpoint: `${API}/api/dashboard/admin/team_lead/`,
                columns: teamLeadCols,
                listKey: 'team_leads',
            },
        },
    },
    team_lead: {
        pageSize: 20,
        entities: {
            applications: {
                entityLabel: 'Team applications',
                endpoint: teamleadClBase,
                fields: applicationSearch,
                columns: applicationCols,
                detailEndpoint: `${API}/api/dashboard/team_lead/application/`,
                listKey: 'applications',
            },
            workers: {
                entityLabel: 'Workers',
                endpoint: teamleadWrBase,
                fields: [
                    {label: 'Email', param: 'email'},
                    {label: 'Username', param: 'username'},
                    {label: 'Community', param: 'department'},
                ],
                detailEndpoint: `${API}/api/dashboard/team_lead/worker/`,
                columns: workerCols,
                listKey: 'workers',
            },
        },
    },
};

export const FIELD_TITLES_RU: Record<string, string> = {
    id: "ID",
    telegram_id: "Telegram ID",

    is_deleted: "Deleted",
    created_at: "Created at",
    broker_username: "Assigned to broker",
    worker_username: "Assigned to worker",
    payout_account: "Payout account",

    // --- Access ---
    access_code: "Access code",

    // --- Basic identity ---
    full_name: "Full name",
    phone: "Phone",
    email: "Email",
    username: "Username",
    department: "Department",
    company_name: "Company name",
    region: "Regions",
    loan_amount: "Loan amount",
    id_number: "Document number",
    reg_address: "Registered address",
    actual_address: "Actual address",
    dob: "Date of birth",
    marital_status: "Marital status",

    // --- Employment root ---
    employment_status: "Employment status",

    // ======================
    //   EMPLOYED
    // ======================
    employer_name: "Employer name",
    employer_reg_address: "Employer registered address",
    employer_actual_address: "Employer actual address",
    job_title: "Job title",
    income_net_monthly: "Monthly net income",
    income_proof: "Income verification",
    employment_start_date: "Employment start date",
    employer_industry: "Employer industry",

    // ======================
    //   BUSINESS OWNER / CORPORATION
    // ======================
    business_name: "Business name",
    business_reg_number: "Business registration number",
    business_reg_date: "Business registration date",
    business_turnover_monthly: "Monthly turnover",
    business_credit_lines: "Business credit lines",
    business_tax_regime: "Tax regime",
    business_doc_upload: "Business documents",

    // ======================
    //   SELF-EMPLOYED
    // ======================
    activity_field: "Industry",
    supporting_doc_upload: "Supporting documents",

    // ======================
    //   STUDENT
    // ======================
    university_name: "Educational institution",
    study_dates: "Study period",
    study_mode: "Study format",
    income_present: "Has income",
    guarantor_available: "Has a guarantor",

    // ======================
    //   RETIRED
    // ======================
    pension_amount: "Pension amount",
    additional_income: "Additional income",

    // ======================
    //   UNEMPLOYED
    // ======================
    regular_income: "Regular income",

    // ======================
    //   SHARED BRANCHES
    // ======================
    income_amount: "Income amount",
    additional_income_details: "Additional income details",
    regular_income_details: "Regular income details",

    assets_owned: "Has assets",
    assets_details: "Asset description",

    guarantor_optional: "Guarantor (optional)",
    guarantor_fullname: "Guarantor full name",
    guarantor_phone: "Guarantor phone",
    guarantor_relation: "Relationship to guarantor",
    public_code: "Public code",
    team_lead_id: "Team lead ID",
    team_lead_username: "Team lead",
};

export const FIELD_GROUPS: Record<string, string> = {
    id: "main",
    telegram_id: "main",

    is_deleted: "system",
    created_at: "system",
    broker_username: "system",
    worker_username: "system",
};

export const GROUP_TITLES: Record<string, string> = {
    tech: "Technical data",
    account: "Account data",
    main: "Main information",
    system: "System data",
    other: "Other"
};

export const FIELD_GROUPS_BY_ENTITY: Partial<Record<EntityKey, Record<string, string>>> = {
    applications: {
        broker_id: "tech",
        worker_id: "tech",
        broker_username: "tech",
        worker_username: "tech",
    },
    brokers: {
        username: "account",
        email: "account",
        company_name: "account",
        region: "account",
        payout_account: "account",
    },
    workers: {
        public_code: "account",
        email: "account",
        username: "account",
        department: "account",
    },
    team_leads: {
        public_code: "account",
        email: "account",
        username: "account",
        department: "account",
    },
};

export const BLOCKED = new Set(['id', 'created_at', 'updated_at', 'role']);

export const SYSTEM_KEYS_ORDER = [
    "id",
    "telegram_id",
    "is_deleted",
    "is_active",
    "created_at",
    "updated_at",
    "broker_id",
    "worker_id",
    "broker_username",
    "worker_username",
];

export const LS_CACHE_KEY = 'analyzeCache';

export const LS_STATE_KEY = 'analyzeState';

export const STATUS_OPTIONS: DropdownOption<StatusFilter>[] = [
    {value: 'all', label: 'All'},
    {value: 'active', label: 'Active'},
    {value: 'deleted', label: 'Deleted'},
];

export const ENTITY_TO_API: Partial<Record<EntityKey, string>> = {
    applications: "application",
    brokers: "broker",
    workers: "worker",
    team_leads: "team_lead",
};

export const ASSIGN_WORKER_KEYS = new Set(["worker_username", "taken_by_worker", "assigned_worker", "worker_username"]);
export const ASSIGN_BROKER_KEYS = new Set(["broker_username", "taken_by_broker", "assigned_broker", "broker_username"]);

export const BROKER_HIDDEN_KEYS = new Set<string>([
    // previous values:
    "broker_username",
    "worker_username",

    // ✅ these values from the screenshot:
    "taken_at_broker",
    "taken_at_worker",

    // (optional, if they also appear elsewhere)
    "assigned_broker",
    "assigned_worker",
    "broker_username",
    "worker_username",
]);

export const EDIT_ALLOWLIST: Partial<Record<EntityKey, Set<string>>> = {
    applications: new Set([
        // --- assign keys (sent to assignment endpoints)
        ...Array.from(ASSIGN_WORKER_KEYS),
        ...Array.from(ASSIGN_BROKER_KEYS),

        // --- system-ish (if this should actually be allowed)
        "access_code",

        // --- Basic identity ---
        "full_name",
        "phone",
        "email",
        "username",
        "department",
        "company_name",
        "region",
        "loan_amount",
        "id_number",
        "reg_address",
        "actual_address",
        "dob",
        "marital_status",

        // --- Employment root ---
        "employment_status",

        // ======================
        //   EMPLOYED
        // ======================
        "employer_name",
        "employer_reg_address",
        "employer_actual_address",
        "job_title",
        "income_net_monthly",
        "income_proof",
        "employment_start_date",
        "employer_industry",

        // ======================
        //   BUSINESS OWNER / CORPORATION
        // ======================
        "business_name",
        "business_reg_number",
        "business_reg_date",
        "business_turnover_monthly",
        "business_credit_lines",
        "business_tax_regime",
        "business_doc_upload",

        // ======================
        //   SELF-EMPLOYED
        // ======================
        "activity_field",
        "supporting_doc_upload",

        // ======================
        //   STUDENT
        // ======================
        "university_name",
        "study_dates",
        "study_mode",
        "income_present",
        "guarantor_available",

        // ======================
        //   RETIRED
        // ======================
        "pension_amount",
        "additional_income",

        // ======================
        //   UNEMPLOYED
        // ======================
        "regular_income",

        // ======================
        //   SHARED BRANCHES
        // ======================
        "income_amount",
        "additional_income_details",
        "regular_income_details",

        "assets_owned",
        "assets_details",

        "guarantor_optional",
        "guarantor_fullname",
        "guarantor_phone",
        "guarantor_relation",
        "data"
    ]),

    brokers: new Set([
        "email",
        "username",
        "company_name",
        "region",
        "is_active",
    ]),

    workers: new Set([
        "email",
        "username",
        "department",
        "is_active",
    ]),
};

// src/app/analyze/config.ts/valueLabels.ts

// analyze/config.ts/valueLabels.ts
export const FIELD_VALUE_LABELS_RU: Record<string, Record<string, string>> = {
    marital_status: {
        single: "Single",
        married: "Married",
        divorced: "Divorced",
        widowed: "Widowed",
    },
    employment_status: {
        Employed: "Employee",
        "Business owner / Corporation": "Business / Company",
        "Self-employed": "Self-employed",
        Student: "Student",
        Retired: "Retired",
        Unemployed: "Unemployed",
    },
    income_proof: {
        "2NDFL": "2-NDFL",
        BANK: "Bank statement",
        EMPLOYER: "Employer certificate",
        OTHER: "Other",
    },
    business_credit_lines: {
        Yes: "Yes",
        No: "No",
    },
    income_present: {
        Yes: "Yes",
        No: "No",
    },
    guarantor_available: {
        Yes: "Yes",
        No: "No",
    },
    guarantor_optional: {
        Yes: "Yes",
        No: "No",
    },
    additional_income: {
        Yes: "Yes",
        No: "No",
    },
    assets_owned: {
        Yes: "Yes",
        No: "No",
    },
    regular_income: {
        Yes: "Yes",
        No: "No",
    },
    guarantor_relation: {
        relative: "Relative",
        spouse: "Spouse",
        friend: "Friend",
        colleague: "Colleague",
        other: "Other",
    },
    business_tax_regime: {
        Simplified: "Simplified taxation",
        General: "General taxation / Corporate",
        Other: "Other",
    },
    study_mode: {
        "Full-time": "Full-time",
        "Part-time": "Part-time",
        Online: "Remote",
    },
    loan_amount: {
        MAX: "Maximum available",
        UNKNOWN: "Not sure yet",
        SKIP: "Skip step",
    },
};

export const COMMON_VALUE_LABELS_RU: Record<string, string> = {
    Yes: "Yes",
    No: "No",
    OTHER: "Other",
    Other: "Other",
};