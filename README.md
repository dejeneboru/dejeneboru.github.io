# dejeneboru.github.io

The public page for Boundseal, published at https://dejeneboru.github.io/. The Boundseal code stays in
a private repository; this repository holds only the page.

- `index.template.html`: the page.
- `build.py`: makes `index.html` with the contact filled in (set `CONTACT` or `FORM_URL` at the top).

After a change:

```bash
python3 build.py
git add -A && git commit -m "Update the page" && git push
```

GitHub Pages serves the files as they are (`.nojekyll`): Settings → Pages → Deploy from a branch →
`main`, folder `/ (root)`.
