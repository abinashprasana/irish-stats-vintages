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

The logo files embed Bricolage Grotesque (SIL Open Font License), because an SVG shown as an
image cannot load fonts from elsewhere.

The logo files use ink `#0e1311`, bone `#ece6da` and orange `#f0532f`.

## The website

An Irish bog adds a layer each year and keeps everything beneath it, which is what Vintage does
with figures. The page starts in morning light and ends at the clay.

| Colour | Hex | Used for |
|---|---|---|
| Sky, mist | `#b9cbd6`, `#eef0ea` | The first screen |
| Ink | `#16211f` | Text on light ground |
| Deep peat | `#1e1517` | The ground of every later section |
| Bog cotton | `#f6f4ec` | Text on dark ground |
| Bog asphodel | `#f2b51d` | What is known now. Never text on a light ground |
| Heather | `#7a2e5c`, `#e08cbb` on dark | What was first published |

Headings are set in Literata and everything else in Schibsted Grotesk, both under the SIL Open
Font License.

The painting, the plants and the three models (corer, bog oak, moss) were made with AI tools on
Higgsfield in December 2026 and are in `web/public/art` and `web/public/models`. The ground and
the core are not pictures: they are drawn from the archive's own data. `social.png` is the
painting with the page's question set over it.

Everything that moves answers to one wind, in `web/src/lib/wind.js`. Its speed, and how fast the
plants swing and settle, follow measurements of crops filmed in a field
([Py, de Langre and Moulia 2006](https://yakari.polytechnique.fr/Django-pub/documents/py2006rp-1pp.pdf)).
How the bog plants differ from those crops, and how often the birds beat their wings, are
judged by eye. A button stops all of it, and it starts stopped for anyone who has asked their
device for less motion.
