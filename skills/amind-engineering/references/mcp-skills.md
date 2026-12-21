# Checking skills from MCP servers

Reviewed December 21, 2026. Use this for a Claude Code rollout. Other clients, including Codex, require their own evidence.

The [November 24 beta](https://claude.com/changelog/mcp-servers-now-deliver-skills) preceded [general availability on December 18](https://claude.com/changelog/skills-from-mcp-servers-are-generally-available). An active tool connection does not establish whether the server can supply skills. A server can change what it supplies. Record the source, revision and observed session behavior before expanding access.

## Check the two paths separately

For interactive local sessions using `/login`, confirm the [current client requirements](https://code.claude.com/docs/en/mcp#mcp-skills-default-change), including eligible models, roles, organization restrictions and the actual endpoint. The reviewed minimum client is 2.1.331 for server skills and 2.1.347 for connector skills.

| Path | When reviewing access | To retain an organization hold |
|---|---|---|
| Claude.ai connector | Verify the organization’s Plugins and skills setting, connector setting and applicable role | Ask the Owner to check **Keep disabled**. If unavailable, confirm applicability separately. |
| Direct or plugin server | Check managed `disableDirectMcpSkills` and its effective source | Confirm an explicit `true` in effective managed policy. Verify scope across other sign-ins. |

The individual Pro, Max and Ultra plans default to on. Team and Enterprise default to off with an organization opt-in. A change was announced for eligible members on January 21, 2027. Exceptions include certain compliance settings. Verify again at rollout. The helper flags dates beyond the review, including that projected switch. Do not apply this matrix to cloud providers, gateways, noninteractive or SDK sessions.

## Replay a supplied observation

Run from this skill directory with Python 3.9 or later. The [example](../assets/mcp-skill-check.json) is synthetic.

```bash
python3 scripts/mcp_skill_audit.py assets/mcp-skill-check.json
```

Copy the example, select a server path and set `goal` to `use` or `keep_off`. Mark eligibility confirmed only after checking prerequisites. Use `unknown` when evidence is missing. Record `observed_skill` as `loaded`, `blocked` or `untested`. For a hold, test both paths separately and retain the corresponding records. A consistent record verifies only the supplied values for that session. The helper changes no settings and makes no requests.

Exit 0 indicates consistent evidence, 1 identifies items to review and 2 reports invalid input. On an unexpected load or missing approval, stop expansion and return to the last verified configuration under the customer's change procedure.
