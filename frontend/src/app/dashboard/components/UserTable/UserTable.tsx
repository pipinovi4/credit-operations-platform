'use client';

import React, {useState, useMemo} from 'react';
import {
    UserTableProps,
    defaultMapper,
} from './types';

import CardHeader from './parts/CardHeader';
import CompactTable from './parts/CompactTable';
import CardFooter from './parts/CardFooter';
import ExpandedModal from './parts/ExpandedModal';

import useLazyBucket from '@/lib/hooks/useLazyBucket';
import {useUserDetails} from './hooks/useUserDetails';
import {useDebounce} from "@/lib/hooks/useDebounce";
import UserStorage from "@/services/UserStorage";

const DEFAULT_PAGE_SIZE = 5;
const BUCKET_SIZE = 20
const MODAL_BUCKET_SIZE = 20

const UserTable: React.FC<UserTableProps> = ({
                                                 labels,
                                                 userBucketURL,
                                                 getFullUserURL,
                                                 tableHeads,
                                                 rowMappers,
                                                 requiresId,
                                                 colKeys,
                                                 pageSize = DEFAULT_PAGE_SIZE,
                                                 fixed = true,
                                                 expandedModalTitle = 'Advanced search',
                                             }) => {

    /* ---------- state ---------- */
    const [roleIdx, setRoleIdx] = useState(0);
    const [filter, setFilter] = useState('');

    /* ---------- helpers ---------- */
    const mapper = rowMappers?.[roleIdx] ?? defaultMapper;
    const bucketURL = userBucketURL[roleIdx];
    const meId = UserStorage.get()?.id;

    /* =========================================================
       🔥 COMPACT TABLE (card)
    ========================================================= */
    const compact = useLazyBucket<any>({
        baseUrl: bucketURL,
        pageSize: DEFAULT_PAGE_SIZE,
        enabled: !!bucketURL,

        resolveUrl: (base) => {
            if (!requiresId) return base;
            if (!meId) return base;
            return base.replace(/\/?$/, `/${meId}`);
        },

        // generic parser
        parseResponse: (json) => {
            const listKey = Object.keys(json ?? {}).find((k) => Array.isArray(json?.[k]));
            const list = listKey ? json[listKey] : [];
            const total = Number(json?.total ?? list.length ?? 0);
            return {list, total};
        },

        mapRow: mapper,
        tag: `user-table:compact:${roleIdx}`,
    });

    /* ---------- filter ---------- */
    const filtered = useMemo(
        () =>
            compact.rows.filter((r: any) =>
                Object.values(r)
                    .join(' ')
                    .toLowerCase()
                    .includes(filter.toLowerCase())
            ),
        [compact.rows, filter]
    );

    /* =========================================================
       🔥 MODAL (lazy loading + search)
    ========================================================= */
    const [modalOpen, setModalOpen] = useState(false);
    const [modalRole, setModalRole] = useState(0);
    const [searchRaw, setSearchRaw] = useState('');

    const search = useDebounce(searchRaw, 400);

    const modalMapper = rowMappers?.[modalRole] ?? defaultMapper;
    const modalBucketURL = userBucketURL[modalRole];

    const modalBucket = useLazyBucket<any>({
        baseUrl: modalBucketURL,
        pageSize: MODAL_BUCKET_SIZE,
        enabled: modalOpen && !!modalBucketURL,

        resolveUrl: (base) => {
            if (!requiresId) return base;
            if (!meId) return base;
            return base.replace(/\/?$/, `/${meId}`);
        },

        searchTerm: search,

        parseResponse: (json) => {
            const listKey = Object.keys(json ?? {}).find((k) => Array.isArray(json?.[k]));
            const list = listKey ? json[listKey] : [];
            const total = Number(json?.total ?? list.length ?? 0);
            return {list, total};
        },

        mapRow: modalMapper,
        tag: `user-table:modal:${modalRole}`,
    });

    /* =========================================================
       🔥 DETAIL
    ========================================================= */
    const [detailId, setDetailId] = useState<string | null>(null);
    const detailURL = getFullUserURL?.[modalRole];

    const {
        data: detailData,
        loading: detailLoading,
        error: detailError,
        refetch: refetchDetail
    } = useUserDetails(detailURL, detailId, !!detailId);

    /* ---------- handlers ---------- */
    const onRowClick = (r: { id: string }) => {
        if (!r.id) return;
        setModalRole(roleIdx);
        setDetailId(r.id);
        setModalOpen(true);
    };

    const changeRole = (i: number) => {
        if (i === roleIdx) return;
        setRoleIdx(i);
    };

    /* ---------- UI ---------- */
    const containerCls = fixed
        ? 'min-h-[420px] sm:min-h-[440px] lg:min-h-[460px]'
        : '';

    const headTitles = tableHeads?.[roleIdx];

    return (
        <>
            {/* ================= CARD ================= */}
            <div
                className={`w-full bg-white rounded-2xl shadow px-6 py-6 flex flex-col relative overflow-hidden border border-transparent hover:border-[#E5E9F6] transition ${containerCls}`}>

                <CardHeader
                    title="Table"
                    labels={labels}
                    roleIndex={roleIdx}
                    onChangeRole={changeRole}
                    onReload={compact.refetch}
                    loading={compact.loading}
                />

                <div className="flex-1 overflow-auto">
                    <CompactTable
                        rows={filtered}
                        loading={compact.loading}
                        pageSize={DEFAULT_PAGE_SIZE}
                        headTitles={headTitles}
                        onRowClick={onRowClick}
                    />
                </div>

                <CardFooter
                    skip={compact.skip}
                    pageSize={pageSize}
                    total={compact.total}
                    onOpenModal={() => {
                        setModalRole(roleIdx);
                        setModalOpen(true);
                    }}
                />

                {compact.error && (
                    <p className="mt-3 text-xs text-red-500 font-medium">
                        Error: {compact.error}
                    </p>
                )}
            </div>

            {/* ================= MODAL ================= */}
            <ExpandedModal
                open={modalOpen}
                pageSize={MODAL_BUCKET_SIZE}
                onClose={() => {
                    setModalOpen(false);
                    setDetailId(null);
                }}

                labels={labels}
                activeRole={modalRole}
                onSwitchRole={(i) => {
                    setModalRole(i);
                    setDetailId(null);
                }}

                title={expandedModalTitle}

                modalState={{
                    data: modalBucket.rows,
                    total: modalBucket.total,
                    skip: modalBucket.skip,
                    serverSkip: modalBucket.serverSkip, // ✅
                    loading: modalBucket.loading,
                    done: modalBucket.done,
                    error: modalBucket.error,
                }}

                fetchCurrent={(reset) =>
                    reset ? modalBucket.refetch() : modalBucket.loadMore()
                }

                loadMore={modalBucket.loadMore}

                onRowClick={(r) => setDetailId(r.id)}

                detailData={detailData}
                detailLoading={detailLoading}
                detailError={detailError}
                onCloseDetail={() => setDetailId(null)}
                onRefetchDetail={refetchDetail}

                colHeads={tableHeads}
                colKeys={colKeys ?? []}
            />
        </>
    );
};

export default UserTable;