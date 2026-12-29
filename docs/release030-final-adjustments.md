# Beta III 0.3.0 final adjustments

This earlier adjustment record is superseded by [the final completion and option audit](release030-completion.md). The seven selected map groups, final user Claude head, full loading artwork and independent weapon texture package have now been integrated.

- Main-menu MULTIPLAYER is uppercase in every language and generated text variant. Both the original text generator and the final options generator preserve it.
- Extra addons gains Train night lights (`TrainWindowLights=0`). The stable feature ID is appended as 42; existing template IDs retain their meaning. The preference persists under ExtraAddons, applies immediately, and gates white windows, halos and environment illumination together. Beta III and the beta vehicle package remain prerequisites. Original train headlights are unaffected.
- E3 HUD and mission markers owns the Wasted/Busted red: both use `BETA_MONEY_COLOR`, RGB 180,32,32, with their existing alpha. No additional competing HUD package is created.
- The obsolete door beside the Chinatown temple consists of two `chnabankdoor` objects (model 1386). The main SCM creates them at offsets 23216 and 23237 with CREATE_OBJECT_NO_OFFSET through used-object slot 10. Their coordinates are (1035.5625,-700.75,15.3125) and (1035.5625,-699.375,15.3125). World insertion suppresses visibility and collision with BetaMap enabled, including saved objects; original handles remain valid. Retail reload restores the door flags.
- Race'n'Chase source is checked out at `../../references/race-n-chase`, commit `3a48cb1dd2516fd1afcd9964699a3599576ed89c`. The comparison is in [the review list](race-n-chase-review.md), with per-file declared-hash evidence in [the audit](race-n-chase-map-audit.json). No candidate feature has been imported.

Validation: Windows x64 Release build and bundle installation; production native train renderer/glow tests, World::Add door tests, IDE parser/projection tests, native preference tests, Python feature/text/resource tests. No game launch or gameplay test is performed. The playable build is `artifacts/re3beta-win64-selettore/re3.exe`; gameplay and screenshot checks remain with the maintainer.
