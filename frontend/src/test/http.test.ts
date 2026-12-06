import {beforeEach, describe, expect, it, vi} from 'vitest';
import {HttpError, http, resetAuthExpiredFlag, setOnAuthExpired} from '@/lib/http';

describe('http', () => {
    beforeEach(() => {
        vi.stubGlobal('fetch', vi.fn());
        resetAuthExpiredFlag();
        setOnAuthExpired(vi.fn());
    });

    it('serializes JSON requests with credentials and request metadata', async () => {
        vi.mocked(fetch).mockResolvedValueOnce(
            new Response(JSON.stringify({id: 'promo-1'}), {
                status: 200,
                headers: {'content-type': 'application/json'},
            }),
        );

        await expect(http('/api/promotions', {json: {is_active: true}})).resolves.toEqual({id: 'promo-1'});

        expect(fetch).toHaveBeenCalledWith('/api/promotions', expect.objectContaining({
            method: 'POST',
            credentials: 'include',
            body: JSON.stringify({is_active: true}),
            headers: expect.objectContaining({
                'Content-Type': 'application/json',
                'X-Request-Id': expect.any(String),
            }),
        }));
    });

    it('refreshes an expired session and retries the original request once', async () => {
        vi.mocked(fetch)
            .mockResolvedValueOnce(new Response('', {status: 401}))
            .mockResolvedValueOnce(new Response(null, {status: 204}))
            .mockResolvedValueOnce(new Response(JSON.stringify({ok: true}), {
                status: 200,
                headers: {'content-type': 'application/json'},
            }));

        await expect(http('/api/private')).resolves.toEqual({ok: true});

        expect(fetch).toHaveBeenCalledTimes(3);
        expect(fetch).toHaveBeenNthCalledWith(2, '/api/session/refresh', {
            method: 'POST',
            credentials: 'include',
        });
    });

    it('surfaces backend validation detail as a typed HttpError', async () => {
        vi.mocked(fetch).mockResolvedValueOnce(
            new Response(JSON.stringify({detail: 'Email is invalid'}), {
                status: 422,
                headers: {'content-type': 'application/json'},
            }),
        );

        const error = await http('/api/users', {noAuthRetry: true}).catch((caught) => caught);

        expect(error).toBeInstanceOf(HttpError);
        expect(error).toMatchObject({status: 422, bodyText: 'Email is invalid', method: 'GET'});
    });
});
