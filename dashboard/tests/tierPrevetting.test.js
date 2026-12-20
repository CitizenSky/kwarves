import { evidenceTier, tierOf, setPrevetting, prevettingOf, setReferenceTics, isReferenceCandidate } from '../src/logic/tierPlacement.js';

describe("tier list with automatic pre-vetting", () => {
  afterEach(() => setPrevetting([]));

  it("keeps the evidence tier without a pre-vetting", () => {
    expect(evidenceTier({ evidenceScore: 72 })).toBe("S");
    expect(tierOf({ tic: 1, evidenceScore: 61 })).toBe("A");
  });

  it("moves review one tier down and flagged to D, clean stays", () => {
    setPrevetting([
      { tic: 1, status: "SAUBER", flags: [] },
      { tic: 2, status: "PRUEFEN", flags: ["GAPS"] },
      { tic: 3, status: "AUFFAELLIG", flags: ["SAP_DEFICIT"] },
      { tic: 4, status: "NICHT_PRUEFBAR" },
      { tic: 5, status: "PRUEFEN", flags: ["GAPS"] },
    ]);
    expect(tierOf({ tic: 1, evidenceScore: 61 })).toBe("A");
    expect(tierOf({ tic: 2, evidenceScore: 61 })).toBe("B");
    expect(tierOf({ tic: 3, evidenceScore: 75 })).toBe("D");
    expect(tierOf({ tic: 4, evidenceScore: 61 })).toBe("A");
    expect(tierOf({ tic: 5, evidenceScore: 30 })).toBe("D");
    expect(prevettingOf({ tic: 2 }).flags).toEqual(["GAPS"]);
  });

  it("uses the method-based HZ tier when present", () => {
    setPrevetting([{ tic: 7, status: "SAUBER", flags: [], hzTier: "B" }, { tic: 8, status: "SAUBER", flags: [], hzTier: "A" }]);
    expect(tierOf({ tic: 7, evidenceScore: 75 })).toBe("B");
    expect(tierOf({ tic: 8, evidenceScore: 45 })).toBe("A");
  });

  it("marks reference candidates so the KPI tabs can leave them out", () => {
    setReferenceTics([{ tic: 123664207 }, { tic: 229608594 }]);
    expect(isReferenceCandidate({ tic: 123664207 })).toBe(true);
    expect(isReferenceCandidate({ tic: 1 })).toBe(false);
    setReferenceTics([]);
    expect(isReferenceCandidate({ tic: 123664207 })).toBe(false);
  });
});
