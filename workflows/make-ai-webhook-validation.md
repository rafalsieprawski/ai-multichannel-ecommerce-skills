# Workflow: Real-Time AI Input Validation & Webhook Routing (Make.com)

## Overview
An automated, event-driven pipeline built in **Make.com** that validates user-submitted promotional contest entries in real time before saving or acknowledging them. The workflow prevents spam, keyboard-mash gibberish, and low-quality submissions from entering marketing lists and CRM workflows.

## Architecture Flow

    [Frontend Form Submission (POST JSON)]
                      │
                      ▼
       [1. Make Custom Webhook Trigger]
       (Instant execution on data arrival)
                      │
                      ▼
       [2. OpenAI "Generate a response" module]
       • Receives only the slogan text (no name, e-mail or other personal data)
       • Strict output constraint: "tak" (yes) or "nie" (no)
                      │
                      ▼
             [3. Make Router]
             ┌────────┴──────────────┐
             ▼                       ▼
    [Route 1: "tak"]          [Fallback route: "nie"]
    answer matches tak        everything that did not pass
    AND consent = true        route 1 (no consent, "nie",
             │                unexpected answer)
             ▼                       │
    [Webhook Response 200]           ▼
    body: tak                [Webhook Response 200]
                             body: nie

## Sample Incoming Webhook Payload (JSON)
```json
{
  "email": "user@example.com",
  "slogan": "Codziennie w lepszej formie",
  "dogInfo": "Labrador, 5 years old",
  "consent": true,
  "firstName": "Anna",
  "lastName": "Nowak",
  "submittedAt": "2026-01-15T10:00:00.000Z"
}
```

## Classifier prompt (example)

> The production prompt is kept private; this example shows the structure used.

```text
You validate entries in a product slogan contest. Check whether the slogan is written in real words
and not random characters, spam, a link or offensive content. Answer with one lowercase word:
tak or nie. No full stop, no explanation.

Slogan: {{1.slogan}}
```

Module settings:
- **Max Output Tokens: 500.** The answer is one word, but the limit also counts reasoning tokens on
  reasoning models, so a very low limit (e.g. 5) can cut the answer off and send valid entries to the
  fallback route.
- **Temperature** is not set: current reasoning models ignore it. Determinism comes from the strict
  two-word output and the router rules below.

## Router rules
| Route | Condition | Response |
|---|---|---|
| 1 · tak | `Result` matches pattern `^\W*tak\W*$` (case insensitive) **and** `consent` = `true` | 200, body `tak` |
| Fallback · nie | no condition - catches everything that did not pass route 1 | 200, body `nie` |

Why it is built this way:
- **Pattern instead of exact match.** "Tak", "tak." or " tak " all pass; anything longer
  ("tak, ale...") does not.
- **Fallback instead of a second "nie" filter.** With two exact filters, an unexpected answer passed
  neither route and the form got no clear response. Now every entry gets an answer.
- **Consent in route 1.** An entry without consent is never accepted, whatever the model says.
  The model sees only the slogan, so personal data does not reach it in either case.

## Test cases
| Input | Expected response |
|---|---|
| Real slogan, `consent: true` | `tak` |
| Keyboard mash ("asdkjh qwpoe"), `consent: true` | `nie` |
| Real slogan, `consent: false` | `nie` |
| Model answers "Tak." | `tak` |
| Model answers something else | `nie` |

## Hardening checklist
- [x] **Normalisation:** case-insensitive pattern match in the router, so "Tak", "tak." or "tak " still match.
- [x] **Fallback route:** any answer other than "tak" goes to the fallback route and gets a clear `nie`.
- [x] **Consent:** entries without `"consent": true` are never accepted; only the slogan is sent to the model.
- [ ] **Model errors:** add an error handler on the OpenAI module. Today an API error (e.g. invalid key,
      rate limit) stops the run and Make returns its automatic 500 response instead of `tak` / `nie`.
- [ ] **Manual review:** store fallback entries in a Data Store or sheet so a person can check
      borderline cases instead of rejecting them automatically.
- [ ] **Structured response:** return `{"accepted": true}` / `{"accepted": false, "reason": "..."}` instead
      of plain text, once the front end is updated to read it.
