# Juiced 2 Enhanced v001

A fan-made update for **Juiced 2 Hot Import Nights** on PSP, built with the PSP Go in mind. Pick a car, load The Phantom at midnight and switch between grip and drift while you drive.

**[Download Juiced 2 Enhanced v001 (119 MB)](https://github.com/dallasasimpson-dev/juiced-2-enhanced/releases/download/v001/Juiced-2-Enhanced-v001.zip)** · [Release notes](https://github.com/dallasasimpson-dev/juiced-2-enhanced/releases/tag/v001)

The release ZIP includes the BPS patch, an offline installer and the optional User Radio tool. The automatic source archives contain the installer code only.

You supply your own clean **US PSP ISO, ULUS10312, revision 1.02**. This is one cumulative patch. You can skip all previous mod releases.

## What's in v001

| Feature | What changes |
| --- | --- |
| Free Ride | Choose laps and opponents, preview your car and track, hide the HUD, and chase your fastest lap or best drift chain. |
| Driving | Switch grip and drift on the move, use nitrous in drift events, link tight gymkhana turns and remap controls. |
| Garage | Swap engines, adjust ride height and wheel fitment, change rim color, add decals and switch between solid and pulsing neon. |
| Lighting | Choose After Dark, Midnight or Daylight on all 31 Free Ride layouts. Night runs get wet pavement, sharper skylines and revised lighting on stacked roads. |
| The Phantom | Both night modes add 130 reflection sources. All 233 white lamp positions have matching reflections, with lighting revised across 54 road sections. |
| Sound and detail | Remastered engine audio, MP3 User Radio, in-race audio controls, revised car surfaces, heavier tire smoke, backfire effects and adjustable motion blur. |

## Install

1. Back up your save in `PSP/SAVEDATA/ULUS10312*`. Keep the original ISO on your computer. You'll need [64-bit Python 3.8 or newer](https://www.python.org/downloads/) and at least 1.6 GB free after extraction.
2. Extract the full release ZIP. On **Windows**, open `Install.cmd` and select your clean ISO. On **macOS or Linux**, open a terminal in the extracted folder and run `python3 Install.py "/path/to/original.iso"` on a local drive with hard link support.
3. Wait for the installer to verify the new ISO. Copy `Juiced-2-Enhanced-v001.iso` to `ef0:/ISO/` on PSP Go internal storage or `ms0:/ISO/` on a Memory Stick with ISO support. In PPSSPP, open the finished file directly.

The installer runs offline and keeps the original intact. If you already use a BPS patcher that handles large files, you can apply the included `.bps` directly and check the output hash below.

## First drive

Select **Free Ride** under Career. Highlight **The Phantom** and use **Triangle** to cycle the time of day. Start in **Midnight** and take the bridge. Try the same run in Daylight to see how the surface changes.

During a run, **Triangle** toggles grip and drift by default. **D-pad Down** cycles neon when equipped. Custom bindings can take priority. Open **Options > Controls** to change them.

For your own soundtrack, put MP3s directly in `MUSIC/Juiced 2 Radio/` on your PSP storage. Open **Options > User Radio** and choose **Next track**. The optional indexer in the ZIP helps if the game cannot list your songs.

## Compatibility and known limits

- Only the exact clean US release below is supported. The installer detects a finished v001 image. Other regions, CSOs and older modded inputs are unsupported.
- Engine swaps change power and sound, retain the recipient's chassis and drivetrain layout, and reset tuning and performance packs.
- Side-window decals are disabled to avoid a crash. Existing side layers stay in the save. Front and rear glass still work.
- The overpass lighting filter can show stray glow on steep ramps or at low camera angles.
- The patch output matched the complete Phantom Reflections build with remastered engines byte for byte. The prior PPSSPP checks loaded all 31 layouts with AI in each lighting mode. Those checks cover race starts. Performance on physical PSP Go hardware remains unverified for this release.

## Verify your files

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| Clean US ISO | 1,134,362,624 | `25baa63243cbcbb0df90a7169e666d46b747d50d39fbaffeb9e56cfe7b772e46` |
| Release ZIP | 119,045,171 | `b90536684e6d3f05a35ddd0dc84e9457df6c7503ff15800d560db6cf36bea1da` |
| BPS patch | 160,810,916 | `2dd0319b16c24a3775f3ab64fae404b4f2c13ef02755ced0c920a8e42f8e2b0d` |
| Finished v001 ISO | 1,469,712,384 | `639732417a378c0439d2757368efe75f01ec67881141de132c118722d16b3500` |

Please share the patch and keep your ISO private. This is an unofficial fan project. The original game and trademarks belong to their respective owners. See [credits](Credits.txt) for the artwork and software acknowledgments.
