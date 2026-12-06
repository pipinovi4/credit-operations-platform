/* ------------------------------------------------------------------
 * ExpandedModal.tsx
 * Production-ready modal: bucket pagination, profile, and CompactTable
 * ------------------------------------------------------------------ */

'use client';

import React, {
    useCallback,
    useEffect,
    useMemo,
    useRef,
    useState,
} from 'react';
import {
    ArrowLeft,
    Loader2,
    Pencil,
    X,
} from 'lucide-react';
import DropdownSelect, {DropdownOption} from '@/components/ui/Select';
import CompactTable from './CompactTable';
import type {ModalBucketState, Row} from '../types';
import {useDebounce} from '../../../../../lib/hooks/useDebounce';
import JsonDataPanel from "@/app/analyze/components/JSONDataPanel"; // verify the path
import SearchInput from "@/components/ui/SearchInput";

/* -------------------------- props --------------------------- */
export interface ExpandedModalProps {
    open: boolean;
    onClose: () => void;

    /* tabs and roles */
    labels: string[];
    activeRole: number;
    onSwitchRole: (idx: number) => void;

    /* list */
    title: string;
    modalState: ModalBucketState;
    fetchCurrent: (reset?: boolean) => void;
    loadMore: () => void;
    pageSize?: number;
    onRowClick: (row: Row) => void;
    colHeads: string[][];
    colKeys: string[][];

    /* profile */
    detailData: Record<string, unknown> | null;
    detailLoading: boolean;
    detailError: string | null;
    onCloseDetail: () => void;
    onRefetchDetail: () => void;
}

/* -------------------------- helpers ------------------------- */
const SpinnerRow = () => (
    <div className="py-4 flex items-center justify-center text-[#8F9BBA]">
        <Loader2 size={16} className="animate-spin mr-2"/> Loading…
    </div>
);

type ViewMode = 'list' | 'detail';

const FIELD_LABELS: Record<string, string> = {
    email: 'Email',
    username: 'Username',
    date: 'Date',
    company: "Company",
    region: "Region",
    name: "Name",
    phone: "Phone",
    fact_address: "Actual address",
};

