import { setToiCrossmatch, toiOf, toiBadge, provenanceOf, referenceEvidence } from '../src/logic/toiCrossmatch.js';

describe("TOI crossmatch badge", () => {
  afterEach(() => setToiCrossmatch({}));

  it("labels a TOI host with number and disposition", () => {
    setToiCrossmatch({ "58542531": { toi: "1683.01", disposition: "CP", relation: "OTHER", allTois: ["TOI-1683.01 (CP)"] } });
    expect(toiBadge({ tic: 58542531 })).toMatchObject({ text: "TOI-1683.01 · CP", other: true });
    expect(toiOf({ tic: 1 })).toBeNull();
    expect(toiBadge({ tic: 1 })).toBeNull();
  });

  it("explains when our event is a transit of the TOI", () => {
    setToiCrossmatch({ "233633993": { toi: "2083.01", disposition: "PC", relation: "ANCHORED", detail: "0.4 h", allTois: ["TOI-2083.01 (PC)"] } });
    const badge = toiBadge({ tic: 233633993 });
    expect(badge.other).toBe(false);
    expect(badge.title).toContain("0.4 h");
  });
});

describe("reference period provenance", () => {
  afterEach(() => setToiCrossmatch({}));

  it("says whether the period is our own or from ExoFOP", () => {
    setToiCrossmatch({
      "123664207": { toi: "2493.01", disposition: "PC", relation: "SAME_SINGLE", detail: "Einzeltransit des TOI auf unserer Ephemeride, 0.4 h" },
      "1": { toi: "1.01", disposition: "CP", relation: "SAME", detail: "gleiche Periode, 0.2 h" },
      "2": { toi: "2.01", disposition: "CP", relation: "SAME", detail: "Faktor 3, 0.0 h" },
      "3": { toi: "3.01", disposition: "PC", relation: "ANCHORED", detail: "0.5 h" },
      "4": { toi: "4.01", disposition: "CP", relation: "OTHER" },
    });
    expect(provenanceOf(123664207)).toMatchObject({ own: true });
    expect(provenanceOf(123664207).text).toContain("Einzeltransit");
    expect(provenanceOf(1)).toMatchObject({ own: true });
    expect(provenanceOf(2)).toMatchObject({ own: false });
    expect(provenanceOf(2).text).toContain("ExoFOP");
    expect(provenanceOf(3)).toMatchObject({ own: false });
    expect(provenanceOf(3).text).toContain("Periode von ExoFOP");
    expect(provenanceOf(4)).toBeNull();
    expect(provenanceOf(999)).toBeNull();
  });
});

describe("reference evidence", () => {
  afterEach(() => setToiCrossmatch({}));

  it("shows our evidence only next to our own period", () => {
    setToiCrossmatch({
      "123664207": { toi: "2493.01", disposition: "PC", relation: "SAME_SINGLE", detail: "0.4 h" },
      "3": { toi: "3.01", disposition: "PC", relation: "ANCHORED", detail: "0.5 h" },
    });
    expect(referenceEvidence(123664207, { evidenceScore: 61.4 })).toBe("61");
    expect(referenceEvidence(3, { evidenceScore: 55 })).toBe("–");
    expect(referenceEvidence(123664207, { evidenceScore: 70, investigationStatus: "COMPLETED_FALSE_POSITIVE" })).toBe("–");
    expect(referenceEvidence(5, {})).toBe("–");
  });
});
