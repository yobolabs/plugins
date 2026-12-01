# First-time setup (once per machine)

Users of this plugin have no local context files and install nothing locally. The only setup is
connecting Claude to the Remix knowledge base (one `claude mcp add`); everything else runs in the lab page. Run this
the first time the skill is used (the Remix knowledge base tools are missing).

A path named in this skill (`_context/…`, `yobo:ad-studio-video` `references/…`, `REVIEW.md` §…) is the document's
source path in the KB: `search` for it and `read_document`, never try to open it as a file (users have no repo).

## 1. The Remix KB connection (read) — no key, sign in once

No one needs keys: the MCP is authenticated through OAuth, and users work in the Claude app, not a terminal. In the **Claude app** (desktop or claude.ai):

1. Settings → **Connectors** → **Add custom connector**.
2. Name: `Remix context`. URL: `https://app.cadraos.com/api/mcp/kb/88204510-bdff-47b3-bb81-daacf90b06fb`.
3. **Advanced settings** → OAuth Client ID: `cadra-claude` (Cadra's pre-registered client for the Claude app,
   `cadra-web/src/extensions/knowledge-bases/client-instructions.ts`).
4. **Add** → **Connect** → sign in with your Cadra account → allow access.

Check: ask Claude to search the Remix knowledge base for "how remix works"; it should cite `HOW-REMIX-WORKS.md`.
Sign-in refused or no results → your Cadra account is not in the org that owns it: ask the owner (one line).
Claude Code in a terminal (rare): `claude mcp add -s user --transport http --client-id cadra-claude-code
--callback-port 33418 remix-context <the URL above>`, then `/mcp` → Authenticate. Never paste a key into a chat.

**Many Claude Code sessions on one Mac (optional).** All sessions share one sign-in, and when several refresh it at the
same moment the sign-in is cancelled for every session. One or two sessions never hit this. With more, use a personal
key instead of the sign-in:

1. In Cadra: Settings → Security → **Personal keys** → create one. It lasts 90 days: make a new one before it expires.
2. Save it in a file only you can read: `mkdir -p ~/.config/claude-kb && chmod 700 ~/.config/claude-kb`, put the key
   in `~/.config/claude-kb/key` with an editor, then `chmod 600 ~/.config/claude-kb/key`.
3. Create `~/.config/claude-kb/headers.sh` (then `chmod 700` it):
   ```sh
   #!/bin/sh
   printf '{"Authorization":"Bearer %s"}\n' "$(cat "$HOME/.config/claude-kb/key")"
   ```
4. Replace the server: `claude mcp remove remix-context -s user`, then
   `claude mcp add-json -s user remix-context '{"type":"http","url":"<the URL above>","headersHelper":"'"$HOME"'/.config/claude-kb/headers.sh"}'`.

Check: `claude mcp list` shows `remix-context … ✔ Connected`.

**Auto KB push (hook).** `hooks/remix-kb-push.mjs` runs on every prompt: on remix work (keyword in the prompt, or
`remix` in the cwd) it queries the Remix KB REST route and adds the top 3 docs to context as "Remix KB (auto, read
before answering)". It needs a local key proxy route (`REMIX_KB_BASE`, default the `cadra-prod-yobo` route on the
local key proxy); without one it stays silent. Off: `REMIX_KB_HOOK=0`. Log: `~/.claude/logs/remix-kb-push.log`.
The hits are a pointer, not the answer: `read_document` the doc before acting on it.

## 2. The team lab

Nothing to install. https://remix-lab.yobolabs.ai signs you in with Yobo Connect (team email domains only).
If it says your email is not a team email, sign in with your company account.

## 3. End-to-end signup entries

- A signup that starts from a reel link goes straight to remix and runs no onboarding research (no brand snapshot, no product save).
- To test onboarding product saving, sign up with the merchant's own business handle for a shop that sells physical products. A software brand saves no products.

## 4. Dev test rigs

- The dev gateway refuses foreign media URLs. Prove photo paths with a stored-attachment rig: copy a stored dev JPEG and forward the remix tap. Name the rig in the proof line. Copy the object under the new attachment uuid, not the source URL.
- A re-tapped consumed go token cannot re-post the go ask. A fresh go needs a new sheet.

## 5. Test logins

- A test login must not be linked to a real phone number. Check the linked identity before any remix run; a run from a linked login can message a real merchant.
- Dev public registration is disabled, so a test login needs an admin to create it.
