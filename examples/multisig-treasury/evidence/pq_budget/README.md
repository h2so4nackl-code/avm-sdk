# Treasury local PQ budget pilot

This advisory check replays the existing Multisig Treasury journey on the
verified Linux x86_64 AVM SDK 0.6.8 local stand. It exercises threshold
approvals, timelocks and payment/acknowledgement logic with test balances.
It does not implement or validate Falcon, Aerie or a wallet migration.
It makes no Shellnet/Mainnet, fee, or production capacity claim.

The reference was measured from fresh WASM built at
`3b0faf8c3697b73187d84c62cb4749e0deb1e0a2` with Rust 1.99.1 and SDK
[0.6.8](https://github.com/gosh-sh/avm-sdk/releases/tag/avm-dev-11451d4a83c8-sdk-072352bac1c6).
The check verifies the stand binary and runtime profile hashes, observes the
same call mix and replay length, and compares Treasury and Payee separately.
Wallet routing is part of the Treasury WASM, not a third module. Per-role
counts include all observed guest invocations during the call journey.
The largest decoded hexadecimal CLI argument is not a full external message
or signed envelope. The separately reported guest input includes runtime
context and must not be interpreted as on-wire size. FUEL is the largest
observed per-guest consumption, not the transaction fee or a worst-case bound.
Memory is the high-water mark of allocated WASM linear memory, not heap usage.

The policy has no growth allowance for sampled input sizes or peak memory,
requires at least 25% declared memory headroom, and allows up to 5% FUEL
growth. The same measured data must reject a 100% memory-headroom policy for
both modules; the control does not alter the real policy or contract.
Missing or incomparable data is inconclusive, not a pass.

From this example's root, with the checksum-verified SDK in `SDK`:

```sh
cargo test --workspace --locked
for role in treasury payee; do
  "$SDK/bin/avm-contract-build" build --manifest-path "contracts/$role/Cargo.toml"
done
python3 -B -m unittest discover -s scripts/pq_budget -v
python3 -B scripts/pq_budget/check.py --sdk "$SDK" --out /tmp/treasury-budget.json
```

This fork-only workflow is not a required check. The candidate can change its
workflow, journey, policy and reference. Do not treat it as an independently
trusted gate; a future enforcement rollout needs protected check logic and
independent review of reference/policy changes.
