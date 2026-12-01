# Onbox key concepts

Use these words with the person, the same way every time.

## The people around a conversation

- **The Onbox agent**: the organisation's agent, called Onbox unless an admin renamed it. It answers customers. The emails it sends, and its drafts a teammate sends unchanged, are signed with its name and "AI assistant" in the customer's language; this cannot be turned off.
- **The customer**: the outside person on the conversation, such as the sender of an email or a website visitor. Say "customer", not "sender" or "contact".
- **A teammate**: a member of the organisation.
- **The inbox**: where conversations arrive. A **shared inbox** is the team's (the support inbox); a **private inbox** is one person's mailbox.

## The brain

The brain is everything the Onbox agent knows and follows, kept as files in a versioned repository. There are two scopes:

- **org**: the organisation's brain, shared by everyone. It wins when the two disagree on the same point.
- **user**: one member's own preferences, applied where the org brain is silent.

What it holds:

| Thing                | Where                       | What it is                                                                                      |
| -------------------- | --------------------------- | ----------------------------------------------------------------------------------------------- |
| Context map          | `AGENTS.md`                 | Who the company is, its conventions, its sources. The `# Team` section lists members and roles. |
| Skills               | `skills/<slug>/SKILL.md`    | Procedures the Onbox agent follows, for example how to handle a refund request.                 |
| Memories             | `memory/<type>_<slug>.md`   | Facts and corrections: feedback, a customer's case, a person or company, how a tool is reached. |
| Knowledge entries    | `memory/kb_<slug>.md`       | Sourced answers the company gives customers: features, limits, policies, prices.                |
| Triggers             | `triggers/<slug>.md`        | What starts a run: a new message on an inbox, or a schedule.                                    |
| Tool policy          | `policies/tools.md`         | The tool calls the Onbox agent may make alone, and the ones that wait for a person.             |
| Communication policy | `policies/communication.md` | What a message to a customer must never do.                                                     |

Use the definitions in [section 7 of the setup skill](../SKILL.md#7-the-brain-build-what-it-does-and-what-to-show-while-it-runs) when you first tell the person what Onbox saved. A **policy** is a rule about what is allowed.

The brain build reads the inbox history and writes skills and memories. Once the setup is complete, a change to the org brain is an **Onbox improvement** (a brain proposal): one an admin stated themselves applies at once, and any other waits for an admin to accept or decline it.

## Pending actions

A pending action is a call the Onbox agent wanted to make (send a reply, issue a refund, create a ticket) that waits for a person. Each one carries a reason; `reasonInWords` says it in plain words:

| Reason             | Meaning                                                        |
| ------------------ | -------------------------------------------------------------- |
| `ask`              | This tool is set to ask before it runs.                        |
| `auto_forbidden`   | A rule of the organisation forbids this call without a person. |
| `auto_not_covered` | No rule of the organisation covers this call, so it waits.     |
| `auto_unavailable` | The check that judges calls could not decide, so it waits.     |
| none               | The Onbox agent proposed it for approval on its own.           |

A person approves, changes or discards it. A failed one can be approved again to retry.

## Asking, escalating, my inbox

- **Asking**: the Onbox agent asks a teammate for an answer or an approval and keeps the conversation.
- **Escalating**: the Onbox agent gives the conversation to a person and stops working on it. The person named in the brain comes first, then the inbox's fallback.
- **Assigning**: a conversation has one assignee, the Onbox agent, a person, or nobody. Your agent assigns a person or nobody with `update_conversations`.
- **Delegating**: to have the Onbox agent handle conversations, delegate them with `delegate_conversations`, with an instruction or none. It is what a person does in the app by mentioning Onbox, and the outcome comes back in My inbox. It counts toward the plan, because Onbox works on it in a run; approving, editing or discarding what Onbox proposed does not.
- **My inbox**: the conversations that need this person, each with why it is there: a draft to send, an action to approve, an escalation, a request, a customer reply, something the Onbox agent has not handled, a mention by a teammate.
- **A comment**: an internal note on a conversation. It never reaches the customer.

Say "escalate" only for giving the conversation to a person. Asking a teammate is "asking", not escalating.
