# Picture faces, step by step

A picture face is fourteen pictures: 0 to 9, `colon`, `space`, `am` and `pm`. Before making more, ask whether they're wanted: there are plenty, and the owner is thinning them out.

1. **Look at what there is**: `node tools/facekit/catalog.mjs --tags` and the galleries in `clock-faces/`. If the recipe exists with another subject, don't make it.
2. **Choose what each digit shows**, with the best subjects on 0, 1 and 2 ([why](SKILL.md#not-every-digit-is-seen-as-often)). Something else on each digit works if each has a look of its own:
   `movies_classic`, `decades` and `music_styles` stayed. With only another object on each it didn't: dishes, animals and inventions went.
3. **Draw it as a function in one of the scripts** in `tools/facekit/render/`: `movies.py`, `worlds.py` and `daily.py` for scenes with something else on each digit, `lettering.py` for typography,
   `paintings.py` for paintings. They draw SVG at twice the size, without Blender. Another font than the neighbours in that file.
4. **Look at all fourteen next to each other**, and at one at its real size, 135 x 240. Is each subject clear without its name? Is the digit?
5. **Show it.** Then pack and add:

```sh
cd tools/facekit
node render/pack.mjs pictures packed face ...
node check.mjs packed --against ../../clock-faces/8bit      # Readable, and unlike the others?
node add.mjs packed categories.json                         # Into the collection
python squeeze.py                                           # The small versions
node catalog.mjs                                            # Categories and search words
```

`check.mjs` finds copies, not cousins. For those, compare what the pictures look like with a model for images, such as DINOv2 or CLIP: give both the digits 2, 3, 5 and 8 of each face, subtract the
mean, and take the cosine. Above 0.75 it was the same face in other colours, above 0.55 mostly the same recipe.

3D (`series.py`, with Blender) does well for one object with a clear shape, such as glass, a balloon or a carved pumpkin. It didn't for scenes, and takes three minutes a face.

On the clock they're used with 4 bits per pixel, some 60 KB a face. Pictures with many soft colours lose the most: look at that version too.
