import {Step} from "@/app/auth/types";

export const REGISTER_STEP_META: Record<
    Step,
    {
        sidebarTitle: string;
        sidebarDescription: string;
        sidebarBadgeTitle: string;
        sidebarBadgeText: string;
    }
> = {
    email: {
        sidebarTitle: 'Start registration',
        sidebarDescription:
            'Enter the email where we should send a verification code to continue registration securely.',
        sidebarBadgeTitle: 'Secure registration',
        sidebarBadgeText:
            'We will send a one-time code to the specified email to verify access and continue creating the account.',
    },
    code: {
        sidebarTitle: 'Registration confirmation',
        sidebarDescription:
            'We sent a one-time code to your email. Enter it to continue creating your account securely.',
        sidebarBadgeTitle: 'Secure sign-in',
        sidebarBadgeText:
            'The code is valid for a limited time and can be used only once.',
    },
    form: {
        sidebarTitle: 'Profile setup',
        sidebarDescription:
            'Enter profile details to complete registration and proceed to password setup.',
        sidebarBadgeTitle: 'Next step',
        sidebarBadgeText:
            'The number of fields may vary by role, but the form style and behavior remain consistent.',
    },
    password: {
        sidebarTitle: 'Create password',
        sidebarDescription:
            'This is the final registration step. Create a strong password to finish creating the account and enter the system.',
        sidebarBadgeTitle: 'Final stage',
        sidebarBadgeText:
            'Use a password that is difficult to guess and easy to store in a password manager.',
    },
};

export const registerPasswordStepConfig = {
    title: 'Create a password',
    description:
        'Create and confirm a password to complete account registration.',
    passwordLabel: 'Password',
    passwordPlaceholder: 'Enter your password',
    passwordHelperText: 'We recommend using at least 8 characters.',
    confirmPasswordEnabled: true,
    confirmPasswordLabel: 'Confirm password',
    confirmPasswordPlaceholder: 'Repeat the password',
    confirmPasswordMismatchText: 'Passwords do not match yet.',
    backText: 'Back',
    submitText: 'Register',
    loadingText: 'Creating account...',
    bottomHint:
        'After this step, the account will be created and you can start using the system immediately.',
};

export const registerEmailStepConfig = {
    title: 'Enter your email',
    description:
        'Enter your work email to receive a verification code and continue registration.',
    emailLabel: 'Email',
    emailPlaceholder: 'you@example.com',
    emailHelperText:
        'A one-time verification code will be sent to this address.',
    confirmEmailEnabled: true,
    confirmEmailLabel: 'Confirm email',
    confirmEmailPlaceholder: 'Repeat the email',
    confirmEmailHelperText:
        'This helps prevent a typo in the email address.',
    submitText: 'Continue',
    loadingText: 'Sending code...',
    bottomHint:
        'Make sure the address is correct. The code may also appear in Promotions, Updates, or Spam.',
};

export const workerFormStepConfig = {
    title: 'Complete your profile',
    description:
        'Enter the main profile details to complete registration and create a password.',
    fields: [
        {
            key: 'username',
            label: 'Username',
            placeholder: 'john_doe',
            helperText: 'Choose a username for signing in to the account.',
        },
    ],
    departmentEnabled: true,
    departmentLabel: 'Community',
    departmentHelperText:
        'Select the community assigned to the account.',
    backText: 'Back',
    submitText: 'Continue',
    loadingText: 'Saving...',
    bottomHint:
        'If additional fields are added later, the form will remain in this container and scroll within the right pane.',
};

export const brokerFormStepConfig = {
    title: 'Company information',
    description:
        'Enter company and region details to complete the next registration step.',
    fields: [
        {
            key: 'username',
            label: 'Username',
            placeholder: 'john_doe',
            helperText: 'This username will be used to sign in.',
        },
        {
            key: 'company_name',
            label: 'Company name',
            placeholder: 'My Company LLC',
            helperText: 'Enter the official or operating company name.',
        },
        {
            key: 'payout_account',
            label: 'Payout account',
            placeholder: 'IBAN or account number',
            helperText: 'Where broker commissions are paid out.'
        },
        {
            key: 'region',
            label: 'Region',
            placeholder: 'For example: Moscow Region',
            helperText: 'Enter a region and press Enter or comma to add it to the list.',
        },  
    ],
    departmentEnabled: false,
    backText: 'Back',
    submitText: 'Continue',
    loadingText: 'Saving...',
};

export const teamLeadFormStepConfig = {
    title: 'Complete the team lead profile',
    description:
        'Enter the main profile details to complete team lead registration and create a password.',
    fields: [
        {
            key: 'username',
            label: 'Username',
            placeholder: 'teamlead_john',
            helperText: 'This username will be used to sign in to the team lead account.',
        },
    ],
    departmentEnabled: true,
    departmentLabel: 'Community',
    departmentHelperText:
        'Select the community assigned to the team lead.',
    backText: 'Back',
    submitText: 'Continue',
    loadingText: 'Saving...',
    bottomHint:
        'After registration, the team lead can approve worker requests and view team statistics.',
};

export const registerCodeStepConfig = {
    title: 'Enter the code',
    codeLabel: 'Verification code',
    codeHelperText: 'You can paste the entire code from the clipboard.',
    submitText: 'Continue',
    loadingText: 'Verifying code...',
    resendPromptText: 'Didn’t receive a code?',
    resendButtonText: 'Send code again',
    resendCountdownText: (seconds: number) => `Resend in ${seconds}s`,
    backText: 'Back',
    codeLength: 6,
    resendSeconds: 30,
};
