const assert = require("node:assert/strict");
const path = require("node:path");
const vscode = require("vscode");

async function waitFor(predicate, description) {
  for (let attempt = 0; attempt < 100; attempt++) {
    if (predicate()) return;
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error(`Timed out: ${description}`);
}

async function run() {
  const extension = vscode.extensions.getExtension("mebeeb-local.mebeeb-language");
  assert.ok(extension, "Development extension must be loaded");
  const example = await vscode.workspace.openTextDocument(vscode.Uri.file(
    path.resolve(extension.extensionPath, "../../examples/lexer-demo.mbb"),
  ));
  assert.equal(example.languageId, "mebeeb", ".mbb must select mebeeb automatically");
  await vscode.window.showTextDocument(example);
  await waitFor(() => extension.isActive, "activation on opening a .mbb file");
  const document = await vscode.workspace.openTextDocument({
    language: "mebeeb", content: "a=1@",
  });
  const editor = await vscode.window.showTextDocument(document);
  await waitFor(
    () => vscode.languages.getDiagnostics(document.uri).some((d) => d.source === "mebeeb"),
    "lexer diagnostics in VS Code",
  );
  const diagnostic = vscode.languages.getDiagnostics(document.uri)[0];
  assert.equal(diagnostic.range.start.character, 3);
  await editor.edit((edit) => edit.delete(new vscode.Range(0, 3, 0, 4)));
  await waitFor(
    () => vscode.languages.getDiagnostics(document.uri).length === 0,
    "clearing diagnostics after an unsaved edit",
  );
  console.log("mebeeb VS Code integration: activation, diagnostic and edit passed");
}

module.exports = { run };
