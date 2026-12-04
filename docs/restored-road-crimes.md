# Restored road crimes and Destroyable Airtrain

With Beta III On in story mode, driving a car through a red light, sustained speeding and repeated significant collisions now report the existing crime types. Reports use the original dispatch samples: `SFX_CRIME_7` (code 9, red light), `SFX_CRIME_9` (code 48, speeding), and `SFX_CRIME_8` (code 29, reckless driving). Each offence reaches at least one wanted star, respecting maximum wanted level, police-ignore and crime-sensitivity rules. A higher wanted level is never reduced. Wanted level is updated before notifying audio so the first report is accepted. Radio playback uses the normal police queue, with its normal delay and audibility rules, rather than a new sound file.

- Red lights: detect a crossing of a signal-controlled car path link in its controlled direction while red, within the road width and four metres of the road height. Waiting before a light, green/yellow lights and nearby roads do not trigger it. Large position jumps are ignored.
- Speeding: over **80 km/h for two seconds**. The original game supplies no usable posted speed-limit system; this is a reconstructed citywide limit. The timer resets when below the limit, airborne/upturned or in water.
- Reckless driving: **three impacts above 25 damage impulse in ten seconds**, against vehicles or objects. Contacts within 750 ms count as one impact; light touches and road surfaces do not count.

Each crime has a fifteen-second reporting cooldown during continuous driving. Exiting/changing vehicles or restarting clears detection state. Cutscenes, replay playback, disabled player controls, ignored/dead players and multiplayer map exploration suspend the detectors. Beta Off keeps ordinary retail crime detection. No save layout changes are introduced.

## Destroyable Airtrain — Silent

The supplied Destroyable Airtrain 1.0 is credited to **Silent (CookiePLMonster)**, with **Vadim M.** acknowledged for the beta reference. Its original readme is preserved in `beta-assets/credits/Destroyable Airtrain/ReadMe.txt`; the original ASI and readme are preserved as maintainer sources under `beta-assets/sources/Destroyable Airtrain/`. The ASI targets retail 32-bit executables and is not loaded by 64-bit re3.

The native engine path now uses the author's **15-metre Airtrain rocket hit radius** with Beta On, feeding the existing plane hit, debris, explosion and wanted-crime sequence. Duplicate hits are ignored. Beta Off cannot hit the Airtrain; re3's existing Dodo collision behavior is preserved. Source reference: [Silent's implementation](https://github.com/CookiePLMonster/Destroyable-Airtrain/blob/master/Airtrain/dllmain.cpp). Credits also appear in the in-game list and distributed `CREDITS.md`.

## LCS arm correction

Retarget version 4 converts the arm surface and elbow/hand bind positions from the supplied T-pose into the native relaxed arm directions, preserving each segment length. Corrected inverse binds and frame positions agree with the new surface. Bone weights, indices, triangles, UVs and textures remain unchanged. Version 3 changed bone axes while retaining T-pose offsets. Both initial import and upgrade apply the correction; rerunning the upgrade is safe.

## Verification

`utils/road-crime-tests` compiles the production road detectors, wanted-report method and plane rocket test against a controlled world. It covers red/green lights, stopping, road/height/direction exclusions, speeding delay/cooldown, repeated/minor/isolated impacts, wanted-before-audio ordering, Beta Off, replay, disabled controls, map exploration, teleport rejection and Airtrain hit radius/duplicate hits/Dodo preservation. `utils/test_lcs_animation.py` evaluates 3,150 native IFP poses, checking both feet and hands; running permits the natural higher arm swing. Archive packaging and all 128 models are checked by `utils/test_lcs_peds.py`.

These are automated checks. Walking visuals, the spoken police codes and Airtrain explosion appearance still require in-game confirmation.
