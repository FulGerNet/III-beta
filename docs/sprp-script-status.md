# SP:RP story and weapon status

## Active campaigns and save compatibility

New games with **Beta missions and vehicles** enabled use a three-way merge of our Maru89/Beta Cars in Action script and the supplied SP:RP Campus Story Heights variant, with the supplied Beta Paramedic and Marty Chonks XML blocks applied after all 13 SHA-256 preconditions pass. The merged SCM retains 86 mission entries, our original globals, mission offsets, main size (111,184) and largest mission size (25,494). Every branch and global operand is decoded and validated. Our six Darkel missions and all unrelated mission programs remain byte-for-byte unchanged. Four conflicting vehicle operands retain our Dyablo, while the SP:RP mission staging is incorporated.

The affected programs are INTRO, AMBULAN, EIGHT, LUIGI2, LUIGI3 and LUIGI5, plus the main script (Marty telephone logic, campus activation heights and paramedic state). The audit and final hash are in `beta-assets/sprp-story-merge.json`. The importer merges decoded instructions and relocates typed labels; it never applies retail byte offsets directly to our campaign. Opcode arities are documented in [Sanny Builder Library](https://github.com/sannybuilder/library/blob/master/gta3/gta3.json), with the mission-audio string width verified against our engine source.

Previous saves automatically use the exact legacy script, SHA-256 `9a6078e6a1c26ca8e4483c8bb8fc062cdd77580a5d205c416c92df847e6869a4`, packaged as `data/re3beta-story-legacy.scm`. They continue to save with that campaign revision. Start a new game to use the combined SP:RP campaign. The native additional Darkel jobs below are available with either beta campaign. Classic mode retains the original game script.

## Two additional Darkel jobs

All six existing Maru89 Darkel missions are preserved. Both additional jobs unlock with that series after Joey's **The Getaway (JM6)**, using the existing DARK_PH pager/contact thread and saved first-Darkel completion global. No additional contact, blip or job is available before that story milestone. The supplied collection has two new briefs and matching animation/camera/dialogue resources, but its replacement SCMs do not implement these Darkel jobs. Beta III implements their gameplay natively from those briefs:

- **Cold Reception:** meet Darkel at the Portland tunnel `(1320, -371.5, 15)`, press Enter/Cross on foot, watch `dk01`, collect the ice-cream van at the docks, take it to the marked yard, play its tune while stopped for five seconds, then leave and destroy it. Reward $3,000.
- **Twenty Suits:** return to Darkel after the first job, watch `dk03`, travel to Chinatown and eliminate the twenty mission targets within one minute. Reward $6,000. The minute begins on arrival.

These are supplemental jobs, not an exact SCM port of absent donor mission code. Supplied `dk01` and `dk03` IFPs animate Darkel and the player; the original camera DATs, WAV voices and timed dialogue lines play together, with pause/resume and cutscene skip support. The jobs reserve the normal mission flag, prohibit saves mid-job, clean up mission entities and retain progress in a versioned save extension before the existing profile footer. Failure allows a retry. The private actor is model 5403; the source trainer and source weapon table are not loaded.

## Darkel props and existing weapons

| Source model | Beta III ID | Status |
| --- | --- | --- |
| `aw_magnum` | 5400 | Darkel prop with matching texture and collision. |
| `aw_minigun` | 5401 | Darkel prop with matching texture and collision. |
| `gun_cane` | 5402 | Darkel/cutscene prop with matching texture and collision. |

No new inventory weapon types, slots, pickups, firing mechanics or weapon animations are added. The new jobs use the existing grenade and UZI types. The three supplied models remain props. Source weapon IDs 5584/5587 are outside our model-table bounds and are never registered.

## The two supplied main.scm files

Both donor files are 606,553 bytes. **Beta Story Cars** (`febcf23d1f008274b102710d78441030ee7b8f096cd80060364169376c57bba9`) supplies the base SP:RP story changes. **Campus Story Heights** (`7996728a650bf7c15ff7082774e79b385853f13516aa6ca64a115385dd24147f`) is that same script with only two changed bytes, at offsets 71144 and 71513. Those are type-6 fixed-point Z operands: 20.0625 becomes 16.125 and 20.125 becomes 16.1875, lowering two campus activation coordinates by 3.9375 units. They are alternative variants of one campaign, not two different campaigns. Beta III uses the campus-height variant as the donor for its combined campaign.

Collection XML dispatch metadata, the external trainer, manual reload/RC antenna configurations and weapon gameplay tables are not engine implementations. Their inventory remains in `beta-assets/sprp-integration.json`. Existing independently authored Beta III features continue to use their own code and assets.

## Removed concept car

The concept Bug/Beetle is removed from the current Beta III package: mesh, TXD, collision, IDE/handling/colour records, text labels, attribution for that removed asset and regeneration instructions. Its former model slot 155 remains undefined. The internal feature slot 9 is a permanently inactive compatibility hole so all other package IDs remain stable. It has no menu text or selectable option.

Older vehicle-pool or garage records referencing an unavailable car model resolve to the original Idaho slot (Hachura with its beta vehicle replacement enabled). The pool slot, position and saved vehicle state remain loadable without requesting undefined model 155. Original game reference data and historical Git commits are not rewritten.
