import {describe, expect, it} from 'vitest';
import {ANALYZE_CFG} from '@/app/analyze/config/config';
import {coerceValue, normalizeRole} from '@/app/analyze/config/utils';
import {allowChangeByRole} from '@/app/credits/configs/types';

describe('role and utility mappings', () => {
    it('normalizes team-lead aliases and keeps role-specific analytics access constrained', () => {
        expect(['team_lead', 'teamlead', 'team-lead', 'team lead'].map(normalizeRole))
            .toEqual(['team_lead', 'team_lead', 'team_lead', 'team_lead']);
        expect(Object.keys(ANALYZE_CFG.worker.entities)).toEqual(['applications']);
        expect(Object.keys(ANALYZE_CFG.admin.entities)).toEqual([
            'applications', 'brokers', 'workers', 'team_leads',
        ]);
    });

    it('coerces edited values by domain type and preserves status-transition permissions', () => {
        expect(coerceValue('false', true)).toBe(false);
        expect(coerceValue('42.5', 0)).toBe(42.5);
        expect(coerceValue('north, south', [])).toEqual(['north', 'south']);
        expect(allowChangeByRole.admin.new).toContain('completed');
        expect(allowChangeByRole.team_lead.new).toEqual([]);
    });
});
