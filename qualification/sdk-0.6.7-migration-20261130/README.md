# SDK 0.6.7: actual source migration and Shellnet qualification

Date: 2026-12-01. **Local qualification passes; complete Shellnet financial qualification is blocked by test-asset funding/access.** No mainnet, existing owner wallets or real funds were used.

## Exact pin

- Release: https://github.com/gosh-sh/avm-sdk/releases/tag/avm-dev-9771f1638e96-sdk-6adc85f1ff37
- SDK commit: `6adc85f1ff3764e5735e14426f5ffd2b21a8deb2`; runtime: `9771f1638e963cdeface7d00df886621c5cbd94d`.
- Archive SHA256: `3b48dba2e9be22ec2072dc75a26b289724e6facf2f11ea7513e9e89ec23372eb`.
- Rust guest 1.99.1, official Linux x86_64 tools, verified SHA256SUMS and exact guest-source/profile pins. WSL Ubuntu 24.04 was used on Windows.

## Eight projects

Counts below are per native workspace and include shared SDK/gateway tests where members. They must not be added into one unique-test total. `PASS` for guest means real local deployment WASM, not native-only or Shellnet financial success.

| Project / source | Native workspace | Deployment builds | Local guest | Shellnet address | Remaining limitation |
|---|---:|---:|---|---|---|
| [bounty-escrow](https://github.com/h2so4nackl-code/avm-bounty-escrow/commit/9c3c127e3a9f83e506f6e4f0a0d67d4efbdfc3dc) / [draft PR](https://github.com/h2so4nackl-code/avm-bounty-escrow/pull/1) | 68 passed | 2 PASS | PASS | `Not deployed: no demonstrated principal funding route` | Principal NACKL ECC1 minter is owner-only; no public funding route available to this task. No financial Shellnet deploy is claimed. |
| [revenue-hub](https://github.com/h2so4nackl-code/avm-revenue-hub/commit/781127a4f40ad621d5bd87d3e82f731f49721466) / [draft PR](https://github.com/h2so4nackl-code/avm-revenue-hub/pull/3) | 113 passed | 3 PASS | PASS | `Not deployed: no demonstrated principal funding route` | Principal NACKL ECC1 minter is owner-only; no public funding route available to this task. No financial Shellnet deploy is claimed. |
| [vesting-streams](https://github.com/h2so4nackl-code/avm-vesting-streams/commit/e416c58372a3b2146f2101ad3b0b069f91d6aade) / [draft PR](https://github.com/h2so4nackl-code/avm-vesting-streams/pull/1) | 94 passed | 2 PASS | PASS | `Not deployed: no demonstrated principal funding route` | Principal NACKL ECC1 minter is owner-only; no public funding route available to this task. No financial Shellnet deploy is claimed. |
| [procurement-council](https://github.com/h2so4nackl-code/avm-procurement-council/commit/afee96510b558e38ed7c18da6885c625325367c3) / [draft PR](https://github.com/h2so4nackl-code/avm-procurement-council/pull/1) | 92 passed | 2 PASS | PASS | `754c1bb44f9ca4b349c9ffd4329ab3d299ffbcccf29bac2b0c50bdff5682e150:cd69ca5b82d6458b6b3024d1cb876cfa674581a3b4038969757c46582a238516` | Governance confirmed on Shellnet. Full order settlement requires documented ECC0 test funding. |
| [subscription-hub](https://github.com/h2so4nackl-code/avm-subscription-hub/commit/339ba163ea9cb7643f6271f1d4c6ae1abd3f512b) / [draft PR](https://github.com/h2so4nackl-code/avm-subscription-hub/pull/1) | 132 passed | 2 PASS | PASS | `38045208b76bb87c02625e7fd6ae2373deda6399b3c96cbb13d1d54aa0ac618f:9db9d33f990ac5a10133404efcd6ae111c64d13505df52b51b5b1b8cba25308e` | Wallet, merchant and plan creation confirmed on final build. ECC0/ECC7 funding still required for subscription settlement. |
| [vault-amm](https://github.com/h2so4nackl-code/avm-sdk/commit/e243b4d5acc11d01ee3c4787a8b82204a97f9851) / [draft PR](https://github.com/gosh-sh/avm-sdk/pull/28) | 67 passed | 2 PASS | PASS | `a49c66be280b8fe7a13e9a42df096c696fc16c7539eeda37533214db33ae0574:abd86ff873081508d80238e16259237290734da26ab40d864e00fd80bc631238` | Administration confirmed on Shellnet. Full financial lifecycle requires documented ECC7/ECC9 test funding. |
| [multisig-treasury](https://github.com/h2so4nackl-code/avm-sdk/commit/5166bd248e5e2d47876045eba04fbb9ea6603f32) / [draft PR](https://github.com/gosh-sh/avm-sdk/pull/29) | 58 passed | 2 PASS | PASS | `7d114f334e4cdfb1af2578a0af17b90906fda1ac68190eae59a5140c1bbd72ac:93f242cf34d8cb04cfabc71d1b82c0b526589cfe75d300d516569cb7d9fd3baf` | Governance, second-wallet approval, timelock and unfreeze confirmed. Non-SHELL ECC7/ECC9 funding still required for payout settlement. |
| [lending-market](https://github.com/h2so4nackl-code/avm-sdk/commit/e379652e8b2cfcbbabd8b05e756b4a0f9e86a1d8) / [draft PR](https://github.com/gosh-sh/avm-sdk/pull/32) | 49 passed | 2 PASS | PASS | `ee681d106d0ccea8a316d5249173f6f75158fadaaf85e75465476604aac398a8:ee681d106d0ccea8a316d5249173f6f75158fadaaf85e75465476604aac398a8` | Administration confirmed on Shellnet. Full financial lifecycle requires documented ECC7/ECC9 test funding. |

## Demonstrated code changes

- Bounty/Revenue/Vesting use explicit NACKL ECC1 principal, with SHELL ECC2 isolated for fees. No removed field is replaced by a fabricated zero. Exact failure principal, callback identity and replay checks remain.
- Wallet gateway binds the full DApp/account to a role, preserves quorum/security checks, supports one-time same-DApp initialization and verifies real guest Ed25519 delegations. A proof cannot create a business role. No allocator/panic export conflicts remain in the migrated builds.
- Subscription uses supported same-DApp treasury initialization. Revenue audit runs in admitted message_isolated mode; native batch tests remain, but the forbidden batch guest export is removed.
- Procurement maximum fixture: 5 members, 8 distinct vendors, 13 full-address bindings, 8 orders/4 stages and 64 receipts. Ten additional roles are synthetic unexecuted configured identities; only the three original stand keys execute. 64 successful callbacks; peak 953121 FUEL.
- Subscription maximum fixture: 16 subscriptions, 8 plans, 4 merchants, 128 receipts. 128 successful callbacks; peak 906216 FUEL.
- Callback cap remains the SDK fixed 1000000 FUEL; memory payment shares its reserve. Reported numeric margin is not a new gas allowance. Actual successful receipt/accounting assertions and zero rejected memory growth prove these tested cases only. Other numeric/profile combinations are not exhaustively proven.
- Vesting accepts documented unused fee reserve returned as SHELL, without adding it to NACKL principal. Native regressions cover this extra-currency case; the real WASM failure/refund/retry journey also passes. Cross-partition live fee-refund behavior is not claimed.
- Reproduction uses explicit --sdk. A machine-specific /root cache lookup found by CI was removed. All 8 SDK067 jobs have a successful GitHub CI run; a separate Revenue download HTTP 618 failure is preserved as an infrastructure failure; its single rerun also passed.

## Evidence layout

- `matrix.json`: full public addresses, source commits, actual build SHA256 and per-project limits.
- `artifacts/`: all 17 matching wasm/acab/descriptor triples. Use only a matching triple.
- `local/`, `native/`, `build/`: selected checkpoints, logs and final artifact attestations.
- `callback-resource-qualification.json`: measured callback fuel/memory and exact scope.
- `shellnet/`: public account/code/event readbacks and operations. Earlier dated receipts may remain alongside final records; `matrix.json` selects the exact current source directory and code hash.
- `shellnet-history/`: earlier attempts, rejection diagnostics, preserved unconfirmed mint and preflight reconciliation. An old code version is never treated as the final build.
- `source-sha256/`: source provenance; `public-filter-check.json`: exclusion and exact task-secret scan.
- `shellnet-test-asset-request.json`: public task-only recipient and specific missing assets/routes. No private key is requested.

## Reproduce locally

Clone the linked dedicated branch. From each application directory, use the commands in MIGRATION-SDK067.md:

```bash
bash scripts/install-sdk067.sh  # reviewed script: downloads exact official archive as data, verifies SHA before use
bash scripts/check-sdk067.sh "$PWD/.tooling/sdk/avm-sdk-linux-x86_64"
```

The installer is optional if the exact verified SDK already exists. The check gate runs locked/offline native tests, builds actual application triples, and runs its real CLI WASM journey. Procurement/Subscription include maximum-capacity tests; Bounty includes signed-delegation stress; Lending includes its five existing scenarios and builds the official SDK wallet. It never deploys to Shellnet or accesses a real wallet.

## Network meaning and outstanding help

The SDK-documented Shellnet node is `http://94.156.178.12:8602`; optional BM attribution is `http://shellnet.ackinacki.org:80`; finalized public account/event reader is `https://shellnet.ackinacki.org`. `consumed` alone is not success. Application state, expected code hash and events are checked separately.

Full settlement needs official free Shellnet NACKL/ECC0/ECC7/ECC9 funding and denomination confirmation. The official SDK docs expose a permissionless SHELL ECC2 minter, but NACKL ECC1 is owner-only and no public ECC0/7/9 route was demonstrated. Local stand synthetic currencies do not establish live assets. Do not send real funds.

Earlier second-wallet calls were rejected with `the external buys no execution fuel` despite nominal balances. Accrued rent is a hypothesis, not a demonstrated root cause or proof that a top-up will solve it. Correction (2026-12-01): saved snapshots already confirm a net old-wallet credit of 117,078,736 raw ECC2 units. The requested gross amount and deductions are not independently reconciled; the difference exactly matches a conditional local-rent model. See [the dated funding recheck](funding-recheck-20261201-153507/REPORT.md). No mint was repeated.

New successful fresh operations, if present in matrix.json, do not retroactively resolve old attempts. A quote-address result includes a computed message hash but the documented flag sends nothing; preflight reconciliation records the automatic-review rejection and the evidence used before continuation.

## Official references

All references are pinned to SDK commit 6adc85f1ff3764e5735e14426f5ffd2b21a8deb2:

- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/network.md
- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/cli-reference.md
- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/fuel-and-fees.md
- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/contract-deploy.md
- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/runtime-limits.md
- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/statuses-and-errors.md

## Latest funding recheck

[2026-12-01 live funding check and credit-report correction](funding-recheck-20261201-153507/REPORT.md): nine accounts read; five final applications Active; no dedicated account funded in ECC0/1/7/9. Full financial qualification remains blocked.
