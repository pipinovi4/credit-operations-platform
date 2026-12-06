export type PromotionType = 'ALPHA' | 'BETA' | 'GENERAL';

export type PromotionOut = {
    id: string;
    promotion_type: PromotionType;
    description: string;
    is_active: boolean;
    created_at: string;
    updated_at: string;
};

export type PTypeFilter = 'all' | 'ALPHA' | 'BETA' | 'GENERAL';

export type StatusFilter = 'all' | 'active' | 'inactive';

export type TopWorker = { worker_id: string, username: string, credits_count: number, credits_sum_amount: string, };