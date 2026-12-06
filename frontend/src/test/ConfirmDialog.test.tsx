import React from 'react';
import {act, render, screen} from '@testing-library/react';
import {afterEach, describe, expect, it, vi} from 'vitest';
import ConfirmDialog from '@/app/dashboard/components/Promotion/parts/ConfirmDialog';

describe('ConfirmDialog lifecycle', () => {
    afterEach(() => vi.useRealTimers());

    it('keeps the dialog mounted for its exit transition, then removes it', () => {
        vi.useFakeTimers();
        const props = {text: 'Delete this promotion?', onConfirm: vi.fn(), onClose: vi.fn()};
        const {rerender} = render(<ConfirmDialog {...props} open/>);

        expect(screen.getByText(props.text)).toBeInTheDocument();
        rerender(<ConfirmDialog {...props} open={false}/>);
        expect(screen.getByText(props.text)).toBeInTheDocument();

        act(() => vi.advanceTimersByTime(300));
        expect(screen.queryByText(props.text)).not.toBeInTheDocument();
    });
});
