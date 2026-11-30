import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, nothing, suite, test } from "@mairwunnx/ctxray";
import { LAYOUTS, type Layout, layoutOf, project, repository, SKILLS } from "./lib/projects";

// L3: which harness lists the skills from which folder, the table of capsa-setup, step 5.
// The Claude Code plugin lives outside the project and ctxray reads no plugins, so .claude/skills stands in for it.
const reads: Record<string, Layout[]> = {
  "claude-code": ["claude-code"],
  codex: ["agents"],
  "gemini-cli": ["agents"],
  opencode: ["claude-code", "agents"],
  "cursor-cli": ["claude-code", "agents"],
};

suite("skills", { fixture: project("kotlin") }, () => {
  test.resolve.each(Object.entries(LAYOUTS).map(([layout, folder]) => ({ layout, folder })))(
    "{folder} lists the five skills to the harnesses that read it",
    async ({ harness, layout, resolve }) => {
      const loadout = await resolve({ cwd: layout });
      if (reads[harness]?.includes(layout as Layout)) expect(loadout).lists(SKILLS);
      else expect(loadout).not.lists(SKILLS);
    },
  );

  // L1 checks Markdown links, but the skills name their references in backticks: `references/kotlin.md`.
  // Every command reads them from the capsa skill, so each name must lead to a file there.
  test.resolve("every file in references/ that a skill names exists", () => {
    const folder = join(repository, "plugins/capsa/skills");
    const named = SKILLS.flatMap((skill) => {
      const references = join(folder, skill, "references");
      const files = ["SKILL.md", ...(existsSync(references) ? readdirSync(references).map((file) => `references/${file}`) : [])];
      return files.flatMap((file) => readFileSync(join(folder, skill, file), "utf8").match(/references\/[\w.-]+\.md/g) ?? []);
    });
    expect(named.filter((name) => !existsSync(join(folder, "capsa", name)))).toEqual([]);
  });

  test.resolve("each skill is listed once and loads only on demand", async ({ harness, resolve }) => {
    const loadout = await resolve({ cwd: layoutOf(harness) });
    expect(loadout.skills.listed.filter((skill) => SKILLS.includes(skill.name))).toHaveLength(SKILLS.length);
    expect(loadout).loads(nothing());
  });
});
