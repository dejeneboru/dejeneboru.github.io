# dejeneboru.github.io

The public page for Boundseal, published at https://dejeneboru.github.io/. The Boundseal code stays in
a private repository; this repository holds only the page.

- `index.template.html`: the landing page.
- `vision.template.html`: the frame for the vision page. Its content comes from
  `../boundseal/docs/vision-and-value.md`, so the vision text lives in one place.
- `build.py`: makes `index.html` and `vision.html`. Set `CONTACT` at the top first.

After changing the vision document or a template:

```bash
python3 build.py
git add -A && git commit -m "Rebuild" && git push
```

GitHub Pages serves the files as they are (`.nojekyll`): Settings → Pages → Deploy from a branch →
`main`, folder `/ (root)`.