/* ============================================================ */
const ExpandedModal: React.FC<ExpandedModalProps> = ({
                                                         /* 외부 props */
                                                         open,
                                                         onClose,
                                                         labels,
                                                         activeRole,
                                                         onSwitchRole,
                                                         title,
                                                         modalState,
                                                         fetchCurrent,
                                                         loadMore,
                                                         pageSize = 5,
                                                         onRowClick,
                                                         colHeads,
                                                         colKeys,
                                                         detailData,
                                                         detailLoading,
                                                         detailError,
                                                         onCloseDetail,
                                                         onRefetchDetail,
                                                     }) => {
    /* ---------------- local state ---------------- */
    const [viewMode, setViewMode] = useState<ViewMode>('list');
    const [searchRaw, setSearchRaw] = useState('');
    const debouncedSearch = useDebounce(searchRaw, 400);

    /* search field */
    const [searchField, setSearchField] =
        useState<string>(colKeys[activeRole]?.[0] ?? '');

    /* reset the search field when the role changes */
    useEffect(() => {
        const nextField = colKeys[activeRole]?.[0] ?? '';

        setSearchField(prev => (prev === nextField ? prev : nextField));
        setSearchRaw(prev => (prev === '' ? prev : ''));
    }, [activeRole, colKeys]);
    /* ---------------- derived data ---------------- */
    const keys = colKeys?.[activeRole] ?? [];
    const heads = colHeads[activeRole] ?? keys;

    const filteredRows = useMemo<Row[]>(() => {
        const term = debouncedSearch.trim().toLowerCase();
        if (!term) return modalState.data;

        return modalState.data.filter((row) => {
            const val = String((row as any)[searchField] ?? '').toLowerCase();
            return val.includes(term);
        });
    }, [modalState.data, debouncedSearch, searchField]);

    const searchActive = debouncedSearch.trim().length > 0;

// refs must be declared earlier
    const wrapperRef = useRef<HTMLDivElement | null>(null);
    const sentinelRef = useRef<HTMLDivElement | null>(null);
    const gateRef = useRef(false);

    const guardedLoadMore = useCallback(() => {
        if (gateRef.current) return;
        gateRef.current = true;
        loadMore();
    }, [loadMore]);

    // helper
    const resetScroll = useCallback(() => {
        const el = wrapperRef.current;
        if (!el) return;
        el.scrollTo({top: 0, left: 0, behavior: "auto"});
    }, []);

    useEffect(() => {
        if (!modalState.loading) gateRef.current = false;
    }, [modalState.loading]);

    useEffect(() => {
        if (!open) return;
        if (viewMode !== "list") return;
        resetScroll();
    }, [open, viewMode, debouncedSearch, searchField, activeRole, resetScroll]);

    useEffect(() => {
        if (!open) return;
        if (viewMode !== "list") return;      // ✅ key
        if (searchActive) return;
        if (modalState.loading || modalState.done) return;

        const root = wrapperRef.current;
        const target = sentinelRef.current;
        if (!root || !target) return;

        const io = new IntersectionObserver(
            (entries) => {
                if (!entries[0]?.isIntersecting) return;
                guardedLoadMore()
            },
            {root, rootMargin: "400px", threshold: 0.01}
        );

        io.observe(target);
        return () => io.disconnect();
    }, [
        open,
        viewMode,          // ✅ added
        searchActive,
        modalState.done,
        modalState.loading,
        loadMore,
    ]);

    useEffect(() => {
        if (!open) return;
        if (viewMode !== "list") return;
        if (searchActive) return;

        const root = wrapperRef.current;
        if (!root) return;

        const notScrollable = root.scrollHeight <= root.clientHeight + 5;
        if (notScrollable && !modalState.loading && !modalState.done) {
            loadMore();
        }
    }, [open, viewMode, searchActive, modalState.data.length, modalState.loading, modalState.done, loadMore]);

    /* ---------------- view-mode sync ---------------- */
    useEffect(() => {
        setViewMode(detailData || detailLoading ? 'detail' : 'list');
    }, [detailData, detailLoading]);

    /* ---------------- body-scroll lock -------------- */
    useEffect(() => {
        document.body.style.overflow = open ? 'hidden' : '';
        return () => {
            document.body.style.overflow = '';
        };
    }, [open]);

    /* ---------------- helpers ----------------------- */
    const closeAll = useCallback(() => {
        onCloseDetail();
        setSearchRaw('');
        onClose();
    }, [onClose, onCloseDetail]);

    const searchFieldOptions = useMemo<DropdownOption<string>[]>(() => {
        return keys.map((k) => ({
            value: k,
            label: FIELD_LABELS[k] ?? k,
        }));
    }, [keys]);
    return (
        <div
            className={`fixed inset-0 z-[100] flex items-center justify-center bg-black/40 backdrop-blur-sm transition-opacity duration-300 ${
                open ? 'visible opacity-100' : 'invisible opacity-0'
            }`}
            onClick={closeAll}
        >
            {/* card */}
            <div
                onClick={(e) => e.stopPropagation()}
                className={`w-full max-w-6xl bg-white rounded-2xl shadow-xl flex flex-col transform transition-all duration-300 ${
                    open ? 'scale-100 translate-y-0' : 'scale-95 translate-y-4'
                }`}
                style={{minHeight: 520, maxHeight: '80vh'}}
            >
                {/* -------- HEADER -------- */}
                <header className="px-6 pt-6 pb-4 flex items-center justify-between">
                    <div className="flex flex-col gap-1">
                        <div className="flex items-center gap-2 mb-2">
                            {viewMode === 'detail' && (
                                <button
                                    className="p-2 -ml-2 rounded-lg text-[#7144ff] hover:bg-[#F4F7FE] cursor-pointer"
                                    onClick={() => setViewMode('list')}
                                >
                                    <ArrowLeft size={18}/>
                                </button>
                            )}
                            <h3 className="text-xl font-bold text-[#2B3674]">
                                {viewMode === 'detail' ? 'Profile' : title}
                            </h3>
                        </div>

                        {viewMode === 'list' && labels.length > 1 && (
                            <div className="flex flex-wrap gap-2 mt-1">
                                {labels.map((l, i) => (
                                    <button
                                        key={l}
                                        onClick={() => {
                                            resetScroll();
                                            onSwitchRole(i);
                                        }}
                                        className={`px-3 py-1.5 rounded-lg text-sm font-medium transition cursor-pointer ${
                                            i === activeRole
                                                ? 'bg-[#7144ff] text-white shadow hover:opacity-90'
                                                : 'bg-[#F4F7FE] hover:opacity-90 text-[#2B3674]'
                                        }`}
                                    >
                                        {l}
                                    </button>
                                ))}
                            </div>
                        )}
                    </div>

                    <button
                        className="rounded-lg text-[#8F9BBA] hover:text-[#2B3674] hover:bg-[#F4F7FE] cursor-pointer"
                        onClick={closeAll}
                    >
                        <X size={20}/>
                    </button>
                </header>

                {/* -------- BODY -------- */}
                <section className="flex-1 flex flex-col overflow-auto px-6 pb-6">
                    {/* ================= LIST ================= */}
                    {viewMode === 'list' && (
                        <>
                            {/* search / refresh */}
                            <div className="mt-4 mb-3 flex items-center gap-3">
                                <SearchInput
                                    value={searchRaw}
                                    onChange={setSearchRaw}
                                    placeholder="Search…"
                                    className="flex-1"
                                    inputClassName="text-sm text-[#2B3674] placeholder:text-[#8F9BBA]"
                                    iconClassName="text-[#8F9BBA]"
                                />
                                {keys.length > 0 && (
                                    <div className="w-40">
                                        <DropdownSelect<string>
                                            value={searchField}
                                            onChange={setSearchField}
                                            options={searchFieldOptions}
                                            buttonClassName="rounded-lg bg-[#F4F7FE] hover:bg-[#EEF3FF] text-sm font-medium text-[#2B3674] border border-transparent focus:border-[#7144ff]"
                                        />
                                    </div>
                                )}
                                <button
                                    onClick={() => {
                                        resetScroll();
                                        fetchCurrent(true);
                                    }}
                                    className="px-4 py-2 rounded-lg bg-[#F4F7FE] text-[#2B3674] text-sm font-medium hover:bg-[#EEF3FF] cursor-pointer"
                                >
                                    Refresh
                                </button>
                            </div>

                            {/* table */}
                            <div
                                ref={wrapperRef}
                                className="flex-1 overflow-auto rounded-md border border-[#EEF0F6]"
                            >
                                <CompactTable
                                    rows={filteredRows}
                                    loading={modalState.loading && modalState.skip === 0}
                                    pageSize={pageSize}
                                    headTitles={heads}
                                    onRowClick={onRowClick}
                                />

                                {modalState.loading && modalState.skip > 0 && <SpinnerRow/>}
                                {!modalState.loading && modalState.done && (
                                    <div className="py-4 text-center text-[#A3AED0] text-sm">
                                        That’s all
                                    </div>
                                )}

                                <div ref={sentinelRef} className="h-6"/>
                            </div>

                            {/* footer */}
                            <div className="mt-4 flex justify-between text-[12px] text-[#8F9BBA]">
                                <div>
                                    Shown:{' '}
                                    <span className="font-semibold text-[#2B3674]">
  {modalState.serverSkip}
</span>
                                    {" "}of{" "}
                                    <span className="font-semibold text-[#2B3674]">
  {modalState.total}
</span>

                                </div>
                            </div>

                            {modalState.error && (
                                <div className="mt-3 text-xs text-red-500 font-medium">
                                    Error: {modalState.error}
                                </div>
                            )}
                        </>
                    )}

                    {/* ================= DETAIL ================= */}
                    {viewMode === 'detail' && (
                        <ProfileView
                            loading={detailLoading}
                            error={detailError}
                            data={detailData}
                            onBack={() => setViewMode('list')}
                            onRefresh={onRefetchDetail}
                        />
                    )}
                </section>
            </div>
        </div>
    );
};

