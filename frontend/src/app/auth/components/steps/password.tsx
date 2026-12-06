'use client';

import React, { useMemo, useState } from 'react';
import RegisterStepCard from '../StepCard';
import SearchInput from '@/components/ui/SearchInput';

export type PasswordStepConfig = {
    icon?: React.ReactNode;

    title: string;
    description: string;

    passwordLabel?: string;
    passwordPlaceholder?: string;
    passwordHelperText?: string;

    confirmPasswordEnabled?: boolean;
    confirmPasswordLabel?: string;
    confirmPasswordPlaceholder?: string;
    confirmPasswordMismatchText?: string;

    backText?: string;
    submitText?: string;
    loadingText?: string;

    bottomHint?: string;
};

type Props = {
    loading: boolean;
    error: string | null;
    config: PasswordStepConfig;
    onBack: () => void;
    onSubmit: (password: string, confirmPassword: string) => void;
};

export default function PasswordStep({
    loading,
    error,
    config,
    onBack,
    onSubmit,
}: Props) {
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');

    const confirmPasswordEnabled = config.confirmPasswordEnabled ?? true;

    const isFilled = useMemo(() => {
        if (confirmPasswordEnabled) {
            return password.trim().length > 0 && confirmPassword.trim().length > 0;
        }

        return password.trim().length > 0;
    }, [password, confirmPassword, confirmPasswordEnabled]);

    const passwordsMatch = useMemo(() => {
        if (!confirmPasswordEnabled) return true;
        return confirmPassword.length > 0 && password === confirmPassword;
    }, [password, confirmPassword, confirmPasswordEnabled]);

    const localError = useMemo(() => {
        if (!confirmPasswordEnabled) return null;
        if (!confirmPassword) return null;
        if (!passwordsMatch) {
            return config.confirmPasswordMismatchText ?? 'Passwords do not match yet.';
        }
        return null;
    }, [confirmPasswordEnabled, confirmPassword, passwordsMatch, config.confirmPasswordMismatchText]);

    const isSubmitDisabled =
        loading ||
        !isFilled ||
        (confirmPasswordEnabled && !passwordsMatch);

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (isSubmitDisabled) return;

        onSubmit(password, confirmPasswordEnabled ? confirmPassword : password);
    };

    return (
        <>
            <button
                type="button"
                onClick={onBack}
                className="mb-5 inline-flex items-center gap-2 self-start text-sm font-medium text-[#707EAE] transition hover:text-[#2B3674]"
            >
                <span className="text-base">←</span>
                {config.backText ?? 'Back'}
            </button>

            <div className="min-h-0 flex-1 overflow-y-auto">
                <RegisterStepCard>
                    <div className="mb-5">
                        <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F4F7FE] text-xl text-[#6C63FF] shadow-inner">
                            {config.icon ?? '🔒'}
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
                                {config.passwordLabel ?? 'Password'}
                            </label>

                            <SearchInput
                                value={password}
                                onChange={setPassword}
                                placeholder={config.passwordPlaceholder ?? 'Enter your password'}
                                ariaLabel={config.passwordLabel ?? 'Password'}
                                type="password"
                                disabled={loading}
                                showIcon={false}
                                className={
                                    error
                                        ? 'border-red-300 focus-within:border-red-400 focus-within:shadow-[0_0_0_4px_rgba(239,68,68,0.12)]'
                                        : 'h-12'
                                }
                                inputClassName="text-sm"
                            />

                            {config.passwordHelperText && (
                                <p className="mt-3 text-xs leading-5 text-[#A3AED0]">
                                    {config.passwordHelperText}
                                </p>
                            )}
                        </div>

                        {confirmPasswordEnabled && (
                            <div>
                                <label className="mb-3 block text-sm font-semibold text-[#2B3674]">
                                    {config.confirmPasswordLabel ?? 'Confirm password'}
                                </label>

                                <SearchInput
                                    value={confirmPassword}
                                    onChange={setConfirmPassword}
                                    placeholder={
                                        config.confirmPasswordPlaceholder ?? 'Repeat the password'
                                    }
                                    ariaLabel={
                                        config.confirmPasswordLabel ?? 'Password confirmation'
                                    }
                                    type="password"
                                    disabled={loading}
                                    showIcon={false}
                                    className={
                                        error || localError
                                            ? 'border-red-300 focus-within:border-red-400 focus-within:shadow-[0_0_0_4px_rgba(239,68,68,0.12)] h-12'
                                            : 'h-12'
                                    }
                                    inputClassName="text-sm"
                                />

                                {localError && (
                                    <p className="mt-3 text-xs leading-5 text-red-500">
                                        {localError}
                                    </p>
                                )}
                            </div>
                        )}

                        {error && (
                            <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
                                {error}
                            </div>
                        )}

                        <div className="flex items-center justify-between gap-3 pt-2">
                            <button
                                type="button"
                                onClick={onBack}
                                disabled={loading}
                                className="flex h-12 items-center justify-center rounded-2xl bg-[#F4F7FE] px-5 text-sm font-semibold text-[#2B3674] transition hover:bg-[#E9EEF9] disabled:cursor-not-allowed disabled:opacity-50"
                            >
                                {config.backText ?? 'Back'}
                            </button>

                            <button
                                type="submit"
                                disabled={isSubmitDisabled}
                                className="flex h-12 items-center justify-center rounded-2xl bg-gradient-to-r from-[#6C63FF] to-[#8B5CF6] px-6 text-sm font-semibold text-white shadow-[0_10px_25px_rgba(108,99,255,0.28)] transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
                            >
                                {loading
                                    ? config.loadingText ?? 'Saving...'
                                    : config.submitText ?? 'Continue'}
                            </button>
                        </div>
                    </form>

                    {config.bottomHint && (
                        <div className="mt-5 rounded-2xl bg-[#F8FAFF] px-4 py-3 text-xs leading-5 text-[#8F9BBA]">
                            {config.bottomHint}
                        </div>
                    )}
                </RegisterStepCard>
            </div>
        </>
    );
}