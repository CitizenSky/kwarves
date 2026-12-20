import { summarize, rowsOf } from '../src/components/adminBatchVet.js';

const rows = [
  { tic: 1, status: "AUFFAELLIG", hard: 1, soft: 0, evidence: 60, flags: ["SAP_DEFICIT"] },
  { tic: 2, status: "SAUBER", hard: 0, soft: 0, evidence: 50, flags: [] },
  { tic: 3, status: "SAUBER", hard: 0, soft: 0, evidence: 58, flags: [] },
  { tic: 4, status: "PRUEFEN", hard: 0, soft: 1, evidence: 61, flags: ["GAPS"] },
  { tic: 5, status: "NICHT_PRUEFBAR", evidence: 70, reason: "NO_DETAILS" },
  { tic: 6, status: "AUFFAELLIG", hard: 2, soft: 1, evidence: 65, flags: ["CONTAMINATION", "TIMING", "GAPS"] },
];

describe("admin batch pre-vetting view", () => {
  it("counts candidates per status and per flag", () => {
    const { counts, flagCounts } = summarize(rows);
    expect(counts).toEqual({ SAUBER: 2, PRUEFEN: 1, AUFFAELLIG: 2, NICHT_PRUEFBAR: 1 });
    expect(flagCounts).toEqual({ SAP_DEFICIT: 1, GAPS: 2, CONTAMINATION: 1, TIMING: 1 });
  });

  it("lists one status with the fewest flags first, then by evidence", () => {
    expect(rowsOf(rows, "SAUBER").map((r) => r.tic)).toEqual([3, 2]);
    expect(rowsOf(rows, "AUFFAELLIG").map((r) => r.tic)).toEqual([1, 6]);
    expect(rowsOf(rows, "ALL")[0].tic).toBe(3);
  });

  it("handles a missing payload", () => {
    expect(summarize().counts.SAUBER).toBe(0);
    expect(rowsOf()).toEqual([]);
  });
});
