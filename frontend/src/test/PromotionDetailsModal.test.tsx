import React from 'react';
import {QueryClient, QueryClientProvider} from '@tanstack/react-query';
import {render, screen, waitFor} from '@testing-library/react';
import {describe, expect, it, vi} from 'vitest';
import PromotionDetailsModal from '@/app/dashboard/components/Promotion/parts/PromotionDetailsModal';
import * as promotionApi from '@/app/dashboard/components/Promotion/configs/api';

vi.mock('@/app/dashboard/components/Promotion/configs/api', () => ({
    getTopWorkers: vi.fn(),
    activatePromotion: vi.fn(),
    deactivatePromotion: vi.fn(),
    deletePromotion: vi.fn(),
}));

describe('PromotionDetailsModal', () => {
    it('loads and renders top workers through React Query when opened', async () => {
        vi.mocked(promotionApi.getTopWorkers).mockResolvedValueOnce([{
            worker_id: 'worker-1',
            username: 'alice',
            credits_count: 4,
            credits_sum_amount: '120000',
        }]);
        const client = new QueryClient({defaultOptions: {queries: {retry: false}}});

        render(
            <QueryClientProvider client={client}>
                <PromotionDetailsModal
                    open
                    promo={{
                        id: 'promo-1',
                        promotion_type: 'ALPHA',
                        description: 'Quarterly campaign',
                        is_active: true,
                        created_at: '2025-01-01T00:00:00Z',
                        updated_at: '2025-01-01T00:00:00Z',
                    }}
                    onClose={vi.fn()}
                    onDeleted={vi.fn()}
                />
            </QueryClientProvider>,
        );

        await waitFor(() => expect(promotionApi.getTopWorkers).toHaveBeenCalledOnce());
        expect(await screen.findByText('alice')).toBeInTheDocument();
        expect(screen.getByText('120000₽')).toBeInTheDocument();
    });
});
