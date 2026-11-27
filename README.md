# Max Network plugins

A plugin marketplace for [Claude Code](https://claude.com/claude-code) and Codex. Each plugin
lives in its own folder, bundles a hosted MCP server with one or more skills, and has its own
README.

| Plugin | Folder | What it does |
| --- | --- | --- |
| `legal-research` | [`legal/`](legal/README.md) | Answers legal questions from primary law and case law, with citations, and helps patients act on healthcare disputes. |
| `dry-codes` | [`dry-codes/`](dry-codes/README.md) | Finds existing code and docs to reuse before the agent writes new code, and catches near-duplicates. |
| `drypdf` | [`drypdf/`](drypdf/README.md) | Searches, reads, uploads and organizes the PDFs in your DRYPDF account. |
| `chess` | [`chess/`](chess/README.md) | Plays chess on an interactive board against Stockfish, the model or people in a live lobby, then explains the game. |
| `scribe` | [`scribe/`](scribe/README.md) | Turns what a patient describes, or a clinical document, into structured records someone checks before anything is saved. |
| `kallikrat` | [`kallikrat/`](kallikrat/README.md) | Draws and edits construction plans as IFC models, shows them in 3D, records what was built differently and issues revisions. |

## Install

Claude Code:

```
/plugin marketplace add max-network/plugins
/plugin install <plugin>@max-network
```

Codex:

```
codex plugin marketplace add max-network/plugins
codex plugin add <plugin>@max-network
```

Replace `<plugin>` with `legal-research`, `dry-codes`, `drypdf`, `chess`, `scribe` or `kallikrat`, then restart the client.

## Layout

```
.claude-plugin/marketplace.json     Claude Code marketplace
.agents/plugins/marketplace.json    Codex marketplace
legal/                              one plugin per folder
dry-codes/
drypdf/
chess/
scribe/
kallikrat/
```

Every plugin folder holds `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.mcp.json`,
`.mcp.codex.json` and `skills/`. Each folder is a self-contained plugin, so point a directory
submission or `claude --plugin-dir` at the plugin folder, never the repo root.

Both marketplace files are edited directly in this repo. When you add, rename or describe a
plugin, update its entry in both files alongside its folder, keep each entry's `name` and
category in step with the folder's `plugin.json` files, and run `claude plugin validate .`
before you push.

A private marketplace references these folders via `git-subdir`, so treat a folder name as part
of its public address and do not rename one casually.

## OpenAI plugin directory

ChatGPT and Codex share one public plugin directory, which takes a ZIP upload. Build it from a
plugin folder:

```bash
python scripts/package_openai.py legal     # -> dist/legal-research-<version>.zip
```

The script checks the plugin against the directory's final-submission rules first and writes
nothing if one fails. Bump `version` in `.codex-plugin/plugin.json` before each new upload; MCP
server changes need no new ZIP. Test cases and the demo video URL live in the manifest's
`extensions["com.openai"].review` block; reviewer credentials are entered in the portal only.
