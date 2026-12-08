// ExecuteScriptV2; outputVariable: labScriptResult. No HTTP or external side effects.
async function run() {
  const marker = { value: "ok", version: 2 };
  await context.setVariableAsync("labScriptTemporary", marker);
  const stored = await context.getVariableAsync("labScriptTemporary");
  const parsed = JSON.parse(stored);
  await context.deleteVariableAsync("labScriptTemporary");
  const deleted = await context.getVariableAsync("labScriptTemporary");
  const date = time.parseDate("2026-09-21T12:00:00", { timeZone: "America/Sao_Paulo" });
  return {
    ok: parsed.value === "ok",
    deleted: deleted === "" || deleted == null,
    afterDeleteType: typeof deleted,
    afterDeleteValue: String(deleted),
    modernJs: [1, 2, 3].map(n => n * 2).join(","),
    day: time.dateToString(date, { format: "yyyy-MM-dd", timeZone: "America/Sao_Paulo" })
  };
}