export default ExpandedModal;

/* ------------------------------------------------------------------
 * ProfileView
 * ------------------------------------------------------------------ */
/* ------------------------------------------------------------------
 * ProfileView (parsed like Analyze)
 * ------------------------------------------------------------------ */
interface ProfileViewProps {
  loading: boolean;
  error: string | null;
  data: Record<string, any> | null;
  onBack: () => void;
  onRefresh: () => void;
}

const SYSTEM_KEYS_ORDER = [
  "id",
  "telegram_id",
  "username",
  "email",
  "public_code",
  "is_deleted",
  "is_active",
  "created_at",
  "updated_at",
  "broker_id",
  "worker_id",
  "taken_at_broker",
  "taken_at_worker",
];

const LABELS: Record<string, string> = {
  id: "ID",
  telegram_id: "Telegram ID",
  username: "Username",
  email: "Email",
  public_code: "Public code",
  is_deleted: "Deleted",
  is_active: "Active",
  created_at: "Created at",
  updated_at: "Updated at",
  broker_id: "Broker ID",
  worker_id: "Worker ID",
  taken_at_broker: "Assigned to broker",
  taken_at_worker: "Assigned to worker",
};

function niceLabel(k: string) {
  return LABELS[k] ?? k.replace(/_/g, " ").replace(/\b\w/g, (ch) => ch.toUpperCase());
}

