import { ChangeEmailStep } from '@/app/auth/change-email/type';

export const CHANGE_EMAIL_STEP_META: Record<
    ChangeEmailStep,
    {
        sidebarTitle: string;
        sidebarDescription: string;
        sidebarBadgeTitle: string;
        sidebarBadgeText: string;
    }
> = {
    email: {
        sidebarTitle: 'Change email',
        sidebarDescription:
            'Enter the new email where we should send the code to change the address securely.',
        sidebarBadgeTitle: 'Account protection',
        sidebarBadgeText:
            'A one-time code confirms the email change so only the account owner can complete it.',
    },
    code: {
        sidebarTitle: 'New email verification',
        sidebarDescription:
            'Enter the code from the email to verify the new address and continue to the final step.',
        sidebarBadgeTitle: 'One-time code',
        sidebarBadgeText:
            'The code is valid for a limited time and is used only to confirm the email change.',
    },
    confirm_email: {
        sidebarTitle: 'New address verification',
        sidebarDescription:
            'Enter the new email again and confirm it to finish updating the account address.',
        sidebarBadgeTitle: 'Final stage',
        sidebarBadgeText:
            'Re-entering helps prevent errors before saving the new email.',
    },
};

export const changeEmailEmailStepConfig = {
    title: 'Enter a new email',
    description:
        'Enter the new email to link to the account. We will send a verification code to it.',
    emailLabel: 'New email',
    emailPlaceholder: 'you@example.com',
    emailHelperText:
        'A one-time verification code will be sent to this address.',
    confirmEmailEnabled: false,
    submitText: 'Send code',
    loadingText: 'Sending code...',
    bottomHint:
        'Make sure the address is correct. The email may also appear in Spam, Promotions, or Updates.',
} as const;

export const changeEmailCodeStepConfig = {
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

export const changeEmailConfirmStepConfig = {
    title: 'Confirm new email',
    description:
        'Enter the new email again and confirm it to complete the address change.',
    emailLabel: 'New email',
    emailPlaceholder: 'you@example.com',
    emailHelperText:
        'Enter the same email you provided in the first step.',
    confirmEmailEnabled: true,
    confirmEmailLabel: 'Confirm new email',
    confirmEmailPlaceholder: 'Repeat the new email',
    confirmEmailHelperText:
        'This helps prevent errors before saving the new address.',
    submitText: 'Save email',
    loadingText: 'Saving email...',
    bottomHint:
        'After this step, the new email will be linked to your account.',
} as const;