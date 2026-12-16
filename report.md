# Postfiatd CashCheck Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/CashCheck.cpp` L34-L66 preflight: exactly one of Amount/DeliverMin else `temMALFORMED` L37-L48; illegal/non-positive `temBAD_AMOUNT` L51-L57; bad currency `temBAD_CURRENCY` L59-L63.
- CashCheck.cpp L68-L238 preclaim: check missing `tecNO_ENTRY` L71-L76; only destination may cash `tecNO_PERMISSION` L79-L84; self-check `tecINTERNAL` L86-L94; source/destination account missing `tecNO_ENTRY` L96-L104; RequireDestTag without check tag `tecDST_TAG_NEEDED` L106-L114; expired `tecEXPIRED` L118-L121; currency/issuer mismatch `temMALFORMED` L132-L143; value > SendMax `tecPATH_PARTIAL` L144-L148; creator funds (accountFunds, frozen=0; XRP adds one reserve increment) below value `tecPATH_PARTIAL` L150-L172; IOU trustline missing `tecNO_LINE` unless featureCheckCashMakesTrustLine L178-L187; issuer missing `tecNO_ISSUER` L189-L196; RequireAuth unauthorized `tecNO_AUTH` L198-L222; destination line frozen `tecFROZEN` L228-L234.
- CashCheck.cpp L240-L516 doApply: deletes check, frees creator owner count, pays destination (creating trustline under featureCheckCashMakesTrustLine with reserve check `tecNO_LINE_INSUF_RESERVE`), partial-payment flow failures `tecPATH_PARTIAL`/`tecUNFUNDED_PAYMENT`.

## Findings
- F1 (medium): cashing is all-or-nothing against creator's current funds — underfunded checks fail tecPATH_PARTIAL and remain cashable later; no partial cash below requested value except DeliverMin semantics.
- F2 (low): XRP cashing counts the freed check reserve increment toward available funds (L160-L165) — modelled xrp-reserve-increment-helps.
- F3 (low): featureCheckCashMakesTrustLine changes IOU cashing without a trustline from tecNO_LINE to auto-create (with reserve cost on destination).
- F4 (info): only the named destination can cash; checks are non-transferable.
- F5 (low): RequireAuth issuers block cashing to unauthorized lines even with auto-create.

## Claim-to-evidence index
- Preflight shape: [source-derived] CashCheck.cpp#L34-L66; cases both-amount-fields, neither-amount-field, amount-only, delivermin-only, bad-amount-zero, bad-currency.
- Existence/permission/expiry: [source-derived] CashCheck.cpp#L68-L121; cases check-missing, wrong-destination, self-check-internal, dst-tag-needed, expired.
- Amount bounds: [source-derived] CashCheck.cpp#L132-L172; cases currency-mismatch, issuer-mismatch, over-sendmax, underfunded-iou, xrp-reserve-increment-helps, xrp-still-underfunded.
- IOU trustline/auth/freeze: [source-derived] CashCheck.cpp#L178-L234; cases no-trustline-pre-amendment, no-trustline-makes-line, issuer-gone, require-auth-unauthorized, frozen-dst-line, cash-ok.
- Account deletion interaction: [source-derived] deleted source/destination account `tecNO_ENTRY` L96-L104; case account-deletion-src-gone. [unsupported] live deleted-account state.
- Resource exhaustion: [modelled] fee-bounded cash count; cases resource-exhaustion-1000-cashes, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/cashcheck.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
