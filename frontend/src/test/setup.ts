import '@testing-library/jest-dom/vitest';
import {cleanup} from '@testing-library/react';
import {afterEach} from 'vitest';

Object.assign(globalThis, {__HTTP_DEBUG__: false});

afterEach(() => {
    cleanup();
    localStorage.clear();
});
