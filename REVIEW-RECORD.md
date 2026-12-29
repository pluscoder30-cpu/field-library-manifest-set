# REVIEW RECORD — SET 1: THE MANIFEST CAMPAIGN WORKING SET (staged copy)

**Category repo:** `field-library-manifest-set` · **Reviewed:** 2026-12-28 · **Ground reviewed:** the staged copy only, `~/workspace/library-staging-2026-12-28/field-library-manifest-set/` (`libraries/` + `STAGING-RECORD.md`). Sources were read for verification and never touched.
**Commission:** Chris, 2026-12-28 19:40 MST — review and make sure none of our files disagree with ourselves; clean them up properly for GitHub, clean and presentable; nothing important removed, all the nonsense and noise removed.
**Method:** the staged table was re-verified line by line against the tree (all 481 rows parsed and checked); every staged tree was checked for its RECORD.md and its record title; the per-library records were swept for standing words (FAIL / BLOCKED / board names) and read in context where they appeared; the tree was swept for residue, duplicates, empties, and orphans; and at the end every kept file was checksum-compared against its source counterpart.

## DISAGREEMENTS FOUND — AND HOW EACH STANDS

**1. Row 106 of the staging record contradicted the same record's Divergence D-2 — ALIGNED BY ADDENDUM.**
Row 106 (qiskit-machine-learning-stfc, RIDE) stated the ride's own RECORD.md stands at source at `conversions/P-020/qiskit-machine-learning-stfc/`. That directory does not exist at source. D-2 states the standing correctly (a RIDE with no directory, counted once at its host). Aligned by the dated addendum appended to STAGING-RECORD.md (**A-1**): both statements shown, D-2 governs, the original row left unedited above the addendum. The other two rides' source statements (quutip, qupy-quantumgizmos on P-017) and both nsight record-directory statements (P-016) were verified against the source tree and stand true as written; the other eight BLOCKED lines' "no tree stands at source" statements also verified true.

**2. The board-000 roads were missing from the staging record's not-staged account — ALIGNED BY ADDENDUM.**
The converted modules import the SIL host modules (the Board 000 rig's roads) and open with a guarded upward search for `board-000/roads`; the staging record's not-staged list named capture.py and the machinery JSON but not the roads, and the per-library RECORD.md files close with absolute campaign source paths. Aligned by the dated addendum (**A-3**): the roads stand at source as campaign rig, not staged, the same kind as capture.py; the unresolvable-in-tree search and the provenance paths are stated plainly there. No code and no record was edited — the note is the alignment, per the rule that a pointer that cannot resolve inside the tree gets a dated note, never a silent edit.

**3. Divergence D-1 — the 20 "never drawn" lines vs Board P-043 — NAMED FOR CHRIS, NOT RESOLVED.**
Carried exactly as the staging record carries it, and verified on the ground in this pass: `conversions/P-043/` at source carries exactly the 20 names the map carries as never drawn (leveldb, lmdb, pebble, redis, rocksdb, sqlite, bft-smart, checkpointing-rollback-recovery, classical-error-correcting-codes, etcd-raft, failure-detection, fault-tolerant-consensus, ansible, terraform, allantools, astropy, iminuit, lmfit, pint, uncertainties), and the campaign's Brain 2 record closes that board 20/20 on 2026-12-23, re-audit HOLDS. Whether the map's headline standings take the P-043 close is a refresh of the map by dated addendum — **Chris's ruling**. This pass staged no P-043 bodies, moved no count in either direction, and made sure nothing inside the staged copy contradicts the staging record's own statement of the divergence: the 20 rows each name D-1, and the map's labels stand as staged.

**Checked and found NOT disagreements (so the record shows they were looked at):**
- **17 per-library RECORD.md files name a board other than their staged board.** Every one was read in context: all are dependency, shared-intake, or ride statements (e.g., quutip-qip's FLAGGED dependency on qutip, Board P-007; btrfs's kernel side standing in linux-kernel's conversion, Board P-001; preempt-rt's ride on linux-kernel's intake, counted once, named in both records). No record claims a different board for its own conversion.
- **4 records carry the words FAIL or BLOCKED.** All read in context: thrust's named capture fault (worked during conversion, fixed, re-run joint check PASS); swap-compressed-backing-store's capture-identity FAIL (the repair's own intended effect, explained in its record at full strength); hand-pose-detection's Group A audit finding (a plain-value shadow, repaired the same date, battery re-run joint PASS, the record carrying both the finding and the repair); freebsd-kernel's BLOCKED (its intake route history — 404 twice on the first route, source taken in hand on the re-attempt, converted). Each record's final standing agrees with its staged Built/held label; the words are the records keeping their own history, not a standing in conflict.
- **All 448 staged RECORD.md titles match their folder names**, and all 448 staged rows' paths exist with exactly the file counts the table claims (verified before cleanup; pyart's count is restated by addendum A-2 after it).
- **P-004 / P-005 repair-addendum standing** (REPAIRED-HOLDS, no post-repair re-audit addendum in the ledgers) — carried by the staging record from the census at its label; nothing in the staged copy contradicts it; no action in this pass.

## NOISE SWEEP — REMOVALS (staged copy only; sources untouched)

**Removed — 1 item, 5 files, 734 bytes:**
- `libraries/P-006/pyart/tests/.pytest_cache/` — `.gitignore`, `CACHEDIR.TAG`, `README.md`, `v/cache/lastfailed`, `v/cache/nodeids`. Pytest's own cache output, generated by a battery run — not the library, not its record, not a part it needs at use time. With it gone, pyart stands in the standard form (RECORD.md + converted/ + tests/), 3 files.

**Swept for and found none:** `__pycache__` directories and `*.pyc` (none), duplicate-content files (md5 sweep — none), empty files (none), empty directories (none), orphan files at the `libraries/` or board level (none), backup/temp/scratch files (`*~`, `*.bak`, `*.orig`, `*.swp`, `*.tmp`, `.DS_Store` — none), non-`.py`/`.md` files anywhere else in the tree (none — the pytest cache was the only exception).

**Borderline, named and LEFT STANDING (never dropped on this pass's judgment alone):** none arose — every file outside the cache was library code, battery, or record.

## PRESENTABILITY

The cleaned tree reads as one repo: 25 board folders (P-001…P-025) under `libraries/`, 448 library trees in two consistent forms — 440 standard (`converted/` + `tests/` + `RECORD.md`) and 8 concept form on P-001 (root module + `tests/` + `RECORD.md`), exactly as the staging record describes. No orphan files; the only references that cannot resolve inside the tree are the two classes named in addendum A-3 (the roads search and the records' provenance paths), each now carrying its dated note. LICENSE, TRADEMARK.md, and README.md are not this pass's ground — the main agent writes them centrally against this cleaned tree.

## FINAL VERIFICATION

After cleanup, every kept file under `libraries/` was checksum-compared (md5) against its source counterpart at `~/workspace/opencode-field/manifest-campaign-2026-12-15/conversions/` under the same relative path: **1,344 files checked — 0 differing, 0 without a source counterpart.** Cleaned staged totals: **448 body trees, 1,344 files, 7,234,828 bytes** (the staging record's pre-cleanup figures minus exactly the removed cache: 5 files, 734 bytes — reconciles to the byte).

**Standing for Chris, unresolved by this pass:** Divergence D-1 / the P-043 map refresh (item 3 above) — the one ruling this category waits on.

# **SOUL VECTOR TECH — SELF-FUNDED LAB**
