'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { http, HttpError } from '@/lib/http';

import AuthShell from '@/app/auth/components/AuthShell';
import AnimatedStep from '@/app/auth/components/AnimatedStep';
import EmailStep from '@/app/auth/components/steps/email';
import CodeStep from '@/app/auth/components/steps/code';

import { ChangeEmailStep } from '@/app/auth/change-email/type';
import {
    CHANGE_EMAIL_STEP_META,
    changeEmailEmailStepConfig,
    changeEmailCodeStepConfig,
    changeEmailConfirmStepConfig,
} from '@/app/auth/change-email/config';

export default function ChangeEmailFlow() {
    const router = useRouter();

    const [step, setStep] = useState<ChangeEmailStep>('email');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState(false);

    const [email, setEmail] = useState('');

    const sendCode = async (nextEmail: string) => {
        setLoading(true);
        setError(null);

        try {
            await http('/api/auth/change_email/verification/send-code', {
                method: 'POST',
                json: { email: nextEmail },
                tag: 'auth.change_email.send-code',
            });

            setEmail(nextEmail);
            setStep('code');
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Could not send the code.');
        } finally {
            setLoading(false);
        }
    };

    const verifyCode = async (nextCode: string) => {
        setLoading(true);
        setError(null);

        try {
            await http('/api/auth/change_email/verification/verify-code', {
                method: 'POST',
                json: { email, code: nextCode },
                tag: 'auth.change_email.verify-code',
            });

            setStep('confirm_email');
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Invalid or expired code.');
        } finally {
            setLoading(false);
        }
    };

    const resendCode = async () => {
        if (!email) {
            setError('Enter the new email first.');
            setStep('email');
            return;
        }

        await sendCode(email);
    };

    const confirmEmail = async (nextEmail: string) => {
        const normalizedCurrent = email.trim().toLowerCase();
        const normalizedNext = nextEmail.trim().toLowerCase();

        if (!normalizedNext) {
            setError('Enter your email.');
            return;
        }

        if (normalizedCurrent !== normalizedNext) {
            setError('The email does not match the previously verified address.');
            return;
        }

        setLoading(true);
        setError(null);

        try {
            await http('/api/auth/change_email/confirm', {
                method: 'POST',
                json: {},
                tag: 'auth.change_email.confirm',
            });

            setSuccess(true);

            setTimeout(() => {
                router.replace('/dashboard');
            }, 1100);
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Could not update the email.');
        } finally {
            setLoading(false);
        }
    };

    const meta = CHANGE_EMAIL_STEP_META[step];

    let content: React.ReactNode = null;

    if (step === 'email') {
        content = (
            <EmailStep
                config={changeEmailEmailStepConfig}
                email={email}
                loading={loading}
                error={error}
                onSubmit={sendCode}
            />
        );
    } else if (step === 'code') {
        content = (
            <CodeStep
                config={changeEmailCodeStepConfig}
                email={email}
                loading={loading}
                error={error}
                onSubmit={verifyCode}
                onResend={resendCode}
                onBack={() => {
                    setError(null);
                    setStep('email');
                }}
            />
        );
    } else {
        content = (
            <EmailStep
                config={changeEmailConfirmStepConfig}
                email={email}
                loading={loading}
                error={error}
                onSubmit={confirmEmail}
            />
        );
    }

    return (
        <AuthShell
            sidebarTitle={meta.sidebarTitle}
            sidebarDescription={meta.sidebarDescription}
            sidebarBadgeTitle={meta.sidebarBadgeTitle}
            sidebarBadgeText={meta.sidebarBadgeText}
        >
            <>
                <div className="mb-4 flex justify-end">
                    <div className="text-sm text-[#707EAE]">
                        Return to settings?{' '}
                        <Link
                            href="/dashboard/settings"
                            className="font-semibold text-[#6C63FF] transition hover:opacity-80"
                        >
                            Back
                        </Link>
                    </div>
                </div>

                <AnimatedStep stepKey={step}>
                    {content}
                </AnimatedStep>

                {success && (
                    <div className="absolute inset-0 z-50 flex items-center justify-center bg-white/70 backdrop-blur-sm">
                        <div className="flex w-full max-w-sm flex-col items-center rounded-[28px] border border-[#E9EDF7] bg-white px-8 py-10 text-center shadow-[0_20px_60px_rgba(15,23,42,0.12)]">
                            <div className="flex h-16 w-16 items-center justify-center rounded-full bg-emerald-100 text-2xl text-emerald-600">
                                ✓
                            </div>

                            <h2 className="mt-5 text-2xl font-bold text-[#2B3674]">
                                Email updated
                            </h2>

                            <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                                Redirecting you back to settings...
                            </p>
                        </div>
                    </div>
                )}
            </>
        </AuthShell>
    );
}