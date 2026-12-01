# Inbound webhooks

An inbound webhook endpoint is a URL that an outside system, such as Linear, GitHub or the organisation's own tool, posts events to.
Onbox verifies each delivery with the endpoint's signing secret and logs it.
An enabled `on_webhook` trigger that takes the event wakes the conversations that hold the record it is about.
A conversation holds a record once Onbox pins it there, which it does when the conversation waits on that record.
When the wait has a known date instead, Onbox snoozes the conversation with a note and follows up when the snooze ends.

Only an admin manages endpoints, in Settings, Webhooks, with the webhook endpoint tools, or with the `onbox webhook-endpoints` commands.
A member is refused.

## Endpoints

| Field   | Meaning                                                                                                                             |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Slug    | The name an `on_webhook` trigger gives as its `endpoint`. Lowercase letters, digits and dashes. It cannot be changed.               |
| Source  | The webhook definition it is made from (`linear`, `github`, `ashby`), or custom: a verify config of its own.                        |
| URL     | Unique to the endpoint. Onbox registers nothing in the outside system: paste the URL there yourself. A new endpoint gets a new URL. |
| Secret  | Write-only. Onbox never shows it again, and a new one replaces the old one at once.                                                 |
| Enabled | When off, the URL answers `404` and nothing is stored.                                                                              |

Onbox refuses every delivery until the secret is set.

A webhook definition is a sender Onbox knows: how its deliveries are signed, where its delivery id and event type are, and the event types it sends.
The list of endpoints returns the definitions Onbox provides.
A system definition's verification cannot be changed; a custom endpoint's can.

## Setting one up

| Sender | Where the URL goes                                                                           | Who chooses the secret                                                       |
| ------ | -------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Linear | Linear workspace settings, API, new webhook. Choose the data to send.                        | Linear generates it. Copy it from the webhook in Linear and set it in Onbox. |
| GitHub | Repository or organization settings, Webhooks, add webhook, content type `application/json`. | You do. Generate one in Onbox, then paste the same value in GitHub.          |
| Ashby  | Ashby admin settings, Webhooks, one webhook per event type, with this URL.                   | You do. Generate one in Onbox, then paste the same value in Ashby.           |
| Custom | Your tool posts JSON to the URL.                                                             | You do. Generate one in Onbox and give it to your tool.                      |

From a terminal, the same steps:

```bash
onbox webhook-endpoints create --slug linear --definition linear
pbpaste | onbox webhook-endpoints update linear --secret @-
onbox webhook-endpoints deliveries list linear
```

`--secret @-` reads the secret from standard input (here the macOS clipboard), so it stays out of the shell history and the process list.

To check the setup, send a test event from the sender, such as GitHub's ping or a change in Linear, then open the endpoint in Settings and select Refresh under Recent deliveries.
The event should be listed.
It is Received until Onbox matches it, then Waiting, Dispatched, Held, Skipped or Failed, with a reason.

## Signatures

| Definition | Signature                                                 | Delivery id         | Event type                                                 |
| ---------- | --------------------------------------------------------- | ------------------- | ---------------------------------------------------------- |
| `linear`   | `Linear-Signature`, hex HMAC SHA-256 of the raw body      | `Linear-Delivery`   | `<type>.<action>` from the body, such as `Issue.update`    |
| `github`   | `X-Hub-Signature-256`, `sha256=` and the hex HMAC SHA-256 | `X-GitHub-Delivery` | `<X-GitHub-Event>.<action>`, such as `pull_request.closed` |
| `ashby`    | `Ashby-Signature`, `sha256=` and the hex HMAC SHA-256     | None                | `action` from the body, such as `applicationSubmit`        |

A custom endpoint's `verify` config says how its deliveries are checked:

| Field             | Meaning                                                                                                                                |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| `kind`            | `hmac`: an HMAC SHA-256 signature. `shared_secret`: the secret itself in a header, compared in constant time.                          |
| `signatureHeader` | `hmac`: the header that carries the signature, with an optional `signaturePrefix` such as `sha256=`, and `encoding` `hex` or `base64`. |
| `signedContent`   | `hmac`: what is signed, `{body}` or `{timestamp}.{body}` (the timestamp from a header).                                                |
| `header`          | `shared_secret`: the header that carries the secret, with an optional `prefix` such as `Bearer `.                                      |
| `timestamp`       | Optional: a header or body path, its unit, and a tolerance (five minutes by default). A stale delivery is refused.                     |
| `deliveryId`      | Optional `header`; without one, the hash of the body is the delivery id.                                                               |
| `eventType`       | Optional `parts`, each a header or a body path, joined with `.`.                                                                       |

A delivery whose timestamp is outside the window, such as a Linear `webhookTimestamp` more than five minutes from Onbox's clock, is refused with `401`.
The body must be a JSON object; anything else is refused with `400`.
For Linear and GitHub, a delivery whose body is identical to a stored one is stored once, even under a new delivery id, so a redelivery from the sender adds no row.
An endpoint without a delivery id header also counts two deliveries with the same body as one.

## Deliveries

Settings, Webhooks, an endpoint, Recent deliveries lists what arrived, newest first, for 14 days.
Each row has the event type, the time, a status and a reason.

| Status     | Meaning                                                                                  |
| ---------- | ---------------------------------------------------------------------------------------- |
| Received   | Verified and stored, not matched yet.                                                    |
| Waiting    | A trigger took it, and a conversation waits for its run.                                 |
| Dispatched | A run started on at least one conversation.                                              |
| Held       | A conversation passed its daily ceiling of webhook runs, so a person is asked to look.   |
| Skipped    | No trigger or conversation took it, and the reason says why.                             |
| Failed     | Matching or every wake gave up, or the run failed or was cancelled; the reason says why. |

Only a verified delivery is listed.
A refused one leaves no row, and the sender's own delivery log shows the status Onbox answered:

| Answer | Cause                                                                     |
| ------ | ------------------------------------------------------------------------- |
| `404`  | A wrong URL, a deleted endpoint, or an endpoint that is off.              |
| `401`  | No secret set, a wrong secret, a missing signature, or a stale timestamp. |
| `400`  | A body that is not a JSON object.                                         |
| `429`  | Over the endpoint's limit, 600 deliveries a minute by default.            |

A repeated delivery id is accepted with `200` and stored once.

## Triggers

An `on_webhook` trigger names an endpoint by its slug in `endpoint`.
Older triggers may use `source`, which still works; a file cannot set both.
Settings, Webhooks shows, for each endpoint, the triggers that name it, and lists the triggers whose endpoint does not exist.
A trigger may name an endpoint or a resource definition that does not exist yet.
It waits for them, and Settings marks what is missing.
Write the trigger's `events` and `when` paths from deliveries the endpoint received: the list shows each event type, and `onbox webhook-events get` shows its payload.
Linear, for one, sends `Issue.remove` when an issue is deleted, not `Issue.delete`.
The triggers section of the brain files reference describes the `on_webhook` fields, with an example.
