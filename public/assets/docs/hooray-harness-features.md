# Hooray Harness: the feature tour

**An AI coding workspace that connects conversation, project knowledge, and ticket-to-PR delivery.**

Hooray Harness is a personal AI agent harness built with Elixir, Jido.AI, and Phoenix LiveView. Bring a local model, a hosted API, or a ChatGPT subscription; work through the browser, terminal, or scripts; and move from a question to a plan, an implementation, and a pull request without switching agent systems.

Its distinguishing feature is the combination: interactive coding, persistent sessions, durable memory, parallel specialists, and an inspectable delivery workflow in one self-hosted application.

[Get started](../README.md#quick-start) · [Choose a model](guide/configuration.md#llm-providers) · [Explore runs](runs.md) · [Explore Dev Pulse](pulse.md)

> This tour covers capabilities present in version 3.13.0, reviewed at revision `8b7552f43`. Some are opt-in, a few are experiments, and others depend on deployment, model support, or external services. Important boundaries are called out below; this is a capability inventory, not a claim that every integration has been validated against a live service.

## At a glance

| Capability | What it gives you |
| --- | --- |
| **Web, terminal, and scripting** | A LiveView workspace, a terminal UI, and streaming or JSON headless output. |
| **Shared, persistent conversations** | Resume project sessions and use the web and connected TUIs on the same conversation. |
| **Your choice of models** | Local inference, OpenAI-compatible gateways, native Anthropic, ChatGPT subscription sign-in, and an optional Claude Code backend. |
| **Coding tools with visibility** | File operations, search, commands, Git, pull requests, verification, and expandable tool traces. |
| **Roundtable** | Several agents talk an idea through with you, vote, and turn the result into tickets or a plan. |
| **Ticket-to-PR automation** | A work loop that coordinates implementation, checks, commits, review, and publication, for one ticket or a chain of them. |
| **Parallel specialists** | Hand tasks to teammates with roles and separate contexts, ask for an opinion, and inspect their work. |
| **Games and 3D assets** | Blender and Godot tools with checks, and a page to view a run's renders, movies, and sound. |
| **Persistent knowledge** | Workspace-scoped memory and a running scratchpad, plus context inspection and compaction for longer-running work. |
| **Personas and extensions** | Role-specific permissions, reusable skills, Claude-format plugins, and MCP tools. |
| **Safety controls** | Approval policies, trusted folders, workspace boundaries, and deployment-dependent sandboxing. |
| **Project organization** | A project-aware ticket board, conversational ticket drafting, and a persistent notepad. |
| **Dev Pulse** | An optional activity-to-weekly-brief pipeline for teams and developers. |
| **Self-hosted operations** | Guided setup, database-backed settings, encrypted configuration transfer, diagnostics, backups, and release tooling. |

## One runtime, several ways to work

```mermaid
flowchart TB
    Web["Web workspace"] --> Sessions["Persistent project sessions"]
    TUI["Connected terminal UIs"] --> Sessions
    Scripts["Headless CLI and scripts"] -->|"App running"| OneShot["One-shot app session"]
    Scripts -->|"No app or local mode"| Local["One-shot local session"]
    OneShot --> Runtime["Agent runtime"]
    Local --> Runtime
    Sessions --> Runtime
    Runtime --> Models["Local or hosted models"]
    Runtime --> Tools["Files, commands, Git, browser, MCP"]
    Runtime <--> Memory["Workspace knowledge and context"]
    Runtime --> Work["Work loops and teammates"]
```

The browser and connected terminal clients can share a live session. Headless commands provide a script-friendly entry point that opens a separate one-shot session. The desktop shell packages the web experience with local services rather than introducing a different agent workflow. [1] [2]

## 1. Work where you are

### A browser workspace built for agent work

- **Streaming conversation:** watch the answer, exposed thinking, and tool activity as they arrive.
- **Inspectable actions:** expand tool calls and results, including file-write diffs, instead of receiving only a final summary.
- **Task progress:** see the agent's checklist and completion status alongside its work.
- **Conversation controls:** pause, resume, stop, retry, and manage queued messages.
- **Session management:** find, reopen, rename, and delete saved conversations.
- **Context visibility:** inspect the active context, token fill, cache usage, and estimated cost; edit eligible nonsystem context messages.
- **Rich input:** reference workspace files, attach images and other files with a picker, paste, or drag-and-drop, and dictate into the composer where browser speech recognition is available.
- **Home-screen app:** add the web UI to a phone's home screen (PWA) and it opens as an app of its own. It still needs the running harness.
- **Themes:** pick one look for the whole harness, web and terminal, in `/settings` or with `/theme`.
- **Code page:** read a branch's files at `/code`, comment to a session, edit, and commit. Its **workbench**, a prompt line that asks the agent or runs commands in the checkout, is an experiment: it is off by default and may be removed.

Images require a vision-capable model. Dictation depends on browser support and a secure context such as HTTPS or localhost. Usage and cost figures are estimates, not a provider billing statement. [1] [3] [15]

### A terminal UI that belongs to the same workspace

Launch `hooray` from a project directory to work on that project. Continue its latest conversation, select a saved session, search the transcript, switch personas, and inspect or steer teammates with keyboard controls.

When the app is running, the TUI connects as an authenticated client: the web UI and multiple TUIs can watch and contribute to the same conversation. Closing those clients does not stop the server-side conversation. Without a running app, the TUI can run its chats locally. [1] [4]

### A scriptable agent

Use `hooray -p` for one-shot tasks in scripts, hooks, or CI:

```sh
hooray -p "Summarize the last commit"
hooray -p "Review this project" --output-format json
```

The CLI supports stdin prompts, streaming text, structured JSON, verbose tool steps on stderr, explicit model selection, and exit statuses for automation. Headless sessions are temporary by default, with an option to keep them. [1] [4]

### A desktop option

A Tauri shell opens the existing host app when configured, or starts its own bundled services. Source builds produce an Ubuntu AppImage or a macOS app and disk image for Intel or Apple silicon. There are no prebuilt downloads or updater, and macOS builds lack a Developer ID signature and notarization. Browser/web tools still need Docker, and the desktop security profile differs from the standard host deployment. [2]

## 2. Bring your own intelligence

Hooray Harness supports several ways to supply a model:

| Connection | Examples and purpose |
| --- | --- |
| **OpenAI-compatible endpoint** | Local llama.cpp inference or compatible hosted gateways. |
| **Native Anthropic provider** | Claude through the Anthropic Messages API. |
| **ChatGPT subscription** | Sign in through the `openai_codex` provider rather than supplying an API key. |
| **Claude Code backend** (off by default) | `claude-code/*` models run the `claude` CLI on your Claude subscription, for chats and work runs. |

Configure providers and models through setup and settings. Discover models from configured providers and select reasoning-effort variants where supported. Separate model choices let workloads such as Pulse interpretation use their own configured model. [5] [13]

**Local inference is a first-class option, not a requirement.** Provider features, image support, reasoning controls, latency, and rate limits vary. ChatGPT subscription limits still apply.

**A Claude subscription works only through the Claude Code backend.** It is not an Anthropic API credential, so the native Anthropic provider still needs an API key. The backend runs Anthropic's own `claude` program, which must be installed; turn it on in [Settings](guide/configuration.md#settings), under Models. Hooray's [tool-call decisions](#8-put-boundaries-around-agent-actions) apply to those chats too. [5]

## 3. Turn intent into a project plan

### Project-aware from the first prompt

A session remembers its workspace. Project guidance from `AGENTS.md`, `CLAUDE.md`, and `.hooray/instructions.md` joins the agent's instructions. Workspace tools operate within configured filesystem boundaries, and a session whose project is unavailable refuses to silently work in a different repository. [1] [6]

### Roles with different responsibilities

Personas bundle instructions, tools, skills, permissions, and presentation. The shipped ones:

| Kind of work | Personas |
| --- | --- |
| **Build** | `elixir` (the default for new chats), `node`, `frontend` |
| **Plan and look things up** | `plan`, `research`, `tickets`, `librarian` |
| **Games and 3D** | `godot`, `blender` |
| **Team roles** | `team_lead`, `principal_architect`, `reviewer`, `backend_dev`, `frontend_dev`, `infra_dev`, `dba`, `devils_advocate`, `art_director` |
| **Learn** | `tutor`, `coach` |

Create or customize personas, and switch roles within an existing session. An agent can also recommend a persona that fits the request and switch the chat to it: the conversation and the permission mode stay, and the task goes on with the new role's prompt and tools. A work run is not offered this; its persona is chosen before it starts.

This supports a deliberate handoff: research the question, write a plan, then move to a role allowed to implement it. A planning persona does not need the same execution permissions as a coding persona. [6]

### A roundtable before you commit to an idea

A new chat can be a **roundtable**: several agents, each a seat with its own persona, model, and context, talk your idea through. Seats can read the repository and look things up, but none of them edits files.

- **Agreement:** each voter says whether it agrees, objects, or is undecided about the current proposal. The talk ends when all or most agree, when you end it, or in a vote after a round limit (5 by default).
- **Sitting back:** let the seats go on without you. What they had to guess about your wishes is listed with the result.
- **The librarian:** a seat with no vote that answers questions, with sources, when a seat or you ask it.
- **From result to work:** draft tickets from the result, edit them, and create them with or without starting work; or open a chat that writes a plan. A split vote is shown as split.

**Every round costs one model turn per voter**, plus the librarian's answers and a ballot each in a vote. Nothing caps the spending when you choose no round limit. The seats share the app's model slots, and web search needs its own setup (see [section 7](#web-research-and-browser-interaction)). [16]

### A board and notepad connected to execution

- **Project-scoped board:** inspect tickets by status and filter by epic.
- **Dependency-aware work:** blocked status reflects ticket dependencies rather than a freely editable label.
- **Conversational drafting:** turn a request into a ticket draft and review it before creation.
- **Persistent notepad:** save typed or dictated thoughts, then send a thought into ticket drafting.
- **Run from the board:** start a ticket's work workflow from its project context.

Ticket operations integrate with [beadwork](https://github.com/jallum/beadwork), the repository-backed tracker used by the harness. [7]

## 4. Move from a ticket to a pull request

The self-driving work loop gives delivery an explicit sequence rather than treating a successful agent reply as a finished change.

```mermaid
flowchart TD
    Ticket["Ticket"] --> Checkout["Prepare branch and worktree"]
    Checkout --> Recall["Recall relevant knowledge"]
    Recall --> Implement["Implement the task"]
    Implement --> Verify["Run verification plan"]
    Verify -->|"Repairable failure, within budget"| Implement
    Verify -->|"Pass, or no checks found"| Commit["Commit changed files"]
    Commit --> Review["Fresh review"]
    Review -->|"Blocker, rounds and checks remain"| Implement
    Review -->|"Approved"| Publish["Push branch and open or update PR"]
    Publish -->|"Checks covered the change"| Finish["Record outcome and close ticket"]
    Publish -->|"No checks, or files none covers"| Human["Leave ticket open for a person"]
    Verify -->|"Budget exhausted"| Stop["Stop and report failure"]
    Review -->|"Not approved, you started the run"| Hold["Stop for you, unpublished"]
    Review -->|"Not approved, dispatched or chained"| PublishOpen["Publish PR with findings or review error"]
    PublishOpen --> Human
```

If the workspace has no configured or detected verification plan, the work loop can still commit and publish. It reports verification as skipped, opens a new pull request as a **draft**, and leaves the ticket open: the change is unverified.

- **Worktree isolation:** run a ticket in its own Git worktree without moving the original checkout.
- **Knowledge recall:** bring relevant retained project knowledge into implementation.
- **Verification feedback:** feed failed checks back to the agent for bounded repair attempts.
- **Fresh review:** use a separate reviewer to evaluate the change and request rework.
- **Publication:** open or update a GitHub PR, subject to permissions. When the review does not approve, or could not run, a run you started stops for you without publishing; a dispatched or chained run publishes with the result in the PR and leaves the ticket open.
- **Notes after publication:** send the ticket another note while its PR is open, and the next run goes on from that PR.
- **Recorded outcomes:** attach progress and results to the ticket and retain useful learning.

You can watch work through its stages and intervene instead of leaving it as an opaque background job. A paused run keeps its work, and a publishing failure pauses the run at that step so it can publish again. Cancelling a run removes its worktree and keeps its branch, so do not count on work it had not committed. [8] [9]

**Checks are configuration, not magic.** The workspace's verification plan controls the checks. For a detected Elixir project without an explicit plan, the work loop runs the full Mix suite in its verification stage, after any focused checks during implementation. When enabled, the browser gate runs for changes to matching web paths or when the changed paths are unknown. A Godot project's browser gate runs after the review approves. No setting turns the review off; the number of rounds is yours to set. Publishing a PR does not merge it. [8]

### Run a list of tickets in order

A **work chain** runs tickets one after another, each as its own run in its own chat. Ask a chat to work an epic (`work_epic`) or a list you name (`work_tasklist`).

- **Stacked pull requests:** each branch starts from the last published one before it, and its PR targets that branch, so it shows only its own changes. You merge them, lowest first.
- **Production mode:** for a project you run like a job, each epic gets a feature branch and each ticket a pull request of at most 500 added lines of app code, one layer each. Slices take light checks; the feature branch takes every check before its pull request to the default branch opens. Off by default: turn it on with the switch on the board. See [the guide](guide/work-loop.md#prototype-and-production-mode).
- **When something goes wrong:** the chain waits out a model provider's outage, up to a limit. It pauses on failed work and, unless you chose otherwise, on a review that did not approve.
- **Limits:** token and time limits stop a chain between tickets. Neither is set by default.
- **Closed is not merged:** a ticket whose blocker is closed but not yet merged waits, unless you start it from the blocker's branch.

### Carry on after a deploy

A deploy asks busy chats and runs to stop at their next tool boundary and waits for them, up to a minute by default. After the restart, the chats it interrupted continue and work runs go on in their worktrees. A chat cut off by a crash instead waits for you to resume it. [8]

## 5. Scale out without losing visibility

### Delegate to specialists

A chat can hand focused tasks to teammates. Each teammate has its own conversation context and can use the parent persona, a team role such as `backend_dev` or `dba`, or a loaded plugin's specialist agent. A work run's agent has the same team, inside the run's worktree.

```mermaid
flowchart TB
    Parent["Your chat and task"] --> Research["Research member"]
    Parent --> Code["Implementation member"]
    Parent --> Review["Review member"]
    Research --> Result["Findings returned to parent"]
    Code --> Result
    Review --> Result
    Gate["Configured model-slot gate"] -.-> Research
    Gate -.-> Code
    Gate -.-> Review
```

- Up to **five concurrent teammates per chat**, with no nested teammates.
- Same-turn delegations can run in parallel when model capacity allows.
- Inspect a teammate's task, history, prompt, context, state, and latest tool.
- Steer or stop a teammate from the web UI or TUI; open it as a full chat.
- Keep teammate state and tools across application restarts.

The team can do more than take tasks:

- **Lanes:** name the files a teammate may write. The file tools refuse a path outside its lane, and two writers with overlapping lanes do not work at once. Shell commands cannot be confined this way, so files they changed outside the lane are reported afterwards.
- **Consult:** ask a role for one read-only opinion on a question and the change so far.
- **Challenge:** before a decision that is costly to undo, a devil's advocate objects and the team votes on the objection. A tie keeps the decision. The outcome guides the agent; code does not enforce it.
- **The team lead's check:** when a role teammate changed files, a fresh `team_lead` compares the change with its task. The agent decides what to do with the findings.
- **Messages and the log:** teammates can send each other notes. The chat keeps a log of starts, messages, votes, and endings.

Teammates have separate contexts, **not separate workspaces**: they normally share one working folder, so give each writer its own lane. The default single model slot serializes inference; increasing team size alone does not create model throughput. New chats start with their team on by default; the per-chat switch can turn it off. [The team guide](guide/team.md) has the details. [9]

### Dispatch background ticket work

The dispatcher can select eligible ready tickets by label and priority and start a run for each, every run a chat of its own; `/runs` shows the active and recent runs. Configure concurrency and model slots, dispatch immediately or on a schedule, and pause, resume, guide, or cancel runs: from `/runs`, or in the run's chat, whose team tab shows its reviewers.

Background dispatch starts **off**. Turning dispatch off prevents new runs; it does not stop work already underway. [9]

### Make games and 3D assets

The `blender` persona writes each asset as a script, and its tool builds, measures, renders, and exports it. It can also produce a whole scene as a `.blend` file and a movie. The `godot` persona builds the game around the exported assets, with gates for tests, a smoke run, browser play, and export. Both work without a display, and each needs its toolchain installed once (`just setup blender`, `just setup godot`).

The checks measure an asset; they do not judge how it looks or how a game feels to play. [The asset guide](guide/assets.md) covers setup, GPU rendering, and the limits. [17]

### Look at what a run made

Pictures and movies that a tool result names show under it in the run's chat. The run's **media** link on `/runs` opens a page with its movies, sound, frames, and render sheets, and can play two movies side by side. The files are the worktree's own, so they are gone once it is removed. The page follows no links and has [a size limit for each kind of file](../lib/hooray_harness/work/runs/media_file.ex). Any chat also plays the sound files of its workspace that a message or reply names. [17]

## 6. Keep knowledge beyond a context window

Hooray Harness separates the working conversation from durable project knowledge.

```mermaid
flowchart LR
    Session["Active conversation"] --> Context["Inspectable working context"]
    Context --> Compact["Compaction pipeline"]
    Compact --> Continued["Smaller context for continued work"]
    Compact -->|"Summary available and shared memory configured"| Archive["Summary in the shared sessions wing"]
    Session --> Save["Remember or checkpoint knowledge"]
    Save --> Memory["Workspace-scoped durable memory"]
    Memory --> Recall["Search and recall on later tasks"]
    Recall --> Session
```

- **Memory tools:** search, remember, and checkpoint knowledge through the mempalace integration.
- **Workspace scoping:** recall project-relevant knowledge rather than treating every repository as one undifferentiated memory.
- **Scratchpad:** each workspace keeps one set of running notes (in flight, decided, next, gotchas) that every prompt carries. A model rewrites it when a ticket is done, a session ends, or a chat compacts; you can edit it or turn it off in `/settings`.
- **Compaction:** reduce context with output elision, duplicate-read removal, and summarization strategies.
- **Manual and automatic control:** compact long conversations and inspect what remains in their context.
- **Context curation (off by default):** send the model a selected view of a long chat while the full history stays stored, with a `recall` tool to read back what was left out.
- **Evaluation tooling:** compare compaction strategies and measure information retention.

Compaction is lossy. Deliberately retained project knowledge is separate from the compaction summaries that can be saved to the shared `sessions` wing, in a room named for the workspace. Neither path guarantees that every fact from a conversation will survive.

Curation deletes nothing, but the model does not always know that a left-out message holds what it needs. In the project's own small evaluations it still missed facts, so it stays [off by default](context-curation.md#is-it-on-by-default). [10]

## 7. Extend the harness instead of replacing it

### A practical built-in toolset

The agent can work with workspace files, search, allowlisted commands, Git and GitHub PRs, tickets, verification, memory, checklists, and delegated agents. Tools can be loaded on demand instead of placing every schema in every prompt. [11]

### MCP connections

Connect external tools through **stdio, streamable HTTP, or SSE** MCP servers. The client supports tool-schema discovery, credential handling, OAuth discovery and registration, PKCE, token refresh, and an authentication retry.

The web-tools service also exposes fetch and browser capabilities through a bearer-authenticated MCP endpoint. MCP support is an extension mechanism; it does not mean every third-party server is preconfigured or verified. [11]

### Plugins, skills, agents, and hooks

Load Claude-format marketplace plugins and enable them for a workspace. Plugins can contribute reusable skills and specialist agents; supported command hooks connect selected lifecycle events to executable behavior.

Plugin activation and full skill bodies are loaded lazily. Executable plugin installation is trust-gated. Compatibility is scoped to the implemented plugin features, not a blanket claim of Claude Code parity. [11]

### Web research and browser interaction

Fetch a page for focused research, or navigate a real browser and inspect an accessibility snapshot before clicking or typing. Web extraction uses a separate model, with page content treated as untrusted input. Host approvals and persona permissions apply, and browser typing refuses detected secret-like input.

**Web search is off by default.** `HOORAY_WEB_SEARCH=1` in the env file gives the tool to agents whose persona allows it, and starts a SearXNG search service with the production stack.

Secret detection is best-effort, not a complete data-loss-prevention system. These tools require the web-tools services. [11] [12]

## 8. Put boundaries around agent actions

The harness combines several distinct controls:

| Layer | What it controls |
| --- | --- |
| **Personas and tool permissions** | Which tools a role can use and which actions need approval. |
| **Workspace permission rules** | Persisted approval behavior, including ask and more autonomous modes. |
| **Trusted folders** | Whether project-controlled executable configuration may run. |
| **Filesystem boundaries** | Read roots, write prefixes, and symlink-aware path checks. |
| **Command sandbox** | Bubblewrap on supported Linux hosts; Seatbelt on macOS, with different isolation guarantees. |
| **Commands on the host** | An exact list, written by you in `/settings`, that agents may run outside the sandbox. |
| **Git policy** | Restrictions around dangerous flags and repository operations. |
| **Optional outbound firewall** | Operator-controlled network destinations in supported enforce-mode deployments, with audit records. |
| **Credential storage** | Encryption at rest for managed secrets and a sealed configuration-transfer format. |

**One pipeline decides every tool call**, for Hooray's own agents and Claude Code chats alike. It checks, in order: whether the tool is known, the persona, commands forbidden in every mode, the tool's own rules, hooks, and permissions. The first stage that decides wins, and a refusal names its stage. `/dbg` shows the stages for a chat's last call; [the guide](guide/configuration.md#why-a-tool-call-ran-asked-or-was-refused) explains each.

**A command listed to run on the host has your files and your access.** An agent can call it only with the exact words you listed. If the command, or a file it is known to use, changes after you approved it, a chat you watch asks again. Unattended runs may use only the entries you also allow for them.

These are layered controls, not a promise of perfect isolation. Approved destinations can still receive sensitive data, permissive modes change approval behavior, and desktop/container/development paths do not all provide the same guarantees. Read the [outbound firewall guide](security/outbound-firewall.md) and [desktop limits](desktop.md#limits) for the deployment you use. [12]

**The web UI has no login.** It binds to loopback by default. Keep access restricted to localhost or an appropriately controlled private network; do not expose it as a public multi-user service. This matters especially for Pulse's information about named people. [1] [13]

## 9. See what the system is doing

Visibility extends beyond a final answer:

- **Conversation traces:** streamed tool steps, results, thinking where exposed, and file diffs.
- **Usage feedback:** token counts, cached-input accounting, context fill, and cost estimates.
- **Run visibility:** run stages, waiting-for-model state, and teammate context.
- **Durable runtime traces:** recorded execution events and stall detection.
- **Crash handling:** runtime crash classification and ticket creation with deduplication.
- **Diagnostics:** `hooray doctor` and `just doctor` check configured services and providers.
- **Restricted introspection:** provisionable database views for investigating sessions, context, crashes, and settings.
- **Behavioral evaluation:** prompt, scenario, and compaction evaluation tools for assessing changes to agent behavior.

The runtime dashboard is an operational view, not a dedicated billing dashboard. Introspection requires explicit provisioning and careful access control; do not assume every view is secret-redacted. [3] [9] [14]

## 10. Dev Pulse: turn activity into a weekly picture

Beyond coding tasks, Dev Pulse provides a manager-oriented view of developer and team activity.

```mermaid
flowchart LR
    GitHub["GitHub through gh"] --> Collect["Per-developer source collection"]
    MCP["Jira, Slack, Fellow through MCP"] --> Collect
    Collect --> Store["Stored activity events"]
    Store -->|"Pulse model configured"| Cluster["Weekly theme clustering"]
    Cluster --> Interpret["Developer summaries and team briefs"]
    Interpret --> Team["Team overview"]
    Interpret --> Developer["Developer page"]
    Developer -->|"Slack messaging available"| Draft["User opens and edits a Slack DM draft"]
    Draft --> Confirm["User confirms send"]
    Confirm --> Sent["Slack DM sent"]
```

- **Team overview:** weekly briefs, track counts, team membership, and configurable ordering.
- **Developer view:** work themes, tickets versus estimates, activity by source, evidence-backed sentiment, history, and talking points.
- **Source configuration:** choose repositories, projects, channels, meeting types, and identity mappings.
- **Scheduled collection:** poll sources, deduplicate events, and configure interpretation and retention.
- **Pipeline visibility:** inspect agent health, stages, sources, clusters, and a live log; rerun manually.
- **Persistent pipeline state:** checkpoint developer/source agents to Postgres across restarts.
- **Human-reviewed outreach:** preview the exact Slack message and confirm before sending.

Pulse uses a separately configured interpretation model. Its agent pipeline is opt-in outside development. GitHub is collected through `gh`; the **Jira, Slack, and Fellow MCP adapters are implemented but have not yet been validated against live servers**, according to the runbook. [13]

Pulse reads configured Slack channels, not Slack direct messages, and provides controls over private-channel and sentiment-text collection. Its summaries are inferences, not objective performance assessments: confirm them in conversation before acting. Fellow writes, automatic weekly brief DMs, and off-track alerts are not current features. [13]

## 11. Own the runtime and configuration

Hooray Harness is designed to run on your machine. Production data services use Docker Compose; the host app runs as a systemd user service on Linux or a launchd LaunchAgent on macOS.

- **Guided bootstrap:** configure the toolchain and machine prerequisites, then finish model and project setup in the browser.
- **Database-backed settings:** change providers, feature flags, and tunables in `/settings`; use explicit project or model overrides where supported.
- **Portable configuration:** export a passphrase-sealed configuration file and import selected configuration with destination-key re-encryption. This is configuration transfer, not a chat archive or OAuth-session migration.
- **Pinned development tooling:** use mise and `just` recipes for setup, diagnostics, development, and tests.
- **Operational recovery:** back up the production database and memory; deploy a version or roll back to a previous release.
- **Release automation:** clean-checkout release gates, builds, smoke checks, GitHub release publication, and deployment tooling. The harness's own release tool is separate from a project's ordinary ticket-to-PR workflow.

The repository also includes hermetic fake-model browser tests, a terminal test setup, tagged integration/security checks, and agent evaluation tools. These make the harness testable without requiring every check to call a paid model. [1] [14] [15]

## Pick a starting point

| If you want to… | Start here |
| --- | --- |
| Run the harness | [Quick start](../README.md#quick-start) |
| Work from a terminal or script | [CLI usage](guide/usage.md#on-any-project-hooray) |
| Configure local or hosted inference | [LLM providers](guide/configuration.md#llm-providers) |
| Customize roles | [Personas](guide/personas.md#personas) |
| Add outside tools | [MCP servers](guide/mcp.md#mcp-servers) |
| Reuse plugin skills and agents | [Claude Code plugins](../README.md#claude-code-plugins) |
| Try autonomous ticket delivery | [The work loop](guide/work-loop.md#self-driving-the-work-loop) |
| Talk an idea through with several agents | [Roundtable](guide/roundtable.md) |
| Run an epic or a list of tickets | [Work chains](guide/work-loop.md#work-chains) |
| Work with a team in a chat | [A chat's team](guide/team.md) |
| Dispatch background work | [Runs runbook](runs.md) |
| Make 3D assets and games | [3D assets](guide/assets.md) |
| Understand durable knowledge | [Memory](guide/memory.md#memory) |
| Review network boundaries | [Outbound firewall](security/outbound-firewall.md) |
| Explore developer activity briefs | [Dev Pulse](pulse.md) |
| Build the desktop shell | [Desktop guide](desktop.md) |

---

## Scope and evidence

This is a source-reviewed tour, not a new end-to-end acceptance test. It intentionally distinguishes existing code from live-integration validation, optional automation from defaults, and delivery mechanics from guaranteed outcomes. No runtime checks or live-provider tests were performed to produce it.

The primary boundaries to keep in mind are model-dependent capabilities, source-built desktop packaging, deployment-specific isolation, configurable verification, features that are off by default (the Claude Code backend, web search, context curation, dispatch, and the `/code` workbench), and Pulse's unvalidated MCP adapters. The linked guides carry setup details and operational caveats.

### Sources

These links point to the implementation and maintained guides used for the review. File links follow the checked-out revision.

1. [README: install, plugins, troubleshooting](../README.md), then [the documentation](README.md).
2. [Desktop packaging and limits](desktop.md); [Tauri service launcher](../src-tauri/src/main.rs).
3. [Web chat and input](../lib/hooray_harness_web/live/app_live/chat.ex); [tool-step rendering](../lib/hooray_harness_web/live/app_live/chat/transcript/tool_steps.ex); [usage accounting](../lib/hooray_harness/agent/llm/usage.ex); [the web app](guide/usage.md#the-web-app); [home-screen manifest](../priv/static/manifest.webmanifest); [code page](../lib/hooray_harness_web/live/code_live/).
4. [Remote terminal client](../lib/hooray_harness_cli/remote.ex); [headless client](../lib/hooray_harness_cli/headless.ex); [TUI entry point](../lib/hooray_harness_cli/tui.ex).
5. [Provider implementations](../lib/hooray_harness/agent/llm/kinds/); [model discovery and capabilities](../lib/hooray_harness/agent/llm/models.ex); [Claude Code backend](../lib/hooray_harness/agent/llm/kinds/claude_code.ex); [LLM providers](guide/configuration.md#llm-providers).
6. [Personas](../lib/hooray_harness/agent/persona.ex); [persona schema](../lib/hooray_harness/agent/persona/schema.ex); [project instructions](../lib/hooray_harness/agent/session/instructions.ex); [shipped practices](../priv/practices/); [personas guide](guide/personas.md); [persona recommendation and switching](../lib/hooray_harness/agent/persona/routing.ex).
7. [Project board](../lib/hooray_harness_web/live/app_live/board.ex); [notepad](../lib/hooray_harness_web/live/notepad_live.ex); [ticket tool](../lib/hooray_harness/tools/builtin/project/tickets.ex).
8. [Work-loop guide](guide/work-loop.md); [work-loop steps](../lib/hooray_harness/work/loop.ex); [a run's transitions](../lib/hooray_harness/work/runs/run_agent/machine.ex); [verification step](../lib/hooray_harness/work/loop/steps/verify.ex); [publication and finish](../lib/hooray_harness/work/loop/steps/finish.ex); [work chains](../lib/hooray_harness/work/runs/chain/chain.ex); [restart after a deploy](../lib/hooray_harness/sessions/runtime/server/lifecycle/restart.ex) and [the deploy script](../just/host-deploy.sh).
9. [Runs runbook](runs.md); [a chat's team](guide/team.md); [session delegation](../lib/hooray_harness/sessions/team.ex); [consult, challenge, and messages](../lib/hooray_harness/tools/builtin/team/); [runs and the dispatcher](guide/work-loop.md#runs).
10. [Memory integration](../lib/hooray_harness/agent/memory/remote.ex); [memory guide](guide/memory.md); [scratchpad](../lib/hooray_harness/agent/memory/scratchpad.ex); [context curation](context-curation.md); [compaction pipeline](../lib/hooray_harness/sessions/compaction.ex); [compaction evaluation](evaluation/compaction-eval.md).
11. [Built-in tool registry](../lib/hooray_harness/tools/builtin.ex); [MCP client](../lib/hooray_harness/tools/mcp/client.ex); [plugin support](../lib/hooray_harness/agent/skills/plugins.ex); [web tools](../lib/hooray_harness/tools/builtin/web/); [web search setting](guide/configuration.md#settings).
12. [Tool-call pipeline](../lib/hooray_harness/tools/policy/pipeline.ex); [permission policy](../lib/hooray_harness/tools/policy/permissions.ex); [commands on the host](../lib/hooray_harness/tools/builtin/project/run_on_host.ex); [filesystem sandbox](../lib/hooray_harness/tools/builtin/files/sandbox.ex); [command sandbox](../lib/hooray_harness/tools/policy/safety/sandbox.ex); [outbound firewall guarantees and risks](security/outbound-firewall.md).
13. [Dev Pulse features, setup, privacy, and unvalidated adapters](pulse.md); [pipeline](../lib/hooray_harness/pulse/pipeline.ex).
14. [Runtime tracing](../lib/hooray_harness/sessions/runtime/request/trace.ex); [crash handling](crashes.md); [prompt evaluation](evaluation/prompt-eval.md); [scenario evaluation](evaluation/scenario-eval.md); [introspection views](../priv/repo/migrations/introspection/20261024160000_create_introspection.sql).
15. [Configuration transfer](../lib/hooray_harness/settings/transfer.ex); [settings](../lib/hooray_harness/settings.ex); [flags and their defaults](../lib/hooray_harness/settings/flags.ex); [themes and the workbench flag](guide/configuration.md#settings); [releases](releases.md); [development and verification recipes](../just/dev.just).
16. [Roundtable guide](guide/roundtable.md); [roundtable](../lib/hooray_harness/roundtable.ex); [the talk](../lib/hooray_harness/roundtable/talk.ex); [agreement](../lib/hooray_harness/roundtable/agreement.ex).
17. [Asset guide](guide/assets.md); [Blender tool](../lib/hooray_harness/tools/builtin/project/gamedev/blender.ex); [Godot tool](../lib/hooray_harness/tools/builtin/project/gamedev/godot.ex); [a run's media page](../lib/hooray_harness_web/live/runs_live/media.ex) and [the files it shows](../lib/hooray_harness/work/runs/media.ex).

[1]: ../README.md
[2]: desktop.md
[3]: ../lib/hooray_harness_web/live/app_live/chat.ex
[4]: ../lib/hooray_harness_cli/
[5]: ../lib/hooray_harness/agent/llm/kinds/
[6]: ../lib/hooray_harness/agent/session.ex
[7]: ../lib/hooray_harness_web/live/app_live/board.ex
[8]: ../lib/hooray_harness/work/loop.ex
[9]: runs.md
[10]: ../lib/hooray_harness/agent/memory.ex
[11]: ../lib/hooray_harness/tools/builtin.ex
[12]: security/outbound-firewall.md
[13]: pulse.md
[14]: ../lib/hooray_harness/sessions/runtime/request/trace.ex
[15]: releases.md
[16]: guide/roundtable.md
[17]: guide/assets.md
