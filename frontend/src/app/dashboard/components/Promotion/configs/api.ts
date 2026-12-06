import {http} from "@/lib/http";
import {PromotionOut, PromotionType, TopWorker} from "@/app/dashboard/components/Promotion/configs/types";
import {LIMIT_TOP_WORKERS} from "@/app/dashboard/components/Promotion/configs/config"

export const getPromotions = (url: string) =>
  http<PromotionOut[]>(url);

export const createPromotion = (data: {
  promotion_type: PromotionType;
  description: string;
  is_active: boolean;
}) =>
  http<PromotionOut>("/api/dashboard/admin/promotions", {
    method: "POST",
    json: data,
  });

export const deletePromotion = (id: string) =>
    http<void>(`/api/dashboard/admin/promotions/${id}`, {
        method: "DELETE",
    });

export const getTopWorkers = () =>
    http<TopWorker[]>(
        `/api/dashboard/admin/promotions/top-workers?limit=${LIMIT_TOP_WORKERS}`
    );

export const activatePromotion = (id: string) =>
    http<PromotionOut>(`/api/dashboard/admin/promotions/${id}/activate`, {
        method: "PATCH",
    });

export const deactivatePromotion = (id: string) =>
    http<{ status: string; id: string }>(
        `/api/dashboard/admin/promotions/${id}/deactivate`,
        {method: "PATCH"}
    );