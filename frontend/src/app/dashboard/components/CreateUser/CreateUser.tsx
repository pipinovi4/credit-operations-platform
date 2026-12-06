// =============================================
// File: components/CreateUser/CreateUser.tsx
// =============================================
'use client';

import {useEffect, useRef, useState} from 'react';
import {UserPlus, ChevronDown} from 'lucide-react';
import {motion, AnimatePresence} from 'framer-motion';
import FullscreenModal from '@/components/ui/FullScreenModal';
import RegistrationCard, {RegistrationField} from './parts/RegistrationCard';
import DropdownSelect, {DropdownOption} from '@/components/ui/Select';

// ---------- helpers ----------
const cx2 = (...c: (string | false | null | undefined)[]) => c.filter(Boolean).join(' ');

// ---------- roles ----------
const ROLES = ['WORKER', 'BROKER', 'APPLICATIONS', 'ADMIN'] as const;
export type Role = (typeof ROLES)[number];
const ROLE_LABEL: Record<Role, string> = {
    ADMIN: 'Admin',
    WORKER: 'Worker',
    BROKER: 'Broker',
    APPLICATIONS: 'Client',
};

const ROLE_OPTIONS: DropdownOption<Role>[] = [
    {value: 'WORKER', label: ROLE_LABEL.WORKER},
    {value: 'BROKER', label: ROLE_LABEL.BROKER},
    {value: 'APPLICATIONS', label: ROLE_LABEL.APPLICATIONS},
    {value: 'ADMIN', label: ROLE_LABEL.ADMIN},
];

// simple POST helper
async function postJson(url: string, body: unknown) {
    const res = await fetch(url, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        credentials: 'include',
        body: JSON.stringify(body),
    });
    if (!res.ok) {
        let msg = `HTTP ${res.status}`;
        try {
            msg = (await res.json())?.detail ?? msg;
        } catch {
        }
        throw new Error(msg);
    }
}

/* ---------- Main CreateUser component ---------- */
export interface CreateUserProps {
    defaultRole?: Role;
    fieldsList?: RegistrationField[][]; // [worker, broker, application, admin]
    registrationUrls?: string[]; // same order as above
    onSubmit?: (p: { url: string; role: Role; values: Record<string, unknown> }) => Promise<void> | void;
}

const EMPTY_F: RegistrationField[][] = [[], [], [], []];
const EMPTY_U = ['/worker', '/broker', '/application', '/admin'];

export default function CreateUser({fieldsList, registrationUrls, onSubmit}: CreateUserProps) {
    const [step, setStep] = useState<'pick' | 'form'>('pick');
    const [role, setRole] = useState<Role>("WORKER");
    const [error, setError] = useState<string | null>(null);

    const FIELDS = fieldsList?.length === 4 ? fieldsList : EMPTY_F;
    const URLS = registrationUrls?.length === 4 ? registrationUrls : EMPTY_U;

    const activeFields = FIELDS[ROLES.indexOf(role)];
    const activeUrl = URLS[ROLES.indexOf(role)];

    const handleSubmit = async (raw: Record<string, unknown>) => {
        setError(null);

        const values = activeFields.reduce<Record<string, unknown>>((acc, f) => {
            const v0 = (raw as any)[f.name];
            if (v0 === undefined || v0 === '') return acc;
            let v: unknown = v0;
            if (f.type === 'array') v = String(v0).split(',').map((s) => s.trim()).filter(Boolean);
            else if (f.type === 'int') {
                const n = Number(v0);
                if (!Number.isNaN(n)) v = n;
            }
            acc[f.name] = v;
            return acc;
        }, {});

        try {
            if (onSubmit) await onSubmit({url: activeUrl, role, values});
            else await postJson(activeUrl, values);
        } catch (e) {
            setError((e as Error).message);
            throw e; // so RegistrationCard can display the error
        }
    };

    return (
        <section
        >
            {/* decorative glows */}
            <div
                className="pointer-events-none absolute -top-24 -left-20 h-72 w-72 rounded-full blur-2xl opacity-40 bg-[radial-gradient(circle_at_center,rgba(113,68,255,0.18),rgba(255,255,255,0))]"/>
            <div
                className="pointer-events-none absolute -bottom-28 -right-24 h-80 w-80 rounded-full blur-2xl opacity-40 bg-[radial-gradient(circle_at_center,rgba(27,37,89,0.14),rgba(255,255,255,0))]"/>

            <div
                className="relative flex min-h-[420px] sm:min-h-[440px] lg:min-h-[460px] flex-col rounded-[calc(theme(borderRadius.3xl)-1px)] bg-white/90 p-6 shadow-xl backdrop-blur border border-transparent hover:border-[#E5E9F6] overflow-hidden">
                {/* Header */}
                <header className="flex flex-col justify-between gap-2">
                    <h2 className="text-lg font-extrabold text-[#2B3674] tracking-tight">Create user</h2>
                    <motion.span
                        initial={false}
                        animate={{opacity: step === 'form' ? 1 : 0.65}}
                        className="inline-block w-fit self-start rounded-full px-3 py-1 text-[11px] font-medium bg-slate-100 text-slate-600"
                    >
                        {step === 'form' ? 'Complete the form' : 'Role selection'}
                    </motion.span>
                </header>

                {/* Content */}
                <div className="mt-4 flex flex-1 flex-col gap-6 md:max-w-md md:self-center w-full">
                    {/* Icon */}
                    <div className="flex items-center justify-center pt-2">
                        <UserPlus className="h-14 w-14 text-primary"/>
                    </div>

                    {/* Role on top */}
                    <div className="flex flex-col gap-1 text-sm">
                        <span className="font-medium text-[#8F9BBA]">Role</span>
                        <DropdownSelect<Role>
                            value={role}
                            onChange={setRole}
                            options={ROLE_OPTIONS}
                            buttonClassName="px-3 py-2 rounded-xl"
                            leftIcon={<span className="h-1.5 w-1.5 rounded-full bg-[#4318FF]"/>}
                        />
                    </div>

                    {/* CTA at the bottom */}
                    {step === 'pick' && (
                        <button
                            type="button"
                            onClick={() => setStep('form')}
                            className="mt-auto cursor-pointer w-full rounded-xl bg-[#7144ff] py-3 text-sm font-semibold text-white hover:brightness-110 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#7144ff]/40"
                        >
                            Continue to creation {ROLE_LABEL[role]}
                        </button>
                    )}
                </div>

                {/* Modal */}
                <FullscreenModal modalOpen={step === 'form'} toggleModal={() => setStep('pick')}>
                    <RegistrationCard
                        title={`New ${ROLE_LABEL[role]}`}
                        fields={activeFields}
                        onClose={() => setStep('pick')}
                        onSubmit={handleSubmit}
                        error={error}
                    />
                </FullscreenModal>
            </div>
        </section>
    );
}
