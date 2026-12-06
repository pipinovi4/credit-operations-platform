'use client';

import React, { useEffect, useMemo, useState } from 'react';
import RegisterStepCard from '../StepCard';
import SearchInput from '@/components/ui/SearchInput';

export type EmailStepConfig = {
    icon?: React.ReactNode;
    title: string;
    description: string;

    emailLabel?: string;
    emailPlaceholder?: string;
    emailHelperText?: string;

    confirmEmailEnabled?: boolean;
    confirmEmailLabel?: string;
    confirmEmailPlaceholder?: string;
    confirmEmailHelperText?: string;
    confirmEmailDisablePaste?: boolean;

    submitText?: string;
    loadingText?: string;

    bottomHint?: string;
};

type Props = {
    email: string;
    loading: boolean;
    error: string | null;
    config: EmailStepConfig;
    onSubmit: (email: string) => void;
};

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export default function EmailStep({
    email,
    loading,
    error,
    config,
    onSubmit,
}: Props) {
    const [value, setValue] = useState(email);
    const [confirmValue, setConfirmValue] = useState(email);

    useEffect(() => {
        setValue(email);
        setConfirmValue(email);
    }, [email]);

    const trimmedEmail = value.trim();
    const trimmedConfirmEmail = confirmValue.trim();

    const confirmEmailEnabled = config.confirmEmailEnabled ?? false;

    const isValidEmail = useMemo(() => {
        return EMAIL_REGEX.test(trimmedEmail);
    }, [trimmedEmail]);

    const isValidConfirmEmail = useMemo(() => {
        if (!confirmEmailEnabled) return true;
        return EMAIL_REGEX.test(trimmedConfirmEmail);
    }, [trimmedConfirmEmail, confirmEmailEnabled]);

    const emailsMatch = useMemo(() => {
        if (!confirmEmailEnabled) return true;
        if (!trimmedEmail || !trimmedConfirmEmail) return false;
        return trimmedEmail.toLowerCase() === trimmedConfirmEmail.toLowerCase();
    }, [trimmedEmail, trimmedConfirmEmail, confirmEmailEnabled]);

    const localError = useMemo(() => {
        if (!trimmedEmail) return null;
        if (!isValidEmail) return 'Enter a valid email.';

        if (confirmEmailEnabled) {
            if (!trimmedConfirmEmail) return null;
            if (!isValidConfirmEmail) return 'Confirm the email correctly.';
            if (!emailsMatch) return 'Email addresses do not match.';
        }

        return null;
    }, [
        trimmedEmail,
        trimmedConfirmEmail,
        isValidEmail,
        isValidConfirmEmail,
        emailsMatch,
        confirmEmailEnabled,
    ]);

    const isSubmitDisabled =
        loading ||
        !trimmedEmail ||
        !isValidEmail ||
        (confirmEmailEnabled &&
            (!trimmedConfirmEmail || !isValidConfirmEmail || !emailsMatch));

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (isSubmitDisabled) return;
        onSubmit(trimmedEmail);
    };

    return (
        <div className="min-h-0 flex-1 overflow-y-auto">
            <RegisterStepCard>
                <div className="mb-5">
                    <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F4F7FE] text-xl text-[#6C63FF] shadow-inner">
                        {config.icon ?? '@'}
                    </div>

                    <h1 className="mt-4 text-[28px] font-bold leading-tight tracking-tight text-[#2B3674]">
                        {config.title}
                    </h1>

                    <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                        {config.description}
                    </p>
                </div>

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="mb-3 block text-sm font-semibold text-[#2B3674]">
                            {config.emailLabel ?? 'Email'}
                        </label>

                        <SearchInput
                            value={value}
                            onChange={setValue}
                            placeholder={config.emailPlaceholder ?? 'you@example.com'}
                            ariaLabel={config.emailLabel ?? 'Email'}
                            type="email"
                            disabled={loading}
                            showIcon={false}
                            className={
                                error || localError
                                    ? 'border-red-300 focus-within:border-red-400 focus-within:shadow-[0_0_0_4px_rgba(239,68,68,0.12)]'
                                    : undefined
                            }
                            inputClassName="text-sm text-[#2B3674]"
                        />

                        {config.emailHelperText && (
                            <p className="mt-3 text-xs leading-5 text-[#A3AED0]">
                                {config.emailHelperText}
                            </p>
                        )}
                    </div>

                    {confirmEmailEnabled && (
                        <div>
                            <label className="mb-3 block text-sm font-semibold text-[#2B3674]">
                                {config.confirmEmailLabel ?? 'Confirm email'}
                            </label>

                            <SearchInput
                                value={confirmValue}
                                onChange={setConfirmValue}
                                placeholder={config.confirmEmailPlaceholder ?? 'Repeat the email'}
                                ariaLabel={
                                    config.confirmEmailLabel ?? 'Email verification'
                                }
                                type="email"
                                disabled={loading}
                                showIcon={false}
                                className={
                                    error || localError
                                        ? 'border-red-300 focus-within:border-red-400 focus-within:shadow-[0_0_0_4px_rgba(239,68,68,0.12)]'
                                        : undefined
                                }
                                inputClassName="text-sm text-[#2B3674]"
                            />

                            {config.confirmEmailHelperText && (
                                <p className="mt-3 text-xs leading-5 text-[#A3AED0]">
                                    {config.confirmEmailHelperText}
                                </p>
                            )}
                        </div>
                    )}

                    {(localError || error) && (
                        <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
                            {localError || error}
                        </div>
                    )}

                    <button
                        type="submit"
                        disabled={isSubmitDisabled}
                        className="flex h-12 w-full items-center justify-center rounded-2xl bg-gradient-to-r from-[#6C63FF] to-[#8B5CF6] px-4 text-sm font-semibold text-white shadow-[0_10px_25px_rgba(108,99,255,0.28)] transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
                    >
                        {loading
                            ? config.loadingText ?? 'Sending...'
                            : config.submitText ?? 'Continue'}
                    </button>
                </form>

                {config.bottomHint && (
                    <div className="mt-5 rounded-2xl bg-[#F8FAFF] px-4 py-3 text-xs leading-5 text-[#8F9BBA]">
                        {config.bottomHint}
                    </div>
                )}
            </RegisterStepCard>
        </div>
    );
}