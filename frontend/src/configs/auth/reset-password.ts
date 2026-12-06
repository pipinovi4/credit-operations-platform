export const resetPasswordCodeStepConfig = {
    title: 'Reset confirmation',
    codeLabel: 'Code from the email',
    codeHelperText: 'Enter the code we sent to your email.',
    submitText: 'Confirm',
    loadingText: 'Verifying code...',
    resendPromptText: 'Didn’t receive the email?',
    resendButtonText: 'Resend code',
    resendCountdownText: (seconds: number) => `Resend in ${seconds}s`,
    bottomHint:
        'Check your Spam and Promotions folders if the email does not appear in your inbox.',
};

export const resetPasswordStepConfig = {
    title: 'New password',
    description:
        'Enter and confirm a new account password to complete the reset.',
    passwordLabel: 'New password',
    passwordPlaceholder: 'Enter a new password',
    passwordHelperText: 'We recommend using at least 8 characters.',
    confirmPasswordEnabled: true,
    confirmPasswordLabel: 'Confirm new password',
    confirmPasswordPlaceholder: 'Repeat the new password',
    confirmPasswordMismatchText: 'Passwords do not match.',
    backText: 'Back',
    submitText: 'Save password',
    loadingText: 'Saving password...',
    bottomHint:
        'After saving the new password, you can sign in with the updated credentials.',
};

export const resetPasswordEmailStepConfig = {
    title: 'Reset password',
    description:
        'Enter the email associated with your account. We will send a verification code to reset your password.',
    emailLabel: 'Email',
    emailPlaceholder: 'you@example.com',
    emailHelperText: 'We will send a code to confirm the password reset.',
    confirmEmailEnabled: false,
    submitText: 'Get code',
    loadingText: 'Sending code...',
    bottomHint:
        'The email may appear in the Promotions, Updates, or Spam folders.',
};
