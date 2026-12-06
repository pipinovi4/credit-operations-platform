'use client';

import React, {useEffect, useMemo, useState} from 'react';
import clsx from 'clsx';
import RegisterStepCard from '../StepCard';
import SearchInput from '@/components/ui/SearchInput';
import TagsInput from "@/components/ui/TagsInput";

type DepartmentOption = 'Alpha' | 'Beta';

type FormFieldKey = 'username' | 'company_name' | 'region';

type FormFieldConfig = {
    key: FormFieldKey;
    label: string;
    placeholder?: string;
    helperText?: string;
    type?: React.HTMLInputTypeAttribute;
};

export type FormStepConfig = {
    icon?: React.ReactNode;
    title: string;
    description: string;

    fields: FormFieldConfig[];

    departmentEnabled?: boolean;
    departmentLabel?: string;
    departmentHelperText?: string;
    departmentOptions?: readonly DepartmentOption[];

    backText?: string;
    submitText?: string;
    loadingText?: string;

    bottomHint?: string;
};

type Props = {
    loading: boolean;
    error: string | null;
    config: FormStepConfig;
    initialData: {
        username?: string;
        company_name?: string;
        region?: string;
    };
    initialDepartment: DepartmentOption | null;
    onBack: () => void;
    onSubmit: (
        data: Record<string, string>,
        department: DepartmentOption | null
    ) => void;
};

const DEFAULT_DEPARTMENT_OPTIONS: readonly DepartmentOption[] = ['Alpha', 'Beta'];

export default function FormStep({
                                     loading,
                                     error,
                                     config,
                                     initialData,
                                     initialDepartment,
                                     onBack,
                                     onSubmit,
                                 }: Props) {
    const [department, setDepartment] = useState<DepartmentOption | null>(initialDepartment);
    const [formData, setFormData] = useState<Record<string, string>>({
        username: initialData.username ?? '',
        company_name: initialData.company_name ?? '',
        region: initialData.region ?? '',
    });

    useEffect(() => {
        setDepartment(initialDepartment);
    }, [initialDepartment]);

    useEffect(() => {
        setFormData({
            username: initialData.username ?? '',
            company_name: initialData.company_name ?? '',
            region: initialData.region ?? '',
        });
    }, [initialData]);

    const departmentOptions = useMemo(
        () => config.departmentOptions ?? DEFAULT_DEPARTMENT_OPTIONS,
        [config.departmentOptions]
    );

    const handleFieldChange = (key: FormFieldKey, value: string) => {
        setFormData((prev) => ({
            ...prev,
            [key]: value,
        }));
    };

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        onSubmit(formData, department);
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
                        <div
                            className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-[#F4F7FE] text-xl text-[#6C63FF] shadow-inner">
                            {config.icon ?? '👤'}
                        </div>

                        <h1 className="mt-4 text-[28px] font-bold leading-tight tracking-tight text-[#2B3674]">
                            {config.title}
                        </h1>

                        <p className="mt-2 text-sm leading-6 text-[#707EAE]">
                            {config.description}
                        </p>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-4">
                        {config.fields.map((field) => (
                            <div key={field.key}>
                                <label className="mb-3 block text-sm font-semibold text-[#2B3674]">
                                    {field.label}
                                </label>

                                {field.key === 'region' ? (
                                    <TagsInput
                                        value={formData[field.key] ?? ''}
                                        onChange={(value) => handleFieldChange(field.key, value)}
                                        placeholder={field.placeholder ?? 'Enter a region and press Enter'}
                                        disabled={loading}
                                        className={
                                            error
                                                ? 'border-red-300 focus-within:border-red-400 focus-within:shadow-[0_0_0_4px_rgba(239,68,68,0.12)]'
                                                : undefined
                                        }
                                    />
                                ) : (
                                    <SearchInput
                                        value={formData[field.key] ?? ''}
                                        onChange={(value) => handleFieldChange(field.key, value)}
                                        placeholder={field.placeholder}
                                        ariaLabel={field.label}
                                        type={field.type ?? 'text'}
                                        disabled={loading}
                                        showIcon={false}
                                        className={
                                            error
                                                ? 'border-red-300 focus-within:border-red-400 focus-within:shadow-[0_0_0_4px_rgba(239,68,68,0.12)]'
                                                : undefined
                                        }
                                        inputClassName="text-sm text-[#2B3674]"
                                    />
                                )}

                                {field.helperText && (
                                    <p className="mt-3 text-xs leading-5 text-[#A3AED0]">
                                        {field.helperText}
                                    </p>
                                )}
                            </div>
                        ))}

                        {config.departmentEnabled && (
                            <div>
                                <label className="mb-3 block text-sm font-semibold text-[#2B3674]">
                                    {config.departmentLabel ?? 'Community'}
                                </label>

                                <div className="grid grid-cols-2 gap-3">
                                    {departmentOptions.map((option) => (
                                        <button
                                            key={option}
                                            type="button"
                                            onClick={() => setDepartment(option)}
                                            className={clsx(
                                                'flex h-12 items-center justify-center rounded-2xl border text-sm font-semibold transition',
                                                department === option
                                                    ? 'border-[#6C63FF] bg-white text-[#2B3674] shadow-[0_0_0_4px_rgba(108,99,255,0.12)]'
                                                    : 'border-[#E0E5F2] bg-[#F9FBFF] text-[#2B3674] hover:border-[#C7D0E8] hover:bg-white'
                                            )}
                                        >
                                            {option}
                                        </button>
                                    ))}
                                </div>

                                {config.departmentHelperText && (
                                    <p className="mt-3 text-xs leading-5 text-[#A3AED0]">
                                        {config.departmentHelperText}
                                    </p>
                                )}
                            </div>
                        )}

                        {error && (
                            <div
                                className="rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-600">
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
                                disabled={loading}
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