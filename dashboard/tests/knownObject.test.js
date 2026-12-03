import { describe, expect, it } from 'vitest';
import { knownObjectStatusOf } from '../src/logic/knownObject.js';
import { evaluateVvt } from '../src/logic/vvtScoring.js';

const clean = {
  tic: 1, color: 'green', evidenceScore: 92, multiMethodScore: 88, multiMethodCleanForExofop: true,
  transitEvidenceStatus: 'SUPPORTS', ttvStatus: 'NO_STRONG_TTV_FLAG', blendStatus: 'NO_LOCAL_BLEND_FLAG',
  knownObjectStatus: 'NO_KNOWN_MATCH', variabilityStatus: 'CLEAN', observedSectorCount: 4,
  matrixVisibleTransits: 3, status: 'SPC', matrixClass: 'SPC_STRONG'
};

describe('knownObjectStatusOf', () => {
  it('lets the catalogue match override the free-text NO_KNOWN_MATCH', () => {
    expect(knownObjectStatusOf({ ...clean, catalogueStatus: 'CONFIRMED_PLANET' })).toBe('KNOWN_PLANET');
    expect(knownObjectStatusOf({ ...clean, catalogueStatus: 'HOST_ONLY' })).toBe('KNOWN_MATCH_REVIEW');
    expect(knownObjectStatusOf({ ...clean, catalogueStatus: 'CATALOGUE_FALSE_POSITIVE' })).toBe('KNOWN_FP_OR_EB');
  });

  it('keeps the matrix value without a catalogue match and never softens a known FP', () => {
    expect(knownObjectStatusOf(clean)).toBe('NO_KNOWN_MATCH');
    expect(knownObjectStatusOf({ ...clean, catalogueStatus: 'NO_MATCH' })).toBe('NO_KNOWN_MATCH');
    expect(knownObjectStatusOf({ ...clean, knownObjectStatus: 'KNOWN_FP_OR_EB', catalogueStatus: 'HOST_ONLY' })).toBe('KNOWN_FP_OR_EB');
  });

  it('does not mark known hosts as EXOFOP_READY in the VVT check', () => {
    expect(evaluateVvt(clean).vvtStatus).toBe('EXOFOP_READY');
    expect(evaluateVvt({ ...clean, catalogueStatus: 'HOST_ONLY' }).vvtStatus).not.toBe('EXOFOP_READY');
    expect(evaluateVvt({ ...clean, catalogueStatus: 'CATALOGUE_FALSE_POSITIVE' }).vvtStatus).toBe('BLOCKED');
  });
});
