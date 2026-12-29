# Recover the original DOI source set

The December 26 feed used the entire CLAW manifest as a change detector.
Three later registrations added governed files. The original 17 definitions
are unchanged. The checked reader accepts only the exact reviewed manifests
and compares all retained fields against the original pin. RNATraitsMech,
GapMech and ScaleupMech remain outside the inventory. Adding one needs a
source and rights review, a native citation adapter and a new comparison
baseline. Including GapMech's own derived references risks double counting.

Run from a clean GapMech worktree on the source Mac with the trusted private
December 26 runtime and its existing Python environment. Use the absolute path
of that checkout for PHASE7. Its two entry points must match the pinned bytes.
The destination still needs the matching private receiver and its reviewed
baseline. A failed or changed receiver requires a separate review.

```sh
python -B scripts/adhoc/checked_doi_feed.py --runtime "$PHASE7" plan
python -B scripts/adhoc/checked_doi_feed.py --runtime "$PHASE7" canary --member proteintraitsmech
cat .temp/doi-feed-recovery/canary.json
python -B scripts/adhoc/checked_doi_feed.py --runtime "$PHASE7" fleet
cat .temp/doi-feed-recovery/fleet.json
```

Choose a changed source for the canary. Verify its saved pin independently on
the destination before the fleet step. The plan compares staged revisions.
The receiver can also advance from its own local checkout during a transfer.
The source lock, ancestry checks and remote readback are retained. Treat the
receipt as a source comparison only. Match every pin against the subsequent
inventory and audit its stored outputs before reporting a fresh DOI count.

Recheck candidate manifests offline with
`python scripts/adhoc/verify_doi_rosters.py BASE.yaml CURRENT.yaml`.
Unreviewed digests stop the command before the transfer. These commands
leave the original launchers, schedules and prior inventory snapshots in
place. The manual receipt is independent of the scheduled receipt.
