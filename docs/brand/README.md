# The Vintage mark

A V dug down through the ground. Sky fills the cut. The gold line along its edge is the newest
layer, which is what's known now, and the older layers lie under it. The circle is a core seen
from the end.

When it moves, the ground starts flat and the cut goes down through it, once, in a little over a
second. The oldest layer gives first. Under reduced motion it is simply there. On the website it
plays on arrival, when you point at it, and again at the bottom of the page.

| File | Use |
|---|---|
| `logo-light.svg`, `logo-dark.svg` | Mark and name for light and dark backgrounds, animated once |
| `mark.svg` | Mark alone, still. Works on light and dark, down to 16 px |
| `mark-one-colour.svg` | For print, stamps and anywhere with a single colour. Takes the colour of the text around it |
| `icon-512.png` | Square, for profile pictures |

The name is Literata SemiBold turned into shapes, so the files need no font. Leave clear space of
a quarter of the mark's height around it. The shape is worked out in `web/src/lib/mark.js`: every
layer is as thick on the slope as on the flat.

| Part | Hex |
|---|---|
| Sky | `#92b3c1` |
| Newest layer | `#f2b51d` |
| Older peat | `#b9814f`, `#6b4033` |
| Name | `#16211f` on light, `#f6f4ec` on dark |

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
