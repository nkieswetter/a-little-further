# The film in ten chapters

Start with the [43 cues](timeline/README.md) for the timing or [all seven briefs](PROMPTS.txt) for the direction. Frame ranges include both endpoints. For overlaps, use the most recent selected take.

| Chapter | Frames | Look for | Brief |
| --- | --- | --- | --- |
| 01 | 0–149 | The silk, the linked joints and the contact shadow | [First millimetre](prompts/01-first-millimetre.txt) |
| 02 | 150–476 | The working wing, its shadow and the turning page | [Last rib](prompts/02-last-rib.txt) |
| 03 | 477–647 | Fixed foot, turning spiral and the camera move | [Turn](prompts/03-turn.txt) · [Restart](prompts/03-resume.txt) |
| 04 | 648–1254 | Silver disc, knot, valley and water | [Open air](prompts/04-06-overnight.txt#L41) · [Changes](prompts/04-06-revision.txt#L38) |
| 05 | 1255–1860 | Shadows, stork, ink, Lilienthal and grass | [Second shadow](prompts/04-06-overnight.txt#L100) · [Final bank](prompts/07-10-overnight.txt#L237) |
| 06 | 1861–2541 | Balance, date, rail, failed attempt and broken skid | [First attempt](prompts/04-06-overnight.txt#L128) · [Changes](prompts/04-06-revision.txt#L112) |
| 07 | 2542–3300 | Repair, compression, engine catch, restraint and release | [Return](prompts/07-10-overnight.txt#L50) |
| 08 | 3301–3963 | Outboard camera, lift, near miss and touchdown | [Twelve seconds](prompts/07-10-overnight.txt#L104) |
| 09 | 3964–4512 | Muslin, Earth, amber film and lacing | [Thread](prompts/07-10-overnight.txt#L139) |
| 10 | 4513–5123 | Foot, hover, swatch and title | [Another sky](prompts/07-10-overnight.txt#L178) |

The revised stork, Ardea, occupies F1287–1405. The full edit retains F2846–3148. The alternate 01B edit in the cue sheet was set aside.

## Inside the finished cut

Each link opens the selected scene. In the same folder, `project.json` holds the shot plans, `art.py` builds or loads the surface artwork, and the GLSL files describe the materials. [The shot list](film/SHOTS.md) gives the exact frame ranges and plans. [Artwork locations](film/ARTWORK.md) traces shared maps back to a single copy.

| Chapter | Selected source in screen order |
| --- | --- |
| 01 | [E13 · silk and wooden wing](film/01/Edits/E13/subject.py) |
| 02 | [E17 · wing and page](film/02/Edits/E17/subject.py) · [Cloth loads](film/02/Edits/E17/vellum.py) |
| 03 | [E03 · base take](film/03/Edits/E03/subject.py) · [E04 · replacements at F526–536 and F605–632](film/03/Edits/E04/subject.py) · [Cut](film/03/Studio/cut.py) |
| 04 | [Rag](film/R01/Edits/E02/subject.py) · [Hitch](film/R01/Edits/E10/subject.py) · [Original F887–918](film/04/Edits/E12/subject.py) · [Reach](film/R01/Edits/E14/subject.py) |
| 05 | [Waterline](film/R01/Edits/E15b/subject.py) · [Ardea](film/Flight/Edits/E09/subject.py) · [Ink](film/05/Edits/E07/subject.py) · [Hill](film/05/Edits/E10/subject.py) · [Grass](film/05/Edits/E15/subject.py) · [Golden](film/R01/Edits/E19d/subject.py) around [Notch](film/R01/Edits/E19f/subject.py) |
| 06 | [Balance](film/06/Edits/E05/subject.py) · [Gauge](film/06/Edits/E06/subject.py) · [December](film/R01/Edits/E20/subject.py) · [Slope](film/R01/Edits/E36a/subject.py) · [Broken skid](film/R01/Edits/E34b/subject.py) · [Original dark tail](film/06/Edits/E14/subject.py) |
| 07 | [Repair](film/Flight/Edits/E01b/subject.py) · [Chain](film/Flight/Edits/E02d/subject.py) · [Start](film/Flight/Edits/E02b/subject.py) · [Restraint](film/Flight/Edits/E03e/subject.py) · [Sand](film/Flight/Edits/E03c/subject.py) · [Roll](film/Flight/Edits/E04e/subject.py) |
| 08 | [Mounted camera and flight](film/Flight/Edits/E05g/subject.py) · [Cloth](film/Flight/Edits/E05g/muslin.py) |
| 09 | [Thread and Earth](film/Flight/Edits/E06g/subject.py) · [Film, packet and rotors](film/Flight/Edits/E07h/subject.py) |
| 10 | [Foot, climb, wide view and fade](film/Flight/Edits/E08g/subject.py) · [Return under the panel](film/Flight/Edits/E07h/subject.py) · [Closing lettering](film/Flight/Studio/closing.py) |

**Three changes to try on paper.** Alter the shortening in [`pull`](film/01/Edits/E13/tendon.py#L55) and follow it through the two joints. Change `heel` in [`carriage`](film/Flight/Edits/E09/subject.py#L53) for the stork’s bank, then follow the lag in [`resilient`](film/Flight/Edits/E09/ciconia.py#L320). For the second dip, [`NEAR`](film/Flight/Edits/E05g/coast.py#L53) sets the clearance at F3500 to 0.0791 m. The [attitude curve](film/Flight/Edits/E05g/coast.py#L20) controls the roll.

**Shared work.** [Lens and geometry](film/Flight/Edits/E05g/airkit.py) · [Turned parts](film/Flight/Edits/E05g/turningkit.py) · [Flyer](film/Flight/Edits/E05g/brothers.py) · [Helicopter](film/Flight/Edits/E08g/craft.py) · [Packet](film/Flight/Edits/E07h/amulet.py) · [Measured handoffs](film/continuity.json). Local modules follow the edit that used them. Compare the superseded [first bank](film/05/Edits/E04/ciconia.py) and [Pinions](film/R01/Edits/E17b/ciconia.py) with [Ardea](film/Flight/Edits/E09/ciconia.py).

**Assembly.** [R01 decisions](film/R01/Studio/finish.py) · [Nine dark frames](film/R01/Studio/precision.py) · [Full chapter order](film/Flight/Studio/chapters.json) · [Date and distance](film/Flight/Studio/letters.py) · [Joined cuts](film/Flight/Studio/assemble.py) · [Final bank substitution](film/Flight/Studio/redress.py). The full cut includes both Spindrift and Holdback.

**What stays out.** The scenes depend on private ASHEN functions including `studio`, `forms` and shader helpers. The edit scripts refer to original media, locks and local measurements that stay private. Their paths show how the pictures were joined. The shot plans retain local frame numbering. The production used NumPy, Pillow, OpenCV, imageio-ffmpeg and FFmpeg. No libraries, fonts, reference recordings, music or movies are included. The Baskerville font is named by filename only. See [rights](RIGHTS.md).
