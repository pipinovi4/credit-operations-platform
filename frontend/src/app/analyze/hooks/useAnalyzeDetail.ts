// src/app/analyze/hooks/useAnalyzeDetail.ts
import {useState} from "react";
import {getApplicationDetail} from "@/app/analyze/config/api";
import type {
    EntityKey,
    ViewModeType,
} from "@/app/analyze/config/types";

type Params = {
    activeEntityKey: EntityKey;
};

export default function useAnalyzeDetail({activeEntityKey}: Params) {
    const [viewMode, setViewMode] = useState<ViewModeType>("list");
    const [detailData, setDetailData] = useState<Record<string, any> | null>(null);
    const [detailLoading, setDetailLoading] = useState(false);
    const [detailError, setDetailError] = useState<string | null>(null);
    const [selectedId, setSelectedId] = useState<string | null>(null);

    const fetchDetail = async (id: string) => {
        setViewMode("detail");
        setSelectedId(id);
        setDetailLoading(true);
        setDetailError(null);

        try {
            const data = await getApplicationDetail(id, activeEntityKey);
            setDetailData(data);
        } catch (e: any) {
            setDetailError(e.message || "Network error");
            setDetailData(null);
        } finally {
            setDetailLoading(false);
        }
    };

    const refetchDetail = async () => {
        if (selectedId) {
            await fetchDetail(selectedId);
        }
    };

    return {
        viewMode,
        setViewMode,

        detailData,
        setDetailData,

        detailLoading,
        detailError,

        selectedId,
        setSelectedId,

        fetchDetail,
        refetchDetail,
    };
}