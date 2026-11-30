# The Vintage mark

A V drawn as data. The left arm is a figure's history. The right side is the same figure printed
twice: the faint arm is its first release, and the orange arm is the revision on top. Vintage
keeps both.

When it moves, the left arm draws first, then the first release, which fades as it ages. Then the
revision swings up and away from it. Under reduced motion it shows the final state.

| File | Use |
|---|---|
| `logo-dark.svg` | Mark and name for dark backgrounds, animated once |
| `logo-light.svg` | Mark and name for light backgrounds, animated once |
| `mark.svg` | Mark alone on ink, still. For avatars and icons |
| `social.svg` | Source of `web/public/social.png`, the 1280 by 640 link preview |

The logo files embed Bricolage Grotesque (SIL Open Font License), because an SVG shown as an
image cannot load fonts from elsewhere. `social.svg` also embeds IBM Plex Mono (same licence).

| Colour | Hex |
|---|---|
| Ink | `#0e1311` |
| Bone | `#ece6da` |
| Safelight | `#f0532f` |

In the website the mark is `web/src/lib/Mark.svelte`, and the favicon is drawn inline in
`web/index.html`.

To make `social.png` again, open `social.svg` in a browser at 1280 by 640 and take a
screenshot, for example with Edge:

```
msedge --headless --hide-scrollbars --window-size=1280,640 --screenshot=social.png social.svg
```
