'use client';

import {useState} from 'react';
import Link from 'next/link';
import {useRouter} from 'next/navigation';
import {http, HttpError} from '@/lib/http';

import AuthShell from '@/app/auth/components/AuthShell';
import AnimatedStep from '@/app/auth/components/AnimatedStep';
import EmailStep from '@/app/auth/components/steps/email';
import CodeStep from '@/app/auth/components/steps/code';
import PasswordStep from '@/app/auth/components/steps/password';

import {ResetPasswordStep} from '@/app/auth/reset-password/type';
import {
    RESET_PASSWORD_STEP_META,
    resetPasswordEmailStepConfig,
    resetPasswordCodeStepConfig,
    resetPasswordPasswordStepConfig,
} from '@/app/auth/reset-password/config';

export default function ResetPasswordFlow() {
    const router = useRouter();

    const [step, setStep] = useState<ResetPasswordStep>('email');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [success, setSuccess] = useState(false);

    const [email, setEmail] = useState('');
    const [code, setCode] = useState('');

    const sendCode = async (nextEmail: string) => {
        setLoading(true);
        setError(null);

        try {
            await http('/api/auth/password_reset/verification/send-code', {
                method: 'POST',
                json: {email: nextEmail},
                noAuthRetry: true,
                tag: 'auth.password_reset.send-code',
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
            await http('/api/auth/password_reset/verification/verify-code', {
                method: 'POST',
                json: {email, code: nextCode},
                noAuthRetry: true,
                tag: 'auth.password_reset.verify-code',
            });

            setCode(nextCode);
            setStep('password');
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Invalid or expired code.');
        } finally {
            setLoading(false);
        }
    };

    const resendCode = async () => {
        if (!email) {
            setError('Enter an email first.');
            setStep('email');
            return;
        }

        await sendCode(email);
    };

    const savePassword = async (password: string, confirmPassword: string) => {
        if (password.length < 6) {
            setError('Password must contain at least 6 characters.');
            return;
        }

        if (password !== confirmPassword) {
            setError('Passwords do not match.');
            return;
        }

        setLoading(true);
        setError(null);

        try {
            await http('/api/auth/password_reset/confirm', {
                method: 'POST',
                json: {
                    password,
                    confirm_password: confirmPassword,
                },
                noAuthRetry: true,
                tag: 'auth.password_reset.confirm',
            });

            setSuccess(true);

            setTimeout(() => {
                router.replace('/auth/login');
            }, 1100);
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Could not update the password.');
        } finally {
            setLoading(false);
        }
    };

    const meta = RESET_PASSWORD_STEP_META[step];

    let content: React.ReactNode = null;

    if (step === 'email') {
        content = (
            <EmailStep
                config={resetPasswordEmailStepConfig}
                email={email}
                loading={loading}
                error={error}
                onSubmit={sendCode}
            />
        );
    } else if (step === 'code') {
        content = (
            <CodeStep
                config={resetPasswordCodeStepConfig}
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
            <PasswordStep
                config={resetPasswordPasswordStepConfig}
                loading={loading}
                error={error}
                onSubmit={savePassword}
                onBack={() => {
                    setError(null);
                    setStep('code');
                }}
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
                        Remembered your password?{' '}
                        <Link
                            href="/auth/login"
                            className="font-semibold text-[#6C63FF] transition hover:opacity-80"
                        >
                            Sign in
                        </Link>
                    </div>
                </div>

                <AnimatedStep stepKey={step}>
                    {content}
                </AnimatedStep>

                {success && (
                    <div
                        className="absolute inset-0 z-50 flex items-center justify-center bg-white/70 backdrop-blur-sm">
                        <div
                            className="flex w-full max-w-sm flex-col items-center rounded-[28px] border border-[#E9EDF7] bg-white px-8 py-10 text-center shadow-[0_20px_60px_rgba(15,23,42,0.12)]">
                            <div
                                className="flex h-16 w-16 items-center justify-center rounded-full bg-emerald-100 text-2xl text-emerald-600">
                                ✓
                            </div>

                            <h2 className="mt-5 text-2xl font-bold text-[#2B3674]">
                                Password updated
                            </h2>

                            <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                                Redirecting you to the sign-in page...
                            </p>
                        </div>
                    </div>
                )}
            </>
        </AuthShell>
    );
}