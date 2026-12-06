'use client';

import {useState} from 'react';
import Link from 'next/link';
import {useRouter} from 'next/navigation';
import {http, HttpError} from '@/lib/http';
import {authService} from '@/services/AuthService';

import AuthShell from '../../components/AuthShell';
import AnimatedStep from '../../components/AnimatedStep';

import EmailStep from '@/app/auth/components/steps/email';
import CodeStep from '@/app/auth/components/steps/code';
import FormStep from '@/app/auth/components/steps/form';
import PasswordStep from '@/app/auth/components/steps/password';
import {RegisterFlowProps, FormValues} from "@/app/auth/register/type";
import {Step} from "@/app/auth/types";
import {
    REGISTER_STEP_META,
    registerCodeStepConfig,
    registerEmailStepConfig,
    registerPasswordStepConfig,
    workerFormStepConfig,
    brokerFormStepConfig,
    teamLeadFormStepConfig,
} from "@/app/auth/register/config";

export default function RegisterFlow({role, token}: RegisterFlowProps) {
    const router = useRouter();

    const [step, setStep] = useState<Step>('email');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [registerSuccess, setRegisterSuccess] = useState(false);

    const [email, setEmail] = useState('');
    const [department, setDepartment] = useState<'Alpha' | 'Beta' | null>(null);
    const [formData, setFormData] = useState<FormValues>({
        username: '',
        company_name: '',
        region: '',
        payout_account: '',
    });

    const normalizedRole = role.toLowerCase();

    const isWorkerRole = normalizedRole === 'worker';
    const isBrokerRole = normalizedRole === 'broker';
    const isTeamLeadRole =
        normalizedRole === 'teamlead' ||
        normalizedRole === 'team_lead' ||
        normalizedRole === 'team-lead';

    const needsDepartment = isWorkerRole || isTeamLeadRole;

    const formStepConfig = isBrokerRole
        ? brokerFormStepConfig
        : isTeamLeadRole
            ? teamLeadFormStepConfig
            : workerFormStepConfig;

    const isValidPayoutAccount = (account: string) => {
        const value = account.trim();

        if (!value) return false;

        return value.length >= 5 && value.length <= 64;
    };

    const sendCode = async (nextEmail: string) => {
        setLoading(true);
        setError(null);

        try {
            await http('/api/auth/register/email-verification/send-code', {
                method: 'POST',
                json: {email: nextEmail},
                noAuthRetry: true,
                tag: 'auth.send-code',
            });

            setEmail(nextEmail);
            setStep('code');
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Could not send the code.');
        } finally {
            setLoading(false);
        }
    };

    const verifyCode = async (code: string) => {
        setLoading(true);
        setError(null);

        try {
            await http('/api/auth/register/email-verification/verify-code', {
                method: 'POST',
                json: {email, code},
                noAuthRetry: true,
                tag: 'auth.verify-code',
                credentials: 'include',
            });

            setStep('form');
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Invalid or expired code.');
        } finally {
            setLoading(false);
        }
    };

    const resendCode = async () => {
        if (!email) {
            setError('Enter your email first.');
            setStep('email');
            return;
        }

        await sendCode(email);
    };

    const saveForm = (
        data: FormValues,
        dep: 'Alpha' | 'Beta' | null
    ) => {
        const username = String(data.username ?? '').trim();
        const company_name = String(data.company_name ?? '').trim();
        const region = String(data.region ?? '').trim();
        const payout_account = String(data.payout_account ?? '').trim();

        if (username.length < 3) {
            setError('Username must contain at least 3 characters.');
            return;
        }

        if (needsDepartment && !dep) {
            setError('Select a community.');
            return;
        }

        if (isBrokerRole) {
            if (company_name.length < 2) {
                setError('Company name is required.');
                return;
            }

            if (!isValidPayoutAccount(payout_account)) {
                setError('Enter a payout account (at least 5 characters).');
                return;
            }

            if (region.length < 2) {
                setError('Region is required.');
                return;
            }
        }

        setError(null);
        setFormData({
            ...data,
            username,
            company_name,
            region,
            payout_account,
        });
        setDepartment(dep);
        setStep('password');
    };

    const finishRegister = async (password: string, confirmPassword: string) => {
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
            const payload = {
                email,
                password,
                username: formData.username?.trim(),
                department: needsDepartment ? department : undefined,
                company_name: isBrokerRole ? formData.company_name?.trim() : undefined,
                payout_account: isBrokerRole
                    ? formData.payout_account?.trim()
                    : undefined,
                region:
                    isBrokerRole && formData.region?.trim()
                        ? [formData.region.trim()]
                        : undefined,
            };

            await authService.registerWithToken(role, token, payload);

            setRegisterSuccess(true);

            setTimeout(() => {
                router.replace('/dashboard');
            }, 950);
        } catch (err) {
            setError(err instanceof HttpError ? err.bodyText : 'Unknown error.');
        } finally {
            setLoading(false);
        }
    };

    const meta = REGISTER_STEP_META[step];

    let content: React.ReactNode = null;

    if (step === 'email') {
        content = (
            <EmailStep
                config={registerEmailStepConfig}
                email={email}
                loading={loading}
                error={error}
                onSubmit={sendCode}
            />
        );
    } else if (step === 'code') {
        content = (
            <CodeStep
                config={registerCodeStepConfig}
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
    } else if (step === 'form') {
        content = (
            <FormStep
                // @ts-ignore
                config={formStepConfig}
                role={role}
                loading={loading}
                error={error}
                initialData={formData}
                initialDepartment={department}
                onSubmit={saveForm}
                onBack={() => {
                    setError(null);
                    setStep('code');
                }}
            />
        );
    } else {
        content = (
            <PasswordStep
                config={registerPasswordStepConfig}
                loading={loading}
                error={error}
                onSubmit={finishRegister}
                onBack={() => {
                    setError(null);
                    setStep('form');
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
                        Already have an account?{' '}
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

                {registerSuccess && (
                    <div className="absolute inset-0 z-50 flex items-center justify-center bg-white/70 backdrop-blur-sm">
                        <div className="flex w-full max-w-sm flex-col items-center rounded-[28px] border border-[#E9EDF7] bg-white px-8 py-10 text-center shadow-[0_20px_60px_rgba(15,23,42,0.12)]">
                            <div className="flex h-16 w-16 items-center justify-center rounded-full bg-emerald-100 text-2xl text-emerald-600">
                                ✓
                            </div>

                            <h2 className="mt-5 text-2xl font-bold text-[#2B3674]">
                                Account created
                            </h2>

                            <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                                Redirecting you to the dashboard...
                            </p>
                        </div>
                    </div>
                )}
            </>
        </AuthShell>
    );
}