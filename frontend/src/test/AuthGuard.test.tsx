import React from 'react';
import {render, screen, waitFor} from '@testing-library/react';
import {beforeEach, describe, expect, it, vi} from 'vitest';
import AuthGuard from '@/components/guards/AuthGuard';

const navigation = vi.hoisted(() => ({
    pathname: '/dashboard',
    replace: vi.fn(),
}));

vi.mock('next/navigation', () => ({
    usePathname: () => navigation.pathname,
    useRouter: () => ({replace: navigation.replace}),
}));

vi.mock('@/components/ui/LoadingScreen', () => ({
    default: () => <div>loading</div>,
}));

describe('AuthGuard', () => {
    beforeEach(() => {
        navigation.pathname = '/dashboard';
        navigation.replace.mockReset();
    });

    it('redirects an anonymous user away from a protected route', async () => {
        localStorage.setItem('accessToken', 'stale-token');
        render(<AuthGuard><div>private content</div></AuthGuard>);

        await waitFor(() => expect(navigation.replace).toHaveBeenCalledWith('/auth/login'));
        expect(localStorage.getItem('accessToken')).toBeNull();
        expect(screen.queryByText('private content')).not.toBeInTheDocument();
    });

    it('redirects an authenticated user away from the login page', async () => {
        navigation.pathname = '/auth/login';
        localStorage.setItem('user', JSON.stringify({id: 'user-1', role: 'admin'}));

        render(<AuthGuard><div>login form</div></AuthGuard>);

        await waitFor(() => expect(navigation.replace).toHaveBeenCalledWith('/dashboard'));
        expect(screen.queryByText('login form')).not.toBeInTheDocument();
    });
});
