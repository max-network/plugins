# DRYPDF

Turns your AI into a librarian for your PDFs. The plugin lets your agent search, read,
upload and organize the PDFs stored in your DRYPDF account, and answer from their actual text.

## What's inside

| Component | Purpose |
| --- | --- |
| `drypdf` MCP server (`https://drypdf.com/mcp`) | Keyword and semantic search, full-text reading, upload, download, groups and duplicate detection over your stored PDFs. |
| `drypdf-librarian` skill | Tells the agent to find the right document, read what it says before answering, and keep the collection organized. |

## Sign-in and data

You sign in the first time the agent calls the server, and pick the account (personal or a
team) the connection uses. Every tool is scoped to that account. Searches, and the PDFs you ask
the agent to upload, go to `drypdf.com`. Details are in the [privacy policy](https://drypdf.com/privacy).

## What the tools can do in your name

Most tools search and read your documents. These change your account:

- **Delete**: `delete_document` permanently deletes one document, its text and its search
  entries, only after you name it and confirm. `delete_group` deletes a group; its documents
  stay in the account.
- **Replace a stored file**: `append_pages` adds the pages of other documents to the end of one
  and replaces its stored file with the combined PDF; a photo document's original image is not
  kept.
- **Upload and change documents**: `upload_pdf` adds documents, `rename_document` renames one,
  and the group tools file documents into groups or take them out.
- **Switch accounts**: `switch_account` points the connection at another DRYPDF account you
  belong to, only after you confirm the switch.

No tool sends messages, publishes documents or makes a payment.

## Install

Claude Code:

```
/plugin marketplace add max-network/plugins
/plugin install drypdf@max-network
```

Codex:

```
codex plugin marketplace add max-network/plugins
codex plugin add drypdf@max-network
```

Restart the client after installing. To try it from a checkout first, run
`claude --plugin-dir ./drypdf`.

Any other MCP client:

```json
{
  "mcpServers": {
    "drypdf": { "url": "https://drypdf.com/mcp" }
  }
}
```

## Try it

- "Find the contract that mentions the penalty clause."
- "Upload this PDF and put it in a 'Taxes 2025' group."
- "Which of my documents are duplicates?"

## Layout

```
drypdf/
├── .claude-plugin/              Claude Code manifest and icon
├── .codex-plugin/plugin.json    Codex manifest
├── .mcp.json                    Claude Code MCP config
├── .mcp.codex.json              Codex MCP config
└── skills/drypdf-librarian/SKILL.md
```

More at https://drypdf.com.
