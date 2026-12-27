# Rendered and grown faces

The faces that are rendered in 3D or grown by a simulation. The digit is always made by what the face is about. Little or
nothing lies around it, and most backgrounds are dark: on the clock that looks best.

| File | |
|---|---|
| `faces3d.py` | Eight faces of their own: glass, a city, a watch, satin, a shadow, X-rays, one-bit, a house |
| `faces2d.py` | Four that are calculated: crystals, a river, iron filings, lines |
| `series.py` | The themed series: reads a list of faces, and combines the files below |
| `specs-*.txt` | Those lists. One line is one face: name, way to build it, font, material, options |
| `build.py` | Ways to build a digit: solid, blown up, melting, furry, broken, a heap, a rope, bones, a hole... |
| `mats.py` | Some 170 materials, all calculated |
| `things.py` | Things to build with: made here, motifs that are made solid, and models |
| `fk3d.py` | Scene, camera, light, letters |
| `specs.mjs` | Checks a list and turns it into what `series.py` reads |
| `sheet.py` | One digit of many faces on a sheet, to judge them |
| `run.sh`, `pack.mjs` | Makes the faces of `faces3d.py` and `faces2d.py`; packs pictures into sets for the clock |

## Making some

Set `FACEKIT` to a folder with `blender/` ([Blender](https://www.blender.org) 5.3, portable), `venv/` (Python with numpy, scipy and
pillow), `fonts/` and `assets/` (`fluent/`, `polyhaven/`, `kaykit-*/`). These aren't in the repository: get them from the
places below. Set `FACEKIT_FONTS` to the fonts folder.

```sh
node specs.mjs specs-1.txt series.json
"$FACEKIT/blender/blender.exe" -b --python series.py -- series.json pictures --names 2     # Look at these first
python sheet.py pictures sheet_ 2 series.json
"$FACEKIT/blender/blender.exe" -b --python series.py -- series.json pictures               # Then the rest. It goes on where it was
node pack.mjs pictures packed face ...
node ../check.mjs packed --against ../../../clock-faces/8bit                                # Readable, and unlike the others?
node ../add.mjs packed series.json                                                         # Into the collection
```

A picture takes 10 to 20 seconds without a graphics card, so a face some three minutes.

## Whose work is in them

- **Letters**: fonts from [Google Fonts](https://github.com/google/fonts) under the SIL Open Font License. Only pictures made with them
  are published, not the fonts. The lists in `specs-*.txt` say which face has which font.
- **Motifs**: [Fluent Emoji](https://github.com/microsoft/fluentui-emoji) by Microsoft, [MIT](LICENSE-fluent-emoji.txt), made solid here.
- **Models**: [Poly Haven](https://polyhaven.com) and [KayKit](https://github.com/KayKit-Game-Assets) by Kay Lousberg, both CC0.
- **Paintings**, all in the public domain: [which ones, and from where](PAINTINGS.md).
- **Everything else**, the materials included, was made here: [CC BY-NC 4.0](../../../LICENSE).

`paintings.py` makes faces from [famous paintings](PAINTINGS.md), `lettering.py` in the manner of famous lettering and of painters, `cinema.py` in that of pop art and other waves in art, `movies.py` has another film for each digit, `mixed.py` another game or painting, `tales.py` another fairy tale, clock or decade, `worlds.py` another city, invention or kind of music, `outings.py` another month, animal or sport, and `daily.py` another dish, invention or trade. They don't need Blender.