function isIsoDateLike(v: any) {
  return typeof v === "string" && /^\d{4}-\d{2}-\d{2}T/.test(v);
}

function formatByKey(key: string, v: any) {
  if (v === null || v === undefined || v === "") return "—";

  if (key === "telegram_id" || key.endsWith("_id")) return String(v);
  if (typeof v === "boolean") return v ? "Yes" : "No";
  if (typeof v === "number") return v.toLocaleString();

  if (isIsoDateLike(v)) {
    const d = new Date(v);
    return isNaN(d.getTime()) ? String(v) : d.toLocaleString();
  }
  return String(v);
}

function KeyValueCard({ label, valueKey, value }: { label: string; valueKey: string; value: any }) {
  return (
    <div className="rounded-xl border border-[#EEF0F6] bg-[#FCFCFE] px-4 py-3">
      <div className="text-[11px] uppercase tracking-wide text-[#8F9BBA] font-semibold mb-1">
        {label}
      </div>
      <div className="text-sm font-medium text-[#2B3674] break-words">
        {formatByKey(valueKey, value)}
      </div>
    </div>
  );
}

const ProfileView: React.FC<ProfileViewProps> = ({ loading, error, data, onBack, onRefresh }) => {
  if (!data) {
    return (
      <div className="flex-1 flex flex-col">
        <div className="flex-1 text-sm text-[#8F9BBA]">No data</div>
        <div className="pt-4 flex gap-3">
          <button
            onClick={onBack}
            className="px-4 py-2 rounded-lg bg-[#F4F7FE] hover:bg-[#EEF3FF] text-[#2B3674] text-sm font-medium cursor-pointer"
          >
            Back
          </button>
          <button
            onClick={onRefresh}
            className="px-4 py-2 rounded-lg bg-[#7144ff] text-white text-sm font-medium hover:opacity-90 cursor-pointer"
          >
            Refresh
          </button>
        </div>
      </div>
    );
  }

  const SYSTEM_KEYS = new Set(SYSTEM_KEYS_ORDER);

  const systemEntries = SYSTEM_KEYS_ORDER
    .filter((k) => k in data)
    .map((k) => [k, data[k]] as const);

  const formData = data.data && typeof data.data === "object" ? data.data : null;

  const otherEntries = Object.entries(data).filter(([k]) => k !== "data" && !SYSTEM_KEYS.has(k));

  return (
    <div className="flex-1 flex flex-col">
      <div className="flex-1 overflow-auto">
        {loading && (
          <div className="space-y-4 animate-pulse p-1">
            {Array.from({ length: 8 }).map((_, i) => (
              <div key={i} className="h-4 w-2/3 rounded bg-[#EEF3FF]" />
            ))}
          </div>
        )}

        {!loading && error && <div className="text-sm text-red-500 font-medium">{error}</div>}

        {!loading && !error && (
          <div className="flex flex-col gap-6">
            {systemEntries.length > 0 && (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {systemEntries.map(([k, v]) => (
                  <KeyValueCard key={k} label={niceLabel(k)} valueKey={k} value={v} />
                ))}
              </div>
            )}

            {formData && <JsonDataPanel title="Application data" data={formData} />}

            {otherEntries.length > 0 && (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {otherEntries.map(([k, v]) => (
                  <KeyValueCard key={k} label={niceLabel(k)} valueKey={k} value={v} />
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      <div className="pt-4 flex gap-3">
        <button
          onClick={onBack}
          className="px-4 py-2 rounded-lg bg-[#F4F7FE] hover:bg-[#EEF3FF] text-[#2B3674] text-sm font-medium cursor-pointer"
        >
          Back
        </button>
        <button
          onClick={onRefresh}
          className="px-4 py-2 rounded-lg bg-[#7144ff] text-white text-sm font-medium hover:opacity-90 cursor-pointer"
        >
          Refresh
        </button>
      </div>
    </div>
  );
};