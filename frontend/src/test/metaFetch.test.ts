import {describe, expect, it, vi} from 'vitest';
import {metaFetch} from '@/lib/metaFetch';

describe('metaFetch validation', () => {
    it('resolves UUID routes and permits partial PATCH payloads while validating output', async () => {
        const id = '123e4567-e89b-42d3-a456-426614174000';
        vi.stubGlobal('fetch', vi.fn()
            .mockResolvedValueOnce(new Response(JSON.stringify([{
                path: '/api/users/{id}',
                methods: ['PATCH'],
                input_schema: 'UserPatch',
                schema_fields: {username: 'string', active: 'boolean'},
                output_schema: 'UserOut',
                output_schema_fields: {id: 'UUID', username: 'string'},
            }]), {status: 200, headers: {'content-type': 'application/json'}}))
            .mockResolvedValueOnce(new Response(JSON.stringify({id, username: 'updated'}), {
                status: 200,
                headers: {'content-type': 'application/json'},
            })),
        );

        await expect(metaFetch(`/api/users/${id}`, {username: 'updated'})).resolves.toEqual({id, username: 'updated'});
        expect(fetch).toHaveBeenNthCalledWith(2, `/api/users/${id}`, expect.objectContaining({
            method: 'PATCH',
            body: JSON.stringify({username: 'updated'}),
        }));
    });
});
