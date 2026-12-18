# PSP mode

This fork makes XMB5 look like the PSP XMB instead of the PS3 one. It is on by default.
Set `xmbPspMode: false` in your theme to get the PS3 look back.

What PSP mode changes (first round):

| Part | PS3 look (XMB5) | PSP mode |
| --- | --- | --- |
| Category bar | focused icon centred at x 566, 203 px spacing, big focused icon | focused icon 2nd from the left (x 406), 266 px spacing, all icons bright |
| Category icons | PS3 glass icons | white glass PSP-style icons (`theme/make_psp_icons.py`, drawn from geometry) |
| Category name | lilac, under the bar | white, only under the focused icon |
| Items | text at x 683, 30/34 px | text at x 519, 36/38 px, wider row spacing |
| Focused item | title + description | title, thin white rule, description under it |
| Clock | framed box with an analog dial | `MM/DD  HH:MM` + battery icon, no frame |
| Hints | "△ : Options" bottom right | hidden |
| Background | PS3 wave videos (`xmbwaves/`) | your own wave video `/user/data/XMB5/xmbwaves/XMB5_Wave_PSP.mp4` if it is there (plays exactly as recorded, 1080p H.264 seamless loop); else your wallpaper `/user/data/XMB5/psp_wallpaper.png` (or `.jpg`), else the month's PSP colour; white PSP wave drifting over it (`theme/make_psp_wave.py`), no video |
| Item icons | PS3 glass icons | PSP-style white glyphs (games, photos and music keep their pictures) |

All numbers live in `PSP_LAYOUT` at the top of `xmb_patch/xmb_native_bundle.js`. They were measured
on a PSP screen (480x272) and scaled to 1920x1080.

## Workflow

1. Edit `xmb_patch/xmb_native_bundle.js` (renderer) or `xmb_patch/xmb_extension.js` (host).
2. `python3 xmb_patch/embed_native_bundle.py` copies the renderer into `xmb_extension.js` and `theme/theme.js`.
   Host edits outside the bundle must be made in both files (`python3 xmb_patch/patch_xmb.py` checks they match).
3. `python3 theme/make_psp_icons.py` and `python3 theme/make_psp_wave.py` regenerate the icons, wave and month colours in `theme/particles/`.
4. Check the layout on the PC: `tools/psp_preview/` (see its README).
5. Build the ELF (`docs/BUILDING.md`).

## Not done yet

- The month colours are approximate (`MONTHS` in `theme/make_psp_wave.py`).
- PSP sounds, the PSP options menu (the side panel) and PSP submenu motion.

## Building without the original media

The public repo has no PS3 sounds, wave loops, Rodin font or glow slices. Build anyway with:

```bash
python3 xmb_patch/embed_media.py --allow-missing   # empty media symbols
./scripts/build_zhithemes.sh
```

Such an ELF does not overwrite the media that an official XMB5 release already put on the console,
so run an official XMB5 release once first. Navigation sounds are read from
`/user/data/XMB5/sounds/<cursor|category|decide|cancel|ok|ng>.s16le` (raw 48 kHz stereo s16le), for example:

```bash
ffmpeg -i cursor.wav -f s16le -ar 48000 -ac 2 cursor.s16le
```
