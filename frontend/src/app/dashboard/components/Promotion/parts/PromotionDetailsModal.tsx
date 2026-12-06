'use client';

/**
 * PromotionDetailsModal — view + actions (activate/deactivate/delete).
 * -------------------------------------------------------------------
 * - Russian UI, English docs.
 * - Delete uses a custom ConfirmDialog (no window.confirm).
 * - On delete: closes confirm, closes modal, optimistic cache removal,
 *   then invalidates active promotion queries.
 */

import React from 'react';
import {AnimatePresence, motion} from 'framer-motion';
import {Check, Loader2, Trash2, Users, X} from 'lucide-react';
import {useMutation, useQuery, useQueryClient} from '@tanstack/react-query';
import ConfirmDialog from './ConfirmDialog';
import {TYPE_DOT} from '@/app/dashboard/components/Promotion/configs/config';
import {PromotionOut, TopWorker} from '@/app/dashboard/components/Promotion/configs/types';
import {getTopWorkers, activatePromotion, deactivatePromotion, deletePromotion} from '@/app/dashboard/components/Promotion/configs/api';


type RouteBuilder = string | ((id: string) => string);

type Props = {
    promo: PromotionOut | null;
    open: boolean;
    routes?: {
        topWorkers?: RouteBuilder;
        activate?: RouteBuilder;
        deactivate?: RouteBuilder;
        delete?: RouteBuilder;
    };
    canDelete?: boolean;
    canToggleStatus?: boolean;
    showTopWorkers?: boolean;
    queryKeyPrefix?: string;
    onClose: () => void;
    onDeleted: (id: string) => void;
};

