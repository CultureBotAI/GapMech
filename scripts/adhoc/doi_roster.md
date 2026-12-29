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
The destination needs the checked receiver described below and its reviewed
baseline. A failed or changed receiver requires a separate review.

## Stage the matching receiver

Both machines check their own cached registry against exactly the same
policy. The source builds the remote command independently for enumeration
and for transfers. Both commands must use the same checksum-named directory.
Keep the original inventory code untouched. Its code digest covers every
Python module in its collector directory, including the original receiver.

On the destination, set `READER` to a verified copy of the source's
`scripts/adhoc/checked_doi_feed.py`. Check its SHA-256 against the source
before running these commands. A new reader digest needs a new directory.

```sh
umask 077
digest=$(shasum -a 256 "$READER" | cut -d ' ' -f 1)
release="$HOME/agent-work/GapMech/doi-feed-receiver-$digest"
mkdir "$release" && mkdir -p "$release/scripts/adhoc"
endpoint="$release/scripts/adhoc/doi_fleet_sources.py"
cp -n "$READER" "$endpoint" && cmp "$READER" "$endpoint" && chmod 400 "$endpoint"
```

The remote filename selects receiver mode. The wrapper verifies its own
digest path and the native receiver pin, then delegates to the native
command with the reviewed roster. The receiver uses the existing source
stores and rejects any unreviewed manifest. It cannot invoke the outbound
peer command. Retain the prior receiver and inventory release.

Run the source-side plan below to check connectivity and both registries.
Compare the canary pin directly against the destination Git store before
running the fleet. The active monitoring link must follow the selected
release, with separate snapshots of earlier receipts. A candidate replay
does not establish unattended execution.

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

## Qualify a scheduled candidate

Use the same Python environment as the existing job. Set `TRIAL` to a new
absolute directory under private persistent storage and `MEMBER` to a changed
source identified by the plan above. The candidate copies the two reviewed
readers, checks the installed job against the private runtime's definition,
and changes the program file and the two log paths in a separate plist.
The time, arguments after the script name, interpreter, environment and
working directory remain the same. No command below installs a job.

```sh
tool=scripts/adhoc/doi_feed_trial.py
python -B "$tool" prepare --runtime "$PHASE7" --trial "$TRIAL" --member "$MEMBER"
python -B "$tool" manual --runtime "$PHASE7" --trial "$TRIAL"
cat "$TRIAL/canary.json"
```

Check the destination's stored commit and its ancestry independently. With
one successful canary, qualify that candidate and invoke the identical
command once for the reviewed fleet.

```sh
python -B "$tool" qualify --runtime "$PHASE7" --trial "$TRIAL"
python -B "$tool" manual --runtime "$PHASE7" --trial "$TRIAL"
cat "$TRIAL/latest.json"
```

The manual launcher uses the candidate plist and obtains the login session's
SSH agent from launchd. Its child calls the private runtime's `scheduled`
entry point under the existing source lock. The trial has its own marker,
lock, receipts and logs. The first full run rechecks the canary pin.
An unreviewed roster or changed private runtime blocks refresh. Keep the
old job in place pending separate approval. A manual replay cannot test
launchd's calendar trigger or background access to the source checkout.

Compare the latest pins to the receiver's status and the next completed
inventory. A receiver-side fast-forward during seeding can change a pin
without counting as a transfer from the source machine.
