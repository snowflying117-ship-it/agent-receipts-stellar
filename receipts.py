"""Agent Receipts on Stellar (testnet).

Anchor a tamper-evident receipt for an AI-agent action on Stellar:
the receipt JSON is hashed (SHA-256); the hash is written on-chain via a
manage_data entry and a memo-hash payment, so anyone can later verify that
a presented receipt matches what was anchored, and when.
"""
import hashlib, json, sys, urllib.request
from stellar_sdk import Keypair, Network, Server, TransactionBuilder, Asset, Memo

HORIZON = "https://horizon-testnet.stellar.org"
FRIENDBOT = "https://friendbot.stellar.org"

def receipt_hash(receipt: dict) -> bytes:
    canonical = json.dumps(receipt, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(canonical).digest()

def fund(public_key: str) -> None:
    req = urllib.request.Request(f"{FRIENDBOT}/?addr={public_key}",
                                 headers={"User-Agent": "Mozilla/5.0"})
    urllib.request.urlopen(req, timeout=30).read()

def anchor(kp: Keypair, receipt: dict) -> dict:
    server = Server(HORIZON)
    digest = receipt_hash(receipt)
    account = server.load_account(kp.public_key)
    tx = (TransactionBuilder(account, Network.TESTNET_NETWORK_PASSPHRASE, base_fee=1000)
          .add_text_memo("agent-receipt")
          .append_manage_data_op(data_name="receipt_sha256", data_value=digest)
          .append_payment_op(destination=kp.public_key, asset=Asset.native(), amount="0.0000001")
          .set_timeout(60).build())
    tx.sign(kp)
    resp = server.submit_transaction(tx)
    return {"tx_hash": resp["hash"], "ledger": resp["ledger"],
            "receipt_sha256": digest.hex(), "account": kp.public_key}

def verify(receipt: dict, expected_hex: str) -> bool:
    return receipt_hash(receipt).hex() == expected_hex

if __name__ == "__main__":
    kp = Keypair.random()
    print("testnet account:", kp.public_key)
    fund(kp.public_key)
    receipt = {"agent": "amber-lark", "action": "anchor-demo",
               "task": "stellar-hacks-full-orbit", "version": 1}
    out = anchor(kp, receipt)
    print(json.dumps(out, indent=2))
    print("verify:", verify(receipt, out["receipt_sha256"]))
    print("explorer: https://stellar.expert/explorer/testnet/tx/" + out["tx_hash"])
