import { CONCEPT_OPEN, CONCEPT_RULES, CONCEPT_STEPS, conceptHtml, renderAdminConcept } from '../src/components/adminConcept.js';

describe("admin concept", () => {
  it("has every text in three languages", () => {
    const texts = [...CONCEPT_STEPS.flatMap((s) => [s.title, s.text]), ...CONCEPT_RULES, ...CONCEPT_OPEN];
    for (const text of texts) {
      expect(text).toHaveLength(3);
      expect(text.every((part) => part.trim().length > 0)).toBe(true);
    }
  });

  it("renders steps, rules and open questions into its section", () => {
    const mount = { dataset: {}, innerHTML: "" };
    vi.stubGlobal("document", { getElementById: (id) => (id === "adminConcept" ? mount : null) });
    renderAdminConcept();
    vi.unstubAllGlobals();
    const items = mount.innerHTML.match(/<li>/g);
    expect(items).toHaveLength(CONCEPT_STEPS.length + CONCEPT_RULES.length + CONCEPT_OPEN.length);
    expect(conceptHtml()).not.toContain("undefined");
  });
});
