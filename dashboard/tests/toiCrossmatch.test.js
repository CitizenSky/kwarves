import { setToiCrossmatch, toiOf, toiBadge } from '../src/logic/toiCrossmatch.js';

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
