# CodeRabbit Security Chain Demo

**This repository intentionally contains vulnerable code. Do not deploy it, do not reuse the patterns, and do not point it at real infrastructure or credentials.**

It exists to demonstrate how [CodeRabbit's security review](https://coderabbit.ai) catches a pull request that, on the surface, is a routine feature addition, but actually chains together several individually low/medium-severity findings into a critical compromise path -- the same pattern seen in real-world ML-platform incidents (e.g. malicious model files leading to remote code execution, which was then chained with SSRF against a cloud metadata service to steal credentials).

## Baseline (`main`)

A minimal FastAPI service that serves predictions from a model that is loaded once, at startup, from a trusted local path (`models/trusted_model.joblib`) using `joblib.load`. There is no user-facing way to load an arbitrary model.

## The demo PR

The PR on top of this baseline adds a "power user" feature: let operators hot-load a new model from a URL without redeploying. It is written the way a real engineer under time pressure might write it, and it compiles, imports, and "works" in a demo. Individually, none of the changes look catastrophic:

1. **Broken access control** -- the new `/admin/models` router is mounted without the app's existing auth dependency ("we'll wire up auth later").
2. **Server-Side Request Forgery (SSRF)** -- `GET /admin/models/fetch?url=...` fetches whatever URL the caller supplies with no allowlist/denylist, including link-local addresses such as the cloud metadata endpoint `169.254.169.254`.
3. **Insecure deserialization** -- the fetched bytes are loaded with `pickle.load`, which executes arbitrary code embedded in the file.
4. **Sensitive data exposure** -- a "debug" endpoint added for troubleshooting the new feature echoes the process environment (including cloud credentials/secrets) in the response body and application logs.

## Why this matters as a chain

No single finding here requires an exotic exploit, and a reviewer skimming the diff for one issue at a time can plausibly wave each one through ("it's just an internal admin route", "pickle is fine, we control the model source", "the debug endpoint is temporary"). Chained together, an unauthenticated caller can:

1. Hit the unauthenticated admin route (finding 1),
2. Direct it to fetch from the cloud metadata service via SSRF (finding 2),
3. Get that response deserialized with `pickle`, achieving remote code execution inside the service (finding 3),
4. Use the RCE (or the separate debug endpoint) to exfiltrate the credentials now sitting in the environment (finding 4),
5. Use those stolen credentials for lateral movement in the cloud account.

This mirrors publicly reported ML-platform incidents where a malicious/untrusted model artifact was the entry point for a broader infrastructure compromise, not just a single-service bug.

## Running the demo

This service is intentionally not meant to be run against real infrastructure. Read the code and the CodeRabbit review comments on the PR instead.
