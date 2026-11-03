const path = require("node:path");
const vscode = require("vscode");
const { LanguageClient } = require("vscode-languageclient/node");

let client;

async function activate(context) {
  // This development extension lives inside the Python repository. Launch
  // that repository's venv directly, without depending on VS Code's PATH.
  const root = path.resolve(context.extensionPath, "../..");
  const python = process.platform === "win32"
    ? path.join(root, ".venv", "Scripts", "python.exe")
    : path.join(root, ".venv", "bin", "python");
  const output = vscode.window.createOutputChannel("mebeeb Language Server");
  context.subscriptions.push(output);
  output.appendLine(`Starting ${python} -m mebeeb.lsp (cwd: ${root})`);

  client = new LanguageClient(
    "mebeeb",
    "mebeeb Language Server",
    { command: python, args: ["-m", "mebeeb.lsp"], options: { cwd: root } },
    {
      outputChannel: output,
      documentSelector: [
        { scheme: "file", language: "mebeeb" },
        { scheme: "untitled", language: "mebeeb" },
      ],
    },
  );
  try {
    await client.start();
    output.appendLine("mebeeb language server is ready");
  } catch (error) {
    output.appendLine(String(error));
    output.show(true);
    vscode.window.showErrorMessage(
      "mebeeb: language server failed to start. See Output → mebeeb Language Server.",
    );
    throw error;
  }
}

async function deactivate() {
  if (client) {
    await client.stop();
    client = undefined;
  }
}

module.exports = { activate, deactivate };
