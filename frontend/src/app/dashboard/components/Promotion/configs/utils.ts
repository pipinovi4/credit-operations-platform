import {PromotionType} from "@/app/dashboard/components/Promotion/configs/types";


export function normalizeType(v: unknown): PromotionType {
    const raw = typeof v === 'string' ? v : (v as any)?.value ?? '';
    const up = String(raw).toUpperCase();
    if (up !== 'ALPHA' && up !== 'BETA' && up !== 'GENERAL') {
        throw new Error('Unknown promotion type');
    }
    return up as PromotionType;
}

export function toErrorMessage(e: any): string {
    if (!e) return 'Error';
    if (typeof e === 'string') return e;
    if (typeof e.message === 'string') return e.message;
    try {
        return JSON.stringify(e);
    } catch {
        return 'Error';
    }
}