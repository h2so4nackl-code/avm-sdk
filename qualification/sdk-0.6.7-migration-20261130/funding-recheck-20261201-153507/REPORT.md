# Funding recheck and credit-report correction — 2026-12-01

This addendum supersedes the earlier **no recipient credit confirmed** statement. It does not change historical receipts, claim full financial qualification, authorize another mint, or retry any transaction.

## Live checks

The anonymous pinned SDK reader queried nine public accounts. All five application accounts remain Active with the final code hashes. Every dedicated test account has zero ECC0, ECC1, ECC7 and ECC9. The funding wallet has only ECC2. System-minter balances are not our authorized capital.

Official SDK main remains `6adc85f1ff3764e5735e14426f5ffd2b21a8deb2`; latest release is still 0.6.7. The local pinned network document exactly matches the current official Git blob `59cb642d3c169a2dfc858555dbbaa9b807542de0`. Its NACKL minter requires the owner key; public minting is documented for SHELL only. No official AVM funding route for the configured ECC0/7/9 or a new funding instruction in PR #28/#29/#32 or qualification PR #4 was found. This is a demonstrated access/funding blocker under the current authorization, not a claim that all test assets or future routes are impossible.

The documentation states local development rent settings, not a verified live price. A TVM faucet or indexed result alone does not demonstrate a compatible AVM funding path; no TVM/DEX.DO operation was performed.

## Correction of the old co-wallet credit

| Observation | Raw ECC2 units |
|---|---:|
| Before, 03:45:10 UTC | 9,643,710 |
| Requested mint | 250,000,000 |
| After, 03:45:16 UTC; unchanged in this live recheck | 126,722,446 |
| Confirmed net increase | 117,078,736 |
| Requested amount less net increase | 132,921,264 |

The account logical time advanced from 1566990 to 1696864. The saved first after snapshot already proves the net increase. The previous predicate expected the full gross amount to appear as a net balance increase and therefore incorrectly described the result as no credit.

The arithmetic matches the documented local rent model exactly: `6251 bytes * 21264 seconds * 1 = 132921264`; `9643710 + 250000000 - 132921264 = 126722446`. This is strong consistency evidence, **not an independently verified live fee breakdown or direct recipient-message proof**. The requested gross delivery remains unverified as an independent fact. No repeat mint is justified. See `co-wallet-credit-correction.json` for snapshot SHA256, timestamps and the original message hash.

Only nominal account balances are read here. Future spendability can be affected by accrued rent; no automatic top-up, live rent-price assertion or extra capital request is made.

## External action required

An operator must confirm supported free AVM asset funding and denominations. A raw ECC1 allocation of 12,910 units covers the principal sums of one copy of the three existing local fixtures: Bounty 1,000, Revenue 10,010 and Vesting 1,900. This is a fixture-derived principal budget, not a UI token amount, a live fee quote, a guarantee of sufficient funds for every live scenario, or authorization to use an operator wallet. ECC0/7/9 existence and funding need separate confirmation. Do not send real funds or share keys.

The stable dedicated recipient is recorded in `../shellnet-test-asset-request.json`. Coordinate free fee funding immediately before a supported live run rather than treating an old nominal SHELL balance as a spendable guarantee.

## Reproduction and tests

`reconcile-test-credit-readonly.py --self-test` passes six regression checks: positive net credit smaller than gross, nonpositive net, unchanged logical time, mismatched full address, floating-point amount and negative amount. The default reconciliation only reads saved public snapshots. `--workspace` selects the local qualification workspace. It cannot sign, send, retry or authorize a mint.

The funding recheck used nine real GET account reads and no on-chain submissions. Model inference, DEX.DO, mainnet and existing owner wallets were not used. No application source or deployment artifact changed, so unrelated native/WASM suites were not repeated.

Official references:
- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/network.md#shellnet
- https://github.com/gosh-sh/avm-sdk/blob/6adc85f1ff3764e5735e14426f5ffd2b21a8deb2/docs/runtime-limits.md#storage-rent
- https://github.com/gosh-sh/avm-sdk/releases/tag/avm-dev-9771f1638e96-sdk-6adc85f1ff37
