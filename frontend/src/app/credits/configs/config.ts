import type {ApplicationOut, CreditOut} from "@/app/credits/configs/types";
import {DropdownOption} from "@/components/ui/Select";

export type Tab = "credits" | "applications";
export type DeletedFilter = "active" | "only" | "all";
export type StatusFilter = "all" | "new" | "treatment" | "approved" | "completed" | "rejected"
export const LIMIT = 30;

export const GRID = {
    credit: {
        admin: "grid-cols-[1.5fr_0.9fr_1fr_0.9fr_0.8fr]",
        teamLead: "grid-cols-[1.5fr_0.9fr_1fr]",
        broker: "grid-cols-[0.8fr_1.5fr_1fr_0.9fr]",
        worker: "grid-cols-[0.8fr_1.5fr_1fr_0.9fr]",
    },

    app: {
        admin: "grid-cols-[1.3fr_1.4fr_1.7fr_1fr_1.35fr]",
        teamLead: "grid-cols-[1.3fr_1.4fr_1.7fr_1fr]",
        broker: "grid-cols-[0.8fr_1.3fr_1fr_1.4fr_1.7fr]",
        worker: "grid-cols-[0.8fr_1.3fr_1fr_1.4fr_1.7fr]",
    },
} as const;

export const CELL_BASE = "truncate";

export type OpenEntity =
    | { kind: "credit"; data: CreditOut }
    | { kind: "application"; data: ApplicationOut }
    | null;

export const STATUS_OPTIONS: DropdownOption<StatusFilter>[] = [
    {value: "all", label: "All statuses"},
    {value: "new", label: "New"},
    {value: "treatment", label: "Request revision"},
    {value: "approved", label: "Approved"},
    {value: "completed", label: "Issued"},
    {value: "rejected", label: "Rejected"},
];

export const DELETED_OPTIONS: DropdownOption<DeletedFilter>[] = [
    {value: 'all', label: 'All'},
    {value: 'active', label: 'Active only'},
    {value: 'only', label: 'Deleted only'},
];
