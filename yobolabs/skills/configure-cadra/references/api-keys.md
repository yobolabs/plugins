# API keys, sign-ins and provider keys

Read before minting, using or revoking a Cadra API key, on a 401 `INVALID_API_KEY` or a 403 PLAN_LIMIT on a key, when a service user needs its own key, and before judging which provider key an environment uses.

## Builder API keys

- **Dev test keys (agents lead decision):** minted only through the CadraOS API Keys page (the key-create route in cadra-web `src/server/api/root.ts`, `apiKeysRouterConfig`, hashed and audited). Never by direct DB write. The worker mints from its own cmux browser login, with the smallest role that has the verbs it needs. It revokes the key on the same page when the step ends. The key name carries the worker, the purpose and the date. No scripted mint route exists; revisit only if a scripted mint is needed three times, which then needs its own card.
  **Check the host exactly:** `location.host === 'app-dev.cadraos.com'`, never a prefix or `startsWith` (a prefix check minted a Yobo dev key on `app-dev.yobolabs.ai`). Revoke a stray key on that app's API Keys page (audit trail), never by DB.

- **Keys are full org admin.** The Cadra API Keys page offers no smaller role, so a minted key can do everything in its org. Mint, use and revoke it in one step.
  - Mint from a cmux tab with an async XHR that stores status and body on `window`, then read it with a second eval straight into a mode-600 file. A sync XHR inside `browser eval` times out while the server still creates the key, and a lost response leaves a live key whose secret is gone: give every minted key a 1 h expiry.
  - After revoking a scripted dev key, read api_keys.revoked_at for its id from the DB before reporting done; a revoke in a finally block can fail silently. Put the revoke in the main path and read it back.
  - Mint a temporary API key from a signed-in session in the same org the key will act for. Check that the revoke path is reachable from that session before minting. A session in another org cannot revoke the key.
    - Switching org on a shared login switches it for every session on that login: switch, mint, verify and switch back in one step, and post the other lanes on that login first.

- **A UI-minted dev API key is org-admin.** It has no scope picker, and it cannot read prompts (`prompt:read` missing, prompt reads return 403). Revoke it on the API Keys page when the read job ends.

- A 401 `INVALID_API_KEY` on a key copied from the dialog usually means the copied text is not the secret: check that the sha256 of the copied value equals the stored key hash before anything else.

- A new org on the Free plan holds one API key; a second key is refused 403 PLAN_LIMIT. A dev test org that needs a second key gets a price-0 plan first (Back Office Org Subscriptions, assign plan), recorded with its undo. An org with no provider row cannot run an agent when the environment has no platform models: check both before planning a run in a new org.

## Service users

- A Copilot Auto-Key is minted by GET /api/v1/copilot/auth for the signed-in user only, and admins cannot set another user's password. A service user that needs its own key gets its own sign-in (an invite it accepts, or an SSO identity) before the key is due; otherwise the key is the operator account's, recorded as that actor, and swapped later.

## Provider keys

- Provider row names lie. Check key identity by the key's hash prefix from the key endpoint, never by row name. Dev and prod never share a key.
