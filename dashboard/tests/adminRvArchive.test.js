import { countByStatus, starsOf } from '../src/components/adminRvArchive.js';

const stars = [
  { tic: 1, status: "RUHIG", n: 30, hz_msini_limit_median: 40 },
  { tic: 2, status: "RUHIG", n: 80, hz_msini_limit_median: 12 },
  { tic: 3, status: "SIGNAL_IN_HZ", n: 50, hz_msini_limit_median: 20 },
  { tic: 4, status: "KEINE_RV" },
  { tic: 5, status: "RUHIG", n: 15 },
];

describe("admin RV archive view", () => {
  it("counts stars per shown status and ignores stars without RVs", () => {
    expect(countByStatus(stars)).toMatchObject({ RUHIG: 3, SIGNAL_IN_HZ: 1, TREND: 0 });
  });

  it("lists the most constraining stars first, missing limits last", () => {
    expect(starsOf(stars, "RUHIG").map((s) => s.tic)).toEqual([2, 1, 5]);
  });
});
