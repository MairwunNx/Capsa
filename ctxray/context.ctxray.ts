import { expect, nothing, only, skill, suite, test } from "@mairwunnx/ctxray";
import { layoutOf, project, SKILLS } from "./lib/projects";

suite("context", { fixture: project("kotlin") }, () => {
  // L4: the harness on the mock model, in the layout capsa-setup gives it. Only the five descriptions are in,
  // no skill body yet, and they cost under 1,000 tokens.
  test.assemble("a session starts with the five descriptions only", async ({ harness, assemble }) => {
    const loadout = await assemble({ cwd: layoutOf(harness) });
    expect(loadout).lists(SKILLS);
    expect(loadout).loads(nothing());
    expect(loadout.duplicates).toHaveLength(0);
    expect(loadout.tokens(SKILLS)).toBeLessThan(1_000);
  });

  // L5: the test plays the model and loads a skill the way each harness does it.
  test.wire("a command loads its own skill and nothing else", async ({ harness, startSession }) => {
    const session = startSession({ cwd: layoutOf(harness) });
    await session.model.loadSkill(skill("capsa-migrate"));
    expect((await session.next()).added).loads(only(skill("capsa-migrate")));
  });
});
