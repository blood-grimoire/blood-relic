<p align="center"><img src="assets/logo.png" alt="Blood Relic" width="280"></p>

# Blood Relic

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Relic speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads the NFTs one account holds (account_nfts) from a public node and returns them in a normalized shape with provenance. The spell speaks exactly one method, `account_nfts`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_relic fixtures/policy-testnet.txt rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT
RELIC id=000000000A90E7CF92B196FD8324F696090EEA233ED13650120166AD000C1E0F issuer=rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT taxon=7 serial=794127 flags=0 uri=blood-batch-b-fixture-3
RELIC id=000000000A90E7CF92B196FD8324F696090EEA233ED13650E435C4AF000C1E0D issuer=rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT taxon=7 serial=794125 flags=0 uri=blood-batch-b-fixture-1
RELIC id=000000000A90E7CF92B196FD8324F696090EEA233ED13650FB1B95AE000C1E0E issuer=rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT taxon=7 serial=794126 flags=0 uri=blood-batch-b-fixture-2
RELIC_TOTAL nfts=3 marker=absent
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=795042 retrieved_unix=1798243622 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live read**: the cross-check compares the spell's live NFT set for the fixture holder against a control fetched in the same run, row for row, URI decoding included.

## Caller

`relic.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 relic.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_relic`, 1,851,584 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture (the fixture holder's real account_nfts response, captured 2026-12-25) and the spell rendered all three tokens whole
- Live run: the spell read the fixture holder's three NFTs from the live node and matched the control row for row; the witness ledger matched the control's ledger reference
- Cross-check: `relic.py check` — **AGREE** on all 3 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
