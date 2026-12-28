# Classic geometry lighting and restored collision reward text

## Scope and SkyGfx comparison

The Classic PS2 lighting package defaults to On in Beta experience, independently of Graphic style and the Beta timecycle package. It runs after ordinary frame-light calculation in src/rw/Lights.cpp. It changes geometry ambient/directional colors, including the frame colors used for pedestrians, cars and objects. It never writes timecycle tables, sky colors, skybox assets, clouds, sun position, fog, water colors, screen filters, resolution or saved re3 rendering preferences.

The implementation was checked against aap's [SkyGfx VC](https://github.com/aap/skygfx_vc), especially [ps2StandardVS.hlsl](https://github.com/aap/skygfx_vc/blob/master/shaders/vs/ps2StandardVS.hlsl), [pcStandardVS.hlsl](https://github.com/aap/skygfx_vc/blob/master/shaders/vs/pcStandardVS.hlsl), and the ps2light selection in [matfx.cpp](https://github.com/aap/skygfx_vc/blob/master/src/matfx.cpp). SkyGfx's PS2 shader sums ambient and directional light, clamps that sum, then multiplies by material color. Its PC counterpart includes material modulation before the clamp. The existing librw default/skin/matfx shaders already implement the PS2 ordering, so no duplicate ASI or binary patches are loaded into the x64 engine.

The additional mood profile is an authored reconstruction, not recovered beta coefficients or a complete SkyGfx port. It moves 55% of the current directional contribution into diffuse ambient fill and keeps 45% directional. Unclipped front-facing illumination remains constant while unlit sides become brighter and contrast becomes flatter. Ambient channels remain capped at 1. Pedestrian/car ambient gets the same fill. Nighttime keeps the timecycle's low light levels; lightning and brightness controls remain functional. Every frame begins from ordinary timecycle inputs, so the profile does not accumulate. Off restores the normal calculation on the next session after the package setting is applied.

SkyGfx also contains water, cloud, filter and reflection options. Those were deliberately not imported into this package, because existing beta presentation must remain under its existing owners. Other selected Graphic style modes can still apply their own pre-existing adjustments; this new option does not change those selections.

## Purple collision reward text

CAutomobile::VehicleDamage already computes a small collision reward, caps it at $40, ignores awards of $2 or less, formats a dollar string and credits the player. It had no rendering call for that string. The restored call uses the existing CMoneyMessages system and displays a short purple amount above the damaged vehicle component. If no component position exists, the vehicle position is used.

The display belongs to E3 HUD and mission markers, enabled by default. It does not award money a second time and does not invent rewards for walls or objects: the original reward conditions still require another automobile damaged by the player's vehicle. Purple RGB 192,96,255 is a reconstructed presentation choice; no exact recovered beta palette is claimed. Existing pickup and explosion reward rules are unchanged.

The historical floating car-impact amount is described in the [GTA Series Videos beta-content analysis transcript](https://filmot.com/sidebyside/CvIFCdg9Rlw/en/es/English/Spanish/GTA%2B3%2BBeta%2BVersion%2Band%2BRemoved%2BContent%2B-%2BHot%2BTopic%2B%239). The decisive implementation evidence is the original unused formatted string in the engine's VehicleDamage function.

## Verification

Native tests execute the production frame-light function and purple-message wrapper. They cover daylight redistribution, actor ambient, repeated frames, restoration with Off, night levels, lightning, untouched timecycle/sky/fog input data, message color/position and package gating. No new GPU shaders or whole-frame color filters are used. Final visual comparisons and gameplay verification remain with the maintainer.
