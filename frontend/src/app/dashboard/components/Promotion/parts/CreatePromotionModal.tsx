'use client';

import React, {useEffect, useState} from 'react';
import {AnimatePresence, motion} from 'framer-motion';
import {Loader2, X} from 'lucide-react';
import {useMutation, useQueryClient} from '@tanstack/react-query';

import DropdownSelect from '@/components/ui/Select';
import {PromotionType} from '@/app/dashboard/components/Promotion/configs/types';
import {TYPE_OPTIONS} from '@/app/dashboard/components/Promotion/configs/config';
import {toErrorMessage, normalizeType} from '@/app/dashboard/components/Promotion/configs/utils';
import {http} from '@/lib/http';

type CreatePromotionPayload = {
    promotion_type: PromotionType;
    description: string;
    is_active: boolean;
};

type Props = {
    open: boolean;
    createUrl: string;
    queryKeyPrefix?: string;
    mutationTag?: string;
    onClose: () => void;
    onCreated?: () => void;
    buildPayload?: (payload: CreatePromotionPayload) => Record<string, any>;
};

export default function CreatePromotionModal({
    open,
    createUrl,
    queryKeyPrefix = 'promotions',
    mutationTag = 'promotions.create',
    onClose,
    onCreated,
    buildPayload,
}: Props) {
    const qc = useQueryClient();

    const [type, setType] = useState<PromotionType>('ALPHA');
    const [desc, setDesc] = useState('');
    const [active, setActive] = useState(true);
    const [err, setErr] = useState<string | null>(null);

    useEffect(() => {
        if (!open) {
            setType('ALPHA');
            setDesc('');
            setActive(true);
            setErr(null);
        }
    }, [open]);

    const {mutate, isPending} = useMutation({
        mutationFn: async () => {
            const basePayload: CreatePromotionPayload = {
                promotion_type: type,
                description: desc.trim(),
                is_active: active,
            };

            const payload = buildPayload ? buildPayload(basePayload) : basePayload;

            return http(createUrl, {
                method: 'POST',
                json: payload,
                tag: mutationTag,
            });
        },
        onSuccess: async () => {
            await qc.invalidateQueries({queryKey: [queryKeyPrefix]});
            onCreated?.();
            onClose();
        },
        onError: (e: any) => {
            setErr(toErrorMessage(e));
        },
    });

    return (
        <AnimatePresence>
            {open && (
                <motion.div
                    key="overlay-create"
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
                        key="dialog-create"
                        initial={{scale: 0.94, opacity: 0}}
                        animate={{scale: 1, opacity: 1}}
                        exit={{scale: 0.94, opacity: 0}}
                        transition={{duration: 0.2}}
                        onClick={(e) => e.stopPropagation()}
                        className="w-[min(680px,92vw)] rounded-3xl border border-slate-200 bg-white p-5 shadow-2xl"
                    >
                        <div className="mb-4 flex items-center justify-between">
                            <h3 className="text-xl font-extrabold text-[#2B3674]">
                                Create promotion
                            </h3>

                            <button
                                type="button"
                                onClick={onClose}
                                className="cursor-pointer rounded-full p-1 text-slate-500 hover:bg-slate-100"
                                title="Close"
                            >
                                <X size={18}/>
                            </button>
                        </div>

                        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                            <div className="w-full">
                                <div className="mb-1 text-xs font-medium text-[#8F9BBA]">
                                    Promotion type
                                </div>

                                <DropdownSelect<PromotionType>
                                    value={type}
                                    onChange={(v) => {
                                        try {
                                            setType(normalizeType(v));
                                            setErr(null);
                                        } catch (e) {
                                            setErr(toErrorMessage(e));
                                        }
                                    }}
                                    options={TYPE_OPTIONS}
                                    buttonClassName="py-2 rounded-xl"
                                />
                            </div>

                            <div>
                                <div className="mb-1 text-xs font-medium text-[#8F9BBA]">
                                    Status
                                </div>

                                <button
                                    type="button"
                                    onClick={() => setActive((s) => !s)}
                                    className={[
                                        'inline-flex cursor-pointer items-center gap-2 rounded-xl border px-3 py-2 text-sm',
                                        active
                                            ? 'border-transparent bg-emerald-50 text-emerald-700'
                                            : 'border-slate-300 bg-slate-50 text-slate-600 hover:bg-slate-100',
                                    ].join(' ')}
                                    title={active ? 'Deactivate' : 'Activate'}
                                >
                                    <span
                                        className={[
                                            'h-2.5 w-2.5 rounded-full',
                                            active ? 'bg-emerald-500' : 'bg-slate-400',
                                        ].join(' ')}
                                    />

                                    {active ? 'Active' : 'Inactive'}
                                </button>
                            </div>

                            <div className="sm:col-span-2">
                                <div className="mb-1 text-xs font-medium text-[#8F9BBA]">
                                    Description
                                </div>

                                <textarea
                                    value={desc}
                                    onChange={(e) => setDesc(e.target.value)}
                                    rows={5}
                                    maxLength={4000}
                                    placeholder="Briefly describe the promotion terms…"
                                    className="w-full resize-y rounded-xl border border-slate-300 bg-slate-50 px-3 py-2 text-sm focus:border-[#7144ff] focus:outline-none"
                                />
                            </div>
                        </div>

                        <div className="mt-4 min-h-[28px] text-sm">
                            {err && (
                                <div
                                    className="rounded-md border border-red-300 bg-red-50 px-3 py-2 text-red-700"
                                    role="alert"
                                >
                                    {err}
                                </div>
                            )}
                        </div>

                        <div className="mt-3 flex justify-end gap-2">
                            <button
                                type="button"
                                onClick={onClose}
                                disabled={isPending}
                                className="cursor-pointer rounded-xl border border-slate-300 bg-white px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
                                title="Cancel"
                            >
                                Cancel
                            </button>

                            <button
                                type="button"
                                onClick={() => mutate()}
                                disabled={isPending || !desc.trim()}
                                className="inline-flex cursor-pointer items-center gap-2 rounded-xl bg-[#7144ff] px-4 py-2 text-sm font-semibold text-white hover:brightness-110 disabled:opacity-50"
                                title="Create promotion"
                            >
                                {isPending && <Loader2 size={16} className="animate-spin"/>}
                                Create
                            </button>
                        </div>
                    </motion.div>
                </motion.div>
            )}
        </AnimatePresence>
    );
}