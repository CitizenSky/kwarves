import { targetsOf } from '../src/components/adminPlatoTargets.js';

describe("admin PLATO target list", () => {
  it("lists one status in rank order", () => {
    const targets = [
      { tic: 1, status: "SAUBER", rank: 3 },
      { tic: 2, status: "EINGESCHRAENKT", rank: 2 },
      { tic: 3, status: "SAUBER", rank: 1 },
    ];
    expect(targetsOf(targets, "SAUBER").map((t) => t.tic)).toEqual([3, 1]);
    expect(targetsOf(targets, "AUSGESCHLOSSEN")).toEqual([]);
    expect(targetsOf()).toEqual([]);
  });
});
