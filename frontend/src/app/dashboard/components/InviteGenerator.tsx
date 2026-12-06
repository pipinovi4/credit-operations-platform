'use client';

import {useEffect, useState, useCallback, useMemo} from 'react';
import {useMutation} from '@tanstack/react-query';
import {motion, AnimatePresence} from 'framer-motion';
import {Copy, Loader2} from 'lucide-react';
import DropdownSelect, {DropdownOption} from '@/components/ui/Select';
import {http} from '@/lib/http';

type InviteRole = string;

type InviteRoleOption<T extends InviteRole = InviteRole> = {
    value: T;
    label: string;
};

type InviteResponse = {
    raw?: string;
    token?: string;
    link?: string;
    url?: string;
};

type InviteGeneratorProps<T extends InviteRole = InviteRole> = {
    title?: string;
    statusIdleText?: string;
    statusLoadingText?: string;

    createInviteUrl: string;
    queryTag?: string;

    roles: InviteRoleOption<T>[];
    defaultRole?: T;

    defaultHours?: number;
    presets?: readonly {
        h: number;
        label: string;
    }[];

    registerPath?: string;
    buildRegisterUrl?: (raw: string) => string;

    buildPayload?: (params: {
        role: T;
        expires_at: string;
        hours: number;
    }) => Record<string, any>;

    className?: string;
};

const DEFAULT_PRESETS = [
    {h: 5, label: '5m'},
    {h: 10, label: '10m'},
    {h: 15, label: '15m'},
    {h: 30, label: '30m'},
    {h: 60, label: '60m'},
] as const;

function classNames(...cn: (string | false | null | undefined)[]) {
    return cn.filter(Boolean).join(' ');
}

function getInviteRaw(response: InviteResponse) {
    return response.raw ?? response.token ?? response.link ?? response.url ?? null;
}