export default function PromotionDetailsModal({
                                                  promo,
                                                  open,
                                                  onClose,
                                                  onDeleted,
                                              }: Props) {
    const qc = useQueryClient();
    const pid = promo?.id ?? '';

    const {data: workers, isLoading} = useQuery<TopWorker[]>({
        queryKey: ['top-workers', {pid}],
        queryFn: async () => await getTopWorkers(),
        enabled: open && Boolean(pid),
        staleTime: 5000,
    });

    const activate = useMutation({
        mutationFn: async (id: string) => await activatePromotion(id),
        onSuccess: async () => {
            await qc.invalidateQueries({queryKey: ['promotions']});
            onClose();
        },
    });

    const deactivate = useMutation({
        mutationFn: async (id: string) => await deactivatePromotion(id),
        onSuccess: async () => {
            await qc.invalidateQueries({queryKey: ['promotions']});
            onClose();
        },
    });

    const [confirmOpen, setConfirmOpen] = React.useState(false);

    const remove = useMutation({
        mutationFn: (id: string) => deletePromotion(id),
        onMutate: async (id) => {
            const queries = qc.getQueriesData<PromotionOut[]>({queryKey: ['promotions']});
            queries.forEach(([key, list]) => {
                qc.setQueryData(key, (list ?? []).filter((p) => p.id !== id));
            });
        },
        onSettled: async () => {
            await qc.invalidateQueries({queryKey: ['promotions'], refetchType: 'active'});
            onDeleted(pid);
        },
    });

    const handleConfirmDelete = React.useCallback(() => {
        const id = promo?.id;
        if (!id) return;

        remove.mutate(id);
        setConfirmOpen(false);
        onClose();
    }, [promo, onClose, remove]);

    return (
        <AnimatePresence>
            {open && promo && (
                <motion.div
                    key="overlay-details"
                    initial={{opacity: 0}}
                    animate={{opacity: 1}}
                    exit={{opacity: 0}}
                    transition={{duration: 0.2}}
                    className="fixed inset-0 z-[60] flex items-center justify-center bg-black/40 backdrop-blur-sm"
                    onClick={onClose}
                    role="dialog"
                    aria-modal
                >
                    <motion.div
                        key="dialog-details"
                        initial={{scale: 0.94, opacity: 0}}
                        animate={{scale: 1, opacity: 1}}
                        exit={{scale: 0.94, opacity: 0}}
                        transition={{duration: 0.2}}
                        onClick={(e) => e.stopPropagation()}
                        className="w-[min(820px,94vw)] rounded-3xl border border-slate-200 bg-white p-5 shadow-2xl"
                    >
                        {/* Header */}
                        <div className="mb-4 flex items-center justify-between">
                            <div className="flex items-center">
                                <span
                                    className={['h-2.5 w-2.5 rounded-full mr-2', TYPE_DOT[promo.promotion_type]].join(' ')}/>
                                <h3 className="text-xl font-extrabold text-[#2B3674]">Promotion {promo.promotion_type}</h3>
                                <span
                                    className={[
                                        'ml-2 rounded-full px-2 py-0.5 text-xs',
                                        promo.is_active ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-600',
                                    ].join(' ')}
                                >
                  {promo.is_active ? 'Active' : 'Inactive'}
                </span>
                            </div>
                            <button onClick={onClose}
                                    className="cursor-pointer rounded-full p-1 text-slate-500 hover:bg-slate-100"
                                    title="Close">
                                <X size={18}/>
                            </button>
                        </div>

                        {/* Body */}
                        <div className="rounded-2xl border border-slate-200 bg-slate-50/60 p-4 text-sm">
                            <div className="mb-1 text-xs font-medium text-[#8F9BBA]">Description</div>
                            <p className="whitespace-pre-wrap text-slate-700">{promo.description}</p>
                        </div>

                        <div className="flex flex-col">
                            <div className="ml-2 flex items-center gap-2 my-2 text-sm font-semibold text-[#2B3674]">
                                <Users size={16}/> Top 3 workers
                            </div>
                            <div className="rounded-2xl border border-slate-200 bg-white">
                                <div className="grid grid-cols-5 gap-0 px-4 py-2 text-xs text-slate-500">
                                    <div className="col-span-1">Username</div>
                                    <div className="col-span-3 text-center">Issued amount</div>
                                    <div className="col-span-1 text-center">Credit count</div>
                                </div>
                                <div>
                                    {isLoading ? (
                                        <div className="flex items-center justify-center gap-2 py-6 text-slate-500">
                                            <Loader2 className="animate-spin" size={16}/> Loading…
                                        </div>
                                    ) : workers?.length ? (
                                        workers.map((w) => (
                                            <div key={w.worker_id}
                                                 className="grid grid-cols-5 items-center px-4 py-2 text-sm">
                                                <div className="col-span-1 truncate">{w.username}</div>
                                                <div className="col-span-3 text-center font-medium">{w.credits_sum_amount}₽</div>
                                                <div
                                                    className="col-span-1 text-center">{w.credits_count}</div>
                                            </div>
                                        ))
                                    ) : (
                                        <div className="py-6 text-center text-sm text-slate-500">Nothing here yet</div>
                                    )}
                                </div>
                            </div>
                        </div>

                        {/* Actions */}
                        <div className="mt-6 flex flex-wrap justify-between gap-2">
                            <button
                                onClick={() => setConfirmOpen(true)}
                                disabled={remove.isPending}
                                className="cursor-pointer inline-flex items-center gap-2 rounded-xl border border-rose-300 bg-rose-50 px-4 py-2 text-sm text-rose-700 hover:bg-rose-100 disabled:opacity-50"
                                title="Delete (soft delete)"
                            >
                                {remove.isPending ? <Loader2 size={16} className="animate-spin"/> : <Trash2 size={16}/>}
                                Delete
                            </button>

                            {promo.is_active ? (
                                <button
                                    onClick={() => deactivate.mutate(pid)}
                                    disabled={deactivate.isPending}
                                    className="cursor-pointer inline-flex items-center gap-2 rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
                                    title="Deactivate"
                                >
                                    {deactivate.isPending ? <Loader2 size={16} className="animate-spin"/> :
                                        <X size={16}/>}
                                    Deactivate
                                </button>
                            ) : (
                                <button
                                    onClick={() => activate.mutate(pid)}
                                    disabled={activate.isPending}
                                    className="cursor-pointer inline-flex items-center gap-2 rounded-xl bg-[#7144ff] px-4 py-2 text-sm font-semibold text-white hover:brightness-110 disabled:opacity-50"
                                    title="Activate"
                                >
                                    {activate.isPending ? <Loader2 size={16} className="animate-spin"/> :
                                        <Check size={16}/>}
                                    Activate
                                </button>
                            )}
                        </div>
                    </motion.div>

                    {/* Confirm dialog */}
                    <ConfirmDialog
                        open={confirmOpen}
                        onClose={() => setConfirmOpen(false)}
                        onConfirm={handleConfirmDelete}
                        loading={remove.isPending}
                        title="Delete promotion?"
                        text={
                            promo
                                ? `This promotion will be deleted and removed from the list. Description: “${(promo.description || '')
                                    .slice(0, 120)}${(promo.description || '').length > 120 ? '…' : ''}”.`
                                : ''
                        }
                        confirmLabel="Delete"
                        cancelLabel="Cancel"
                    />
                </motion.div>
            )}
        </AnimatePresence>
    );
}
