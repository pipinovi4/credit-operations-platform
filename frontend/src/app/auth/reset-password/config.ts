import { ResetPasswordStep } from '@/app/auth/reset-password/type';

export const RESET_PASSWORD_STEP_META: Record<
    ResetPasswordStep,
    {
        sidebarTitle: string;
        sidebarDescription: string;
        sidebarBadgeTitle: string;
        sidebarBadgeText: string;
    }
> = {
    email: {
        sidebarTitle: 'Account recovery',
        sidebarDescription:
            'Enter the email linked to the account. We will send a code to reset the password securely.',
        sidebarBadgeTitle: 'Account protection',
        sidebarBadgeText:
            'A one-time code confirms the password reset so only the email owner can continue.',
    },
    code: {
        sidebarTitle: 'Email verification',
        sidebarDescription:
            'Enter the code from the email to confirm access and create a new password.',
        sidebarBadgeTitle: 'One-time code',
        sidebarBadgeText:
            'The code is valid for a limited time and is used only to confirm the password reset.',
    },
    password: {
        sidebarTitle: 'New password',
        sidebarDescription:
            'Create a new account password. After saving it, you can sign in with the updated credentials.',
        sidebarBadgeTitle: 'Final step',
        sidebarBadgeText:
            'Use a strong password that is difficult to guess and easy to store in a password manager.',
    },
};

export const resetPasswordEmailStepConfig = {
    title: 'Enter your email',
    description:
        'Enter the email used during registration. We will send a password reset code.',
    emailLabel: 'Email',
    emailPlaceholder: 'you@example.com',
    emailHelperText: 'A one-time password reset code will be sent to this address.',
    confirmEmailEnabled: false,
    submitText: 'Send code',
    loadingText: 'Sending code...',
    bottomHint:
        'The email may also appear in Spam, Promotions, or Updates.',
} as const;

export const resetPasswordCodeStepConfig = {
    title: 'Enter the code',
    codeLabel: 'Code from the email',
    codeHelperText: 'You can paste the entire code from the clipboard.',
    submitText: 'Continue',
    loadingText: 'Verifying code...',
    resendPromptText: 'Didn’t receive a code?',
    resendButtonText: 'Send code again',
    resendCountdownText: (seconds: number) => `Resend in ${seconds}s`,
    bottomHint:
        'Check Spam, Promotions, or Updates if the email does not appear in your inbox.',
    backText: 'Back',
    codeLength: 6,
    resendSeconds: 30,
} as const;

export const resetPasswordPasswordStepConfig = {
    title: 'Create a new password',
    description:
        'Enter and confirm a new password to restore access.',
    passwordLabel: 'New password',
    passwordPlaceholder: 'Enter a new password',
    passwordHelperText: 'We recommend using at least 8 characters.',
    confirmPasswordEnabled: true,
    confirmPasswordLabel: 'Confirm password',
    confirmPasswordPlaceholder: 'Repeat the new password',
    confirmPasswordMismatchText: 'Passwords do not match yet.',
    backText: 'Back',
    submitText: 'Save password',
    loadingText: 'Saving password...',
    bottomHint:
        'After changing the password, you can sign in immediately with the new credentials.',
} as const;