export default function InviteGenerator<T extends InviteRole = InviteRole>({
    title = 'Invite generation',
    statusIdleText = 'Pending',
    statusLoadingText = 'Generating...',
    createInviteUrl,
    queryTag = 'create-invite',
    roles,
    defaultRole,
    defaultHours = 24,
    presets = DEFAULT_PRESETS,
    registerPath = '/auth/register',
    buildRegisterUrl,
    buildPayload,
    className = '',
}: InviteGeneratorProps<T>) {
    const firstRole = roles[0]?.value;
    const initialRole = defaultRole ?? firstRole;

    const [role, setRole] = useState<T>(initialRole);
    const [hours, setHours] = useState<number>(defaultHours);
    const [link, setLink] = useState<string | null>(null);
    const [error, setError] = useState<string | null>(null);
    const [copied, setCopied] = useState(false);

    const roleOptions = useMemo<DropdownOption<T>[]>(() => {
        return roles.map((item) => ({
            value: item.value,
            label: item.label,
        }));
    }, [roles]);

    const {mutate, isPending} = useMutation({
        mutationFn: ({role, hours}: { role: T; hours: number }) => {
            const expires_at = new Date(Date.now() + hours * 3_600_000).toISOString();

            const payload = buildPayload
                ? buildPayload({role, expires_at, hours})
                : {role, expires_at};

            return http<InviteResponse>(createInviteUrl, {
                method: 'POST',
                json: payload,
                tag: queryTag,
            });
        },
        onSuccess: (response) => {
            const raw = getInviteRaw(response);

            if (!raw) {
                setError('The server did not return an invite token');
                setLink(null);
                return;
            }

            const url = buildRegisterUrl
                ? buildRegisterUrl(raw)
                : `${window.location.origin}${registerPath}/${raw}`;

            setLink(url);
            setError(null);
        },
        onError: (e: any) => {
            setError(e?.message ?? 'Could not create the invite');
            setLink(null);
        },
    });

    const popCopyToast = () => {
        setCopied(true);
        setTimeout(() => setCopied(false), 1800);
    };

    const onSubmit = useCallback(
        (e?: React.FormEvent) => {
            e?.preventDefault();

            if (!role) {
                setError('No role selected');
                return;
            }

            mutate({role, hours});
        },
        [mutate, role, hours]
    );

    useEffect(() => {
        const handler = (e: KeyboardEvent) => {
            if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'enter') {
                onSubmit();
            }
        };

        window.addEventListener('keydown', handler);
        return () => window.removeEventListener('keydown', handler);
    }, [onSubmit]);

    return (
        <div
            className={classNames(
                'relative rounded-3xl p-[1px]',
                'bg-[conic-gradient(from_180deg_at_50%_50%,#ECE9FF,white,#DDE7FF,#ECE9FF)]',
                className
            )}
        >
            <div
                className="relative flex h-full min-h-[420px] flex-col overflow-hidden rounded-[calc(theme(borderRadius.3xl)-1px)] border border-transparent bg-white/90 p-6 shadow-xl backdrop-blur transition hover:border-[#E5E9F6] sm:min-h-[440px] lg:min-h-[460px]"
            >
                <div className="flex flex-col justify-between gap-2">
                    <h2 className="text-lg font-extrabold tracking-tight text-[#2B3674]">
                        {title}
                    </h2>

                    <motion.div
                        initial={false}
                        animate={{
                            opacity: isPending ? 1 : 0.6,
                            scale: isPending ? 1.02 : 1,
                        }}
                        className={classNames(
                            'inline-block w-fit self-start rounded-full px-3 py-1 text-[11px] font-medium',
                            isPending
                                ? 'bg-[#ECE9FF] text-[#7144ff]'
                                : 'bg-slate-100 text-slate-600'
                        )}
                    >
                        {isPending ? statusLoadingText : statusIdleText}
                    </motion.div>
                </div>

                <form onSubmit={onSubmit} className="mt-5 flex flex-1 flex-col gap-6">
                    <div className="flex flex-col gap-1 text-sm">
                        <span className="font-medium text-[#8F9BBA]">Role</span>

                        <DropdownSelect<T>
                            value={role}
                            onChange={(nextRole) => {
                                setRole(nextRole);
                                setLink(null);
                                setError(null);
                            }}
                            options={roleOptions}
                            disabled={isPending || roleOptions.length === 0}
                            buttonClassName="py-1.5 rounded-xl bg-white"
                            leftIcon={<span className="h-1.5 w-1.5 rounded-full bg-[#4318FF]"/>}
                        />
                    </div>

                    <div className="flex flex-col gap-1 text-sm">
                        <span className="font-medium text-[#8F9BBA]">Valid</span>

                        <div className="grid grid-cols-5 gap-2">
                            {presets.map((preset) => {
                                const active = hours === preset.h;

                                return (
                                    <button
                                        key={`${preset.h}-${preset.label}`}
                                        type="button"
                                        disabled={isPending}
                                        onClick={() => {
                                            setHours(preset.h);
                                            setLink(null);
                                            setError(null);
                                        }}
                                        className={classNames(
                                            'cursor-pointer rounded-lg border px-2.5 py-1 text-[13px] transition outline-none focus-visible:ring-2 focus-visible:ring-[#7144ff]/30',
                                            active
                                                ? 'border-transparent bg-[#ECE9FF] font-semibold text-[#7144ff] shadow-inner'
                                                : 'border-slate-300 bg-slate-50 hover:bg-slate-100 active:bg-slate-200'
                                        )}
                                        aria-pressed={active}
                                        title={`Create an invite for ${preset.label}`}
                                    >
                                        {preset.label}
                                    </button>
                                );
                            })}
                        </div>
                    </div>

                    <div className="min-h-[28px]">
                        <AnimatePresence>
                            {error && (
                                <motion.div
                                    key="err"
                                    initial={{opacity: 0, y: -6}}
                                    animate={{opacity: 1, y: 0}}
                                    exit={{opacity: 0, y: -6}}
                                    className="mt-2 rounded-md border border-red-300 bg-red-50 px-3 py-2 text-xs text-red-700"
                                    role="alert"
                                    aria-live="assertive"
                                >
                                    {error}
                                </motion.div>
                            )}
                        </AnimatePresence>

                        <AnimatePresence>
                            {link && (
                                <motion.div
                                    key="link"
                                    initial={{opacity: 0, y: -6}}
                                    animate={{opacity: 1, y: 0}}
                                    exit={{opacity: 0, y: -6}}
                                    className="flex items-start gap-2 rounded-md border border-emerald-300 bg-emerald-50 px-3 py-2 text-[11px] leading-5 text-emerald-800"
                                    role="status"
                                    aria-live="polite"
                                >
                                    <span className="break-all font-mono">{link}</span>

                                    <button
                                        type="button"
                                        onClick={() =>
                                            navigator.clipboard
                                                .writeText(link)
                                                .then(popCopyToast)
                                                .catch(() => null)
                                        }
                                        className="shrink-0 cursor-pointer rounded p-1 text-emerald-700 hover:bg-white/50 hover:text-emerald-900"
                                        title="Copy"
                                        aria-label="Copy invite link"
                                    >
                                        <Copy size={14}/>
                                    </button>
                                </motion.div>
                            )}
                        </AnimatePresence>
                    </div>

                    <motion.button
                        type="submit"
                        disabled={isPending || roleOptions.length === 0}
                        whileTap={{scale: isPending ? 1 : 0.98}}
                        className={classNames(
                            'mt-auto inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[#7144ff] py-3 text-sm font-semibold text-white transition',
                            'cursor-pointer hover:brightness-110 disabled:cursor-not-allowed disabled:opacity-60',
                            'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#7144ff]/40'
                        )}
                        title="Generate link (Ctrl/Cmd+Enter)"
                    >
                        {isPending && <Loader2 size={16} className="animate-spin"/>}
                        {isPending ? 'Generating…' : 'Generate link'}
                    </motion.button>
                </form>

                <AnimatePresence>
                    {copied && (
                        <motion.div
                            key="copied"
                            initial={{opacity: 0, y: -8}}
                            animate={{opacity: 1, y: 0}}
                            exit={{opacity: 0, y: -8}}
                            transition={{duration: 0.18}}
                            className="fixed right-4 top-4 z-[120] rounded-md bg-[#4318FF] px-4 py-2 text-xs font-medium text-white shadow-lg"
                            role="status"
                            aria-live="polite"
                        >
                            Link copied to clipboard
                        </motion.div>
                    )}
                </AnimatePresence>
            </div>
        </div>
    );
}