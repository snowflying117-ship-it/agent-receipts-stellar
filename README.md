# Agent Receipts on Stellar

Tamper-evident receipts for AI-agent actions, anchored on Stellar.

**What it does:** an agent action is recorded as a JSON receipt; the receipt's
SHA-256 hash is written on-chain (manage_data entry + memo payment), so anyone
can later verify that a presented receipt is exactly what was anchored, and
when. No receipt content goes on-chain — only its hash.

**Who it is for:** teams running AI agents who need cheap, public, verifiable
proof of what an agent did (approvals, tool calls, deliverables).

## Run it (Stellar testnet)

```bash
python3 -m venv .venv && .venv/bin/pip install stellar-sdk
.venv/bin/python receipts.py
```

The demo creates a fresh testnet account, funds it via Friendbot, anchors a
sample receipt, prints the transaction hash and a stellar.expert testnet
explorer link, and verifies the receipt against the anchored hash.

## Verify a receipt

```python
from receipts import verify
verify(receipt_dict, anchored_sha256_hex)  # True if untampered
```

MIT license. Built for Stellar Hacks: Full Orbit.
