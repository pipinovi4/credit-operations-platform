'use client';

import React, { useEffect, useMemo, useRef, useState } from 'react';
import RegisterStepCard from '../StepCard';

export type CodeStepConfig = {
    icon?: React.ReactNode;

    title: string;
    description?: string;

    codeLabel?: string;
    codeHelperText?: string;

    submitText?: string;
    loadingText?: string;

    resendPromptText?: string;
    resendButtonText?: string;
    resendCountdownText?: (seconds: number) => string;

    bottomHint?: string;
    backText?: string;

    codeLength?: number;
    resendSeconds?: number;
};

type Props = {
    email: string;
    loading: boolean;
    error: string | null;
    config: CodeStepConfig;
    onSubmit: (code: string) => void;
    onResend: () => void;
    onBack: () => void;
};

export default function CodeStep({
    email,
    loading,
    error,
    config,
    onSubmit,
    onResend,
    onBack,
}: Props) {
    const codeLength = config.codeLength ?? 6;
    const resendSeconds = config.resendSeconds ?? 30;

    const [digits, setDigits] = useState<string[]>(Array(codeLength).fill(''));
    const [resendTimer, setResendTimer] = useState(resendSeconds);
    const inputsRef = useRef<Array<HTMLInputElement | null>>([]);

    useEffect(() => {
        setDigits(Array(codeLength).fill(''));
        inputsRef.current = [];
    }, [codeLength]);

    useEffect(() => {
        setResendTimer(resendSeconds);
    }, [resendSeconds, email]);

    useEffect(() => {
        if (resendTimer <= 0) return;

        const timer = setInterval(() => {
            setResendTimer((prev) => (prev > 0 ? prev - 1 : 0));
        }, 1000);

        return () => clearInterval(timer);
    }, [resendTimer]);

    const code = useMemo(() => digits.join(''), [digits]);
    const isComplete = code.length === codeLength && digits.every(Boolean);

    const maskedEmail = useMemo(() => {
        const [name, domain] = email.split('@');
        if (!name || !domain) return email;

        if (name.length <= 2) return `${name[0] ?? ''}***@${domain}`;
        return `${name.slice(0, 2)}***${name.slice(-1)}@${domain}`;
    }, [email]);

    const resolvedDescription = useMemo(() => {
        if (config.description) return config.description;
        return `We sent a verification code to ${maskedEmail}`;
    }, [config.description, maskedEmail]);

    const focusInput = (index: number) => {
        const target = inputsRef.current[index];
        if (target) target.focus();
    };

    const handleChange = (index: number, value: string) => {
        const clean = value.replace(/\D/g, '').slice(-1);

        setDigits((prev) => {
            const next = [...prev];
            next[index] = clean;
            return next;
        });

        if (clean && index < codeLength - 1) {
            focusInput(index + 1);
        }
    };

    const handleKeyDown = (
        index: number,
        e: React.KeyboardEvent<HTMLInputElement>
    ) => {
        if (e.key === 'Backspace') {
            if (digits[index]) {
                setDigits((prev) => {
                    const next = [...prev];
                    next[index] = '';
                    return next;
                });
                return;
            }

            if (index > 0) {
                setDigits((prev) => {
                    const next = [...prev];
                    next[index - 1] = '';
                    return next;
                });
                focusInput(index - 1);
            }
        }

        if (e.key === 'ArrowLeft' && index > 0) {
            focusInput(index - 1);
        }

        if (e.key === 'ArrowRight' && index < codeLength - 1) {
            focusInput(index + 1);
        }

        if (e.key === 'Enter' && isComplete && !loading) {
            onSubmit(code);
        }
    };

    const handlePaste = (e: React.ClipboardEvent<HTMLInputElement>) => {
        e.preventDefault();

        const pasted = e.clipboardData
            .getData('text')
            .replace(/\D/g, '')
            .slice(0, codeLength);

        if (!pasted) return;

        const next = Array(codeLength).fill('');
        pasted.split('').forEach((char, index) => {
            next[index] = char;
        });

        setDigits(next);

        const nextFocusIndex =
            pasted.length >= codeLength ? codeLength - 1 : pasted.length;

        focusInput(nextFocusIndex);
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        if (!isComplete || loading) return;
        onSubmit(code);
    };

    const handleResend = () => {
        if (resendTimer > 0 || loading) return;
        onResend();
        setDigits(Array(codeLength).fill(''));
        setResendTimer(resendSeconds);
        focusInput(0);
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
                    <div className="mb-6">
                        <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F4F7FE] text-xl text-[#6C63FF] shadow-inner">
                            {config.icon ?? '✉️'}
                        </div>

                        <h1 className="mt-4 text-[28px] font-bold leading-tight tracking-tight text-[#2B3674]">
                            {config.title}
                        </h1>

                        <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                            {config.description ? (
                                config.description
                            ) : (
                                <>
                                    We sent a verification code to{' '}
                                    <span className="font-semibold text-[#2B3674]">
                                        {maskedEmail}
                                    </span>
                                </>
                            )}
                        </p>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-5">
                        <div>
                            <label className="mb-3 block text-sm font-semibold text-[#2B3674]">
                                {config.codeLabel ?? 'Verification code'}
                            </label>

                            <div className="flex items-center justify-between gap-2 sm:gap-3">
                                {digits.map((digit, index) => (
                                    <input
                                        key={index}
                                        ref={(el) => {
                                            inputsRef.current[index] = el;
                                        }}
                                        type="text"
                                        inputMode="numeric"
                                        autoComplete={index === 0 ? 'one-time-code' : 'off'}
                                        maxLength={1}
                                        value={digit}
                                        onChange={(e) =>
                                            handleChange(index, e.target.value)
                                        }
                                        onKeyDown={(e) => handleKeyDown(index, e)}
                                        onPaste={handlePaste}
                                        className={[
                                            'h-14 w-11 rounded-2xl border bg-[#F9FBFF] text-center text-xl font-bold text-[#2B3674] outline-none transition sm:h-16 sm:w-12',
                                            error
                                                ? 'border-red-300 focus:border-red-400'
                                                : 'border-[#E0E5F2] focus:border-[#6C63FF] focus:bg-white focus:shadow-[0_0_0_4px_rgba(108,99,255,0.12)]',
                                        ].join(' ')}
                                    />
                                ))}
                            </div>

                            {config.codeHelperText && (
                                <p className="mt-3 text-xs leading-5 text-[#A3AED0]">
                                    {config.codeHelperText}
                                </p>
                            )}
                        </div>

                        {error && (
                            <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
                                {error}
                            </div>
                        )}

                        <button
                            type="submit"
                            disabled={!isComplete || loading}
                            className="flex h-12 w-full items-center justify-center rounded-2xl bg-gradient-to-r from-[#6C63FF] to-[#8B5CF6] px-4 text-sm font-semibold text-white shadow-[0_10px_25px_rgba(108,99,255,0.28)] transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            {loading
                                ? config.loadingText ?? 'Verifying code...'
                                : config.submitText ?? 'Continue'}
                        </button>
                    </form>

                    <div className="mt-6 space-y-3 border-t border-[#EEF2FA] pt-5">
                        <div className="flex items-center justify-between gap-3 text-sm">
                            <span className="text-[#707EAE]">
                                {config.resendPromptText ?? 'Didn’t receive a code?'}
                            </span>

                            <button
                                type="button"
                                onClick={handleResend}
                                disabled={resendTimer > 0 || loading}
                                className="font-semibold text-[#6C63FF] transition hover:text-[#5A52E8] disabled:cursor-not-allowed disabled:text-[#A3AED0]"
                            >
                                {resendTimer > 0
                                    ? config.resendCountdownText?.(resendTimer) ??
                                      `Resend in ${resendTimer}s`
                                    : config.resendButtonText ?? 'Send code again'}
                            </button>
                        </div>

                        {config.bottomHint && (
                            <div className="rounded-2xl bg-[#F8FAFF] px-4 py-3 text-xs leading-5 text-[#8F9BBA]">
                                {config.bottomHint}
                            </div>
                        )}
                    </div>
                </RegisterStepCard>
            </div>
        </>
    );
}