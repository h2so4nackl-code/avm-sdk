# SDK 0.6.7 qualification work — 30 November 2026

This directory records work toward the AVM giveaway's build / SDK / Shellnet criteria. **None of the eight contracts is marked fully Shellnet-qualified by this session.** A public repository or passing compiler is not a substitute for a real deployment and successful live calls.

## Executed results

The official SDK archive was downloaded and verified with its release installer. Its immutable tag is `avm-dev-9771f1638e96-sdk-6adc85f1ff37`; archive SHA-256 is `3b48dba2e9be22ec2072dc75a26b289724e6facf2f11ea7513e9e89ec23372eb`. Guest compiler: Rust/Cargo 1.99.1. All consumers below use the guest SDK source from this bundle, not their old vendored source.

| Contract | Native workspace tests | SDK 0.6.7 deployment builds | Actual additional execution |
|---|---:|---|---|
| Bounty Escrow | compilation fails | not qualified | `value_main` API migration required |
| Revenue Hub | compilation fails | not qualified | `value_main` API migration required |
| Vesting Streams | compilation fails | not qualified | `value_main` API migration required |
| Procurement Council | 81 | pass in adapted consumer | local init passes; valid external status call rejected with `AccountKeyNotAllowed` |
| Subscription Hub | 122 | pass in adapted consumer | local root constructor fails with contract status 4000 |
| Vault AMM | 58 | pass in adapted consumer | local init passes; valid external status call rejected with `AccountKeyNotAllowed` |
| Multisig Treasury | 49 | pass in adapted consumer | local init passes; valid external freeze call rejected with `AccountKeyNotAllowed` |
| Lending Market | 49 | market, payee and wallet pass | five complete local-stand scenarios pass; see its SDK 0.6.7 validation report |

Counts are per workspace and include SDK tests where the SDK is a workspace member. Do not add them to claim a number of distinct application tests across projects. Build artifacts are consumer outputs, not a claim that the original main branches were migrated. `status.json` records exact application baselines, log/artifact hashes, per-step results and remaining work.

## What was fixed in the disposable consumers

- Replace the old guest SDK source with the verified bundle's guest SDK, preserving its features and concretizing workspace package metadata only for vendored consumers.
- For Subscription Hub, Vault AMM and Multisig Treasury, remove the obsolete custom allocator/panic module from WASM builds. The new SDK links the standard-library runtime; keeping the old panic handler causes a duplicate `panic_impl` error. Financial state-machine logic is unchanged.
- Give the non-lending compilation probes explicit stack 32,768 bytes, arena 262,144 bytes and maximum memory 524,288 bytes. These are **explicit unmeasured bounds**, not measured production resource qualification. An export macro's arena override still takes precedence and the actual capacity is in the builder log.
- Restore Subscription Hub's checked-in compressed crate registry before running its offline-configured build.

Application-only diffs are under `patches/`. They exclude the guest SDK source replacement performed by the script. They are not sufficient for live financial use or an existing-account upgrade, and are not changes to the original project main branches.

## Reproduce the migration probe

Linux x86-64-v3, a verified official SDK 0.6.7 bundle, Python 3.12+, Rust/Cargo 1.99.1 and its `wasm32-unknown-unknown` target are required. Use an empty new output/work directory. Clone the five standalone repositories under one source directory with their normal names. For the three SDK examples, create additional checkouts of `h2so4nackl-code/avm-sdk` named `avm-vault-amm`, `avm-multisig-treasury` and `avm-lending-market`, checked out respectively at `example/vault-amm`, `example/multisig-treasury` and `example/lending-market`. Select the exact revisions in `status.json` to reproduce this record.

```sh
python qualify.py \
  --sdk /absolute/path/to/verified/sdk \
  --sources /absolute/path/to/checkouts \
  --work /absolute/path/to/NEW-consumers \
  --output /absolute/path/to/NEW-results \
  --explicit-resources --adapt-std-runtime
```

The script never edits the original sources or installed SDK. It uses `cargo test --locked`, the real deployment builder, full logs, artifact checksums and deployment-marker checks. Exit 2 means one or more migration probes failed; 0 means only the selected native/build probes passed. **Neither code means Shellnet is qualified.** Unknown project names, existing consumer directories and a mismatched SDK/profile are rejected.

`runtime_smoke.py` performs a local init plus one valid ordinary external call using synthetic balances. It returns 2 if either operation fails and stores the actual stand responses. Its treasury fixture for Subscription Hub does not solve the same-DApp constructor constraint; that failure is intentionally exposed. It is not a financial end-to-end runner.

## Confirmed blockers

1. SDK 0.6.7 removed native `value_main`. The first three projects must migrate principal and callback accounting to explicit ECC currencies and update all canonical input fixtures. Replacing a missing field with zero would hide a financial behavior change and is not done here.
2. External network calls are admitted only under the contract's owner key. The older contracts' descriptors / external multi-party authorization assumptions are incompatible. Wallet-based calls need explicit full-address authorization and constructor/state/ABI changes with replay and payout tests. Merely adding an owner-key offset for one signer would not qualify a multisig flow.
3. The Subscription Hub requires a treasury in its own DApp during initialization. Current root deployment derives a fresh DApp from the deploy, so the old separate-root receiver setup is insufficient. A supported initialization/factory design and corresponding caller authorization need to be implemented and tested; the same-DApp guard was not silently removed.
4. This execution environment cannot connect the documented node `http://94.156.178.12:8602`. The official SDK's read-only status probe fails with `Network is unreachable`. `evidence/network-preflight.json` records it. No network messages or real funds were used.
5. The documented public mint route supplies SHELL (ECC 2). The NACKL minter (ECC 1) requires its owner key, and the SDK documents no public mint route for the local synthetic assets. Multi-asset financial demonstrations need a supported source of test assets. No private minter key should be shared or embedded in these repositories.

## What must happen before claiming completion

For every contract: review and merge its actual port, run native and guest/stand accounting journeys on the deployment artifacts, and retain reproducible artifact hashes. Then, from an environment with permitted node access, deploy fresh test accounts, confirm active code/state, execute ordinary successful calls and the relevant funded financial flows, and record finalized reader events and account data. Unconfirmed submissions must be checked rather than blindly resent. Publish only observed addresses, hashes and outcomes. Maintainer acceptance and giveaway eligibility remain Mitja's decision.
