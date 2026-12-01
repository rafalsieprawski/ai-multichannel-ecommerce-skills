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
       [2. OpenAI Binary Classifier Module]
       • Evaluates user text for real words vs. gibberish
       • Strict output constraint: "tak" (yes) or "nie" (no)
                      │
                      ▼
             [3. Make Router]
             ┌────────┴────────┐
             ▼                 ▼
    [Route 1: Filter "tak"]  [Route 2: Filter "nie"]
             │                 │
             ▼                 ▼
    [Webhook Response 200]   [Webhook Response 200]
    (Accept & confirm entry) (Reject invalid input)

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
System: You validate entries in a product slogan contest. Answer with exactly one word in lowercase:
"tak" if the slogan is written in real words and is related to the contest, "nie" if it is empty,
random characters, keyboard mashing, spam, a link or offensive. No punctuation, no explanation.

User: Slogan: {{1.slogan}}
Dog: {{1.dogInfo}}
```

Recommended model settings: temperature 0 and a maximum output of a few tokens - the answer is a label, not text.

## Why the output is reduced to two values
The router filters compare text exactly. A free-form answer ("Tak.", "Yes, it is valid") would fall
through both routes. Constraining the model to `tak` / `nie` makes the router deterministic.

## Hardening checklist (next iteration)
Not all of these are in the current scenario; they are the planned improvements, listed so a reviewer can
see the known gaps:
- [ ] **Normalisation:** compare `trim(lower(answer))` in the router filters, so "Tak" or "tak " still match.
- [ ] **Fallback route:** any other answer, an empty answer or a model error goes to a third route that
      stores the entry for manual review instead of silently accepting or rejecting it.
- [ ] **Response body:** keep HTTP 200 on both routes (fast answer for the form) but return
      `{"accepted": true}` / `{"accepted": false, "reason": "invalid_text"}` so the front end can react.
- [ ] **Consent first:** reject entries without `"consent": true` before the model is called, so personal
      data never reaches the model without consent.
