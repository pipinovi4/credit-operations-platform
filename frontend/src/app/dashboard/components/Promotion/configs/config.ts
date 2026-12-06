import {PromotionType} from "@/app/dashboard/components/Promotion/configs/types";
import {DropdownOption} from "@/components/ui/Select";
import type {PromotionOut, PTypeFilter, StatusFilter} from "@/app/dashboard/components/Promotion/configs/types";

export const TYPE_OPTIONS: DropdownOption<PromotionType>[] = [
    {value: 'ALPHA', label: 'Alpha'},
    {value: 'BETA', label: 'Beta'},
    {value: 'GENERAL', label: 'General'},
];

export const TYPE_DOT: Record<PromotionOut['promotion_type'], string> = {
    ALPHA: 'bg-[#7144ff]',
    BETA: 'bg-[#4318FF]',
    GENERAL: 'bg-slate-400',
};

export const PTYPE_OPTIONS: DropdownOption<PTypeFilter>[] = [
    {value: 'all', label: 'All'},
    {value: 'ALPHA', label: 'Alpha'},
    {value: 'BETA', label: 'Beta'},
    {value: 'GENERAL', label: 'General'},
];

export const STATUS_OPTIONS: DropdownOption<StatusFilter>[] = [
    {value: 'all', label: 'All'},
    {value: 'active', label: 'Active'},
    {value: 'inactive', label: 'Inactive'},
];

export const TYPE_LABEL = {ALPHA: 'Alpha', BETA: 'Beta', GENERAL: 'General'};

export const PAGE_STEP = 8 as const;

export const LIMIT_TOP_WORKERS = 3 as const;
