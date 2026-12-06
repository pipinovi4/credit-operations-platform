'use client';

import React, { useMemo, useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { authService } from '@/services/AuthService';
import { MetaFetchError } from '@/lib/metaFetch';
import SearchInput from '@/components/ui/SearchInput';
import AuthShell from '@/app/auth/components/AuthShell';

const LoginPage = () => {
    const router = useRouter();

    const [formData, setFormData] = useState({
        email: '',
        password: '',
    });

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const isValidEmail = useMemo(() => {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email.trim());
    }, [formData.email]);

    const canSubmit = useMemo(() => {
        return isValidEmail && formData.password.length >= 6 && !loading;
    }, [isValidEmail, formData.password, loading]);

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        const { id, value } = e.target;
        setFormData((prev) => ({ ...prev, [id]: value }));
    };

    const validate = (email: string, pass: string): string | null => {
        if (!email.match(/^[^\s@]+@[^\s@]+\.[^\s@]+$/)) {
            return 'Enter a valid email.';
        }

        if (pass.length < 6) {
            return 'Password must be at least 6 characters.';
        }

        return null;
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError(null);

        const v = validate(formData.email.trim(), formData.password);
        if (v) {
            setError(v);
            return;
        }

        setLoading(true);

        try {
            await authService.login({
                email: formData.email.trim(),
                password: formData.password,
            });

            router.push('/dashboard');
        } catch (err) {
            if (err instanceof MetaFetchError) {
                setError(err.userMessage);
                console.error(err.devMessage);
            } else {
                console.error('Unexpected error', err);
                setError('Something went wrong. Please try again later.');
            }
        } finally {
            setLoading(false);
        }
    };

    return (
        <AuthShell
            sidebarTitle="Account sign-in"
            sidebarDescription="Sign in to continue using the platform, manage applications, and access all dashboard features."
            sidebarBadgeTitle="Quick access"
            sidebarBadgeText="Use your email and password to sign in securely."
        >
            <>
                <div className="min-h-0 flex-1 overflow-y-auto">
                    <div className="rounded-[24px] border border-[#E9EDF7] bg-white p-6 shadow-[0_8px_30px_rgba(15,23,42,0.04)] sm:p-7">
                        <div className="mb-5">
                            <div className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F4F7FE] text-xl text-[#6C63FF] shadow-inner">
                                🔐
                            </div>

                            <h1 className="mt-4 text-[28px] font-bold leading-tight tracking-tight text-[#2B3674]">
                                Sign in to your account
                            </h1>

                            <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                                Enter your email and password to sign in.
                            </p>
                        </div>

                        <form onSubmit={handleSubmit} className="space-y-4">
                            <div>
                                <label
                                    htmlFor="email"
                                    className="mb-3 block text-sm font-semibold text-[#2B3674]"
                                >
                                    Email
                                </label>

                                <input
                                    id="email"
                                    type="email"
                                    value={formData.email}
                                    placeholder="you@example.com"
                                    autoComplete="email"
                                    onChange={handleChange}
                                    className={[
                                        'h-12 w-full rounded-2xl border bg-[#F9FBFF] px-4 text-sm text-[#2B3674] outline-none transition placeholder:text-[#A3AED0]',
                                        error
                                            ? 'border-red-300 focus:border-red-400'
                                            : 'border-[#E0E5F2] focus:border-[#6C63FF] focus:bg-white focus:shadow-[0_0_0_4px_rgba(108,99,255,0.12)]',
                                    ].join(' ')}
                                />
                            </div>

                            <div>
                                <div className="mb-3 flex items-center justify-between gap-3">
                                    <label
                                        htmlFor="password"
                                        className="block text-sm font-semibold text-[#2B3674]"
                                    >
                                        Password
                                    </label>

                                    <Link
                                        href="/auth/reset-password"
                                        className="text-sm font-medium text-[#6C63FF] transition hover:opacity-80"
                                    >
                                        Forgot your password?
                                    </Link>
                                </div>

                                <SearchInput
                                    value={formData.password}
                                    onChange={(value) =>
                                        setFormData((prev) => ({
                                            ...prev,
                                            password: value,
                                        }))
                                    }
                                    placeholder="Enter your password"
                                    ariaLabel="Password"
                                    type="password"
                                    showIcon={false}
                                    className="h-12"
                                    inputClassName="text-sm"
                                />
                            </div>

                            {error && (
                                <div className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
                                    {error}
                                </div>
                            )}

                            <button
                                type="submit"
                                disabled={!canSubmit}
                                className="flex h-12 w-full items-center justify-center rounded-2xl bg-gradient-to-r from-[#6C63FF] to-[#8B5CF6] px-4 text-sm font-semibold text-white shadow-[0_10px_25px_rgba(108,99,255,0.28)] transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
                            >
                                {loading ? 'Signing in...' : 'Sign in'}
                            </button>
                        </form>

                        <div className="mt-5 rounded-2xl bg-[#F8FAFF] px-4 py-3 text-xs leading-5 text-[#8F9BBA]">
                            If you cannot sign in, verify your email and password or use account recovery.
                        </div>
                    </div>
                </div>
            </>
        </AuthShell>
    );
};

export default LoginPage;