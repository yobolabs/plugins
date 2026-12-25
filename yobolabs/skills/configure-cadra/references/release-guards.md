# Release guard and tool copies

Read when a release is refused by a guard (for example `footprint_grew` or `si_growth`), before removing an app-side copy of a tool text or schema, and before adding a tool row copied from a sibling.

## Release guard and tool copies

- A release refused with `footprint_grew` keeps the guard on. In the same cut, drop text whose fact a tool result already serves (check the live result first), then cut again. An exception id is only for growth with no such offset.
  - The footprint guard checks root size (si) and net served chars separately: a cut whose root grows is refused as si_growth even when net served chars fall. Shrinking a skill description or tool text does not offset root growth; trim the root itself to at most the deployed release's si, or ask the owner for the exception.
  - The footprint guard measures against the deployed release, not the cut's base. Build the new text from the served release's text and cut from it; to keep an older base, roll the pointer back to it first (rollback needs no gate on dev).
  - The footprint guard measures served config text only: a removal in code never offsets growth, and a footprintReason passes only when it starts with "sean-exception <minute>". Offset in the same cut's config text, or ask the owner for the exception.
- Before removing an app-side copy of a tool's description or parameter schema, diff it against the live Cadra tool row (requestBody/schema and text). Port anything the app copy has that the row lacks into the row first (function into requestBody, how-to into the role's reference doc), then delete the app copy. Cadra's requestBody is a whitelist: a parameter only the app copy names never reaches the tool.
- A new tool row copies endpoint, method and implementation from a sibling tool on the same belt, and one tool call proves it before any proof rig. An empty endpoint posts to a registry validator and returns 422 "name, implementation, orgId Required", not the app's answer.
  - Rename every tool-name field in the copy (endpoint name, id, bodyTemplate.tool): a copied bodyTemplate tool name sends the new tool's calls to the sibling's handler. Read the new tool_version back (endpoint, method, bodyTemplate) before the cut.
