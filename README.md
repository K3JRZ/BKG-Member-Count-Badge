# BKG member-count badge

A live badge showing the current number of **Brass Knuckle Gang** members
(data from [bkg.club](https://www.bkg.club/)). It works anywhere an image can be
embedded, including QRZ.com bio pages, where JavaScript is not an option.

## Use it (this is all most people need)

No GitHub account, no setup. Just paste this into a QRZ bio, WordPress HTML block, or any web page:

```html
<div style="display:inline-block;text-align:center;">
<a href="https://www.bkg.club/" target="_blank" rel="noopener"><img src="https://k3jrz.github.io/BKG_Badge/bkg-badge.svg" alt="Current # of BKG members"></a><br>
<span style="font-size:13px;"><a href="https://github.com/K3JRZ/BKG_Badge" target="_blank" rel="noopener">Created by Jeff K3JRZ. Click here to put on your website/QRZ profile.</a></span>
</div>
```

To make it smaller or larger, add a `width` attribute (the height scales automatically):

```html
<img src="https://k3jrz.github.io/BKG_Badge/bkg-badge.svg" width="400" alt="Current # of BKG members">
```

The raw number is also available as JSON at
`https://k3jrz.github.io/BKG_Badge/bkg-count.json`.

The count refreshes about once an hour. Browsers and QRZ may cache the image
a little longer; add `?v=2` to the image URL to force a refresh.

## How it works

A GitHub Action (`.github/workflows/update-badge.yml`) runs hourly, runs
`generate_badge.py` to read the member count from bkg.club, rewrites
`bkg-badge.svg` and `bkg-count.json`, and commits them if the number changed.
GitHub Pages serves those files. Everyone who embeds the badge loads the same
static file, so bkg.club is only contacted about 24 times a day in total.

## Host your own copy (optional)

Most people can skip this section. It's only for someone who wants to run their own
separate copy of the badge instead of using the shared one above.

1. Create a **public** repository named `BKG_Badge` and upload these files,
   keeping the `.github/workflows/` folder structure.
2. **Settings → Pages → Build and deployment**: Source = *Deploy from a branch*,
   Branch = `main`, folder = `/ (root)`. Save.
3. **Actions** tab → *Update BKG badge* → **Run workflow** to run it once now.
   (If Actions asks you to enable workflows, do that first.)
4. After a minute or two, open
   `https://k3jrz.github.io/BKG_Badge/bkg-badge.svg` to confirm it works,
   then replace `k3jrz` in the embed code above with your GitHub username.

## Customize

Edit the constants at the top of `generate_badge.py`: label text, emoji,
colors, font size, and `SCALE`. The badge uses the Bangers font, embedded in the
SVG (a subset is stored in `Bangers-subset.woff2`) so it displays correctly even
when used as an `<img>`.

## Notes

- Free: standard GitHub-hosted runners are free on public repos, and Pages is
  free for public repos.
- GitHub may disable scheduled workflows in a public repo after about 60 days
  without repo activity. If the badge stops updating, re-enable the workflow
  from the Actions tab.
- The script reads the `MEMBERS:` line on the bkg.club home page, falling back
  to the highest `BKG #` number. If that page changes, the script exits with
  an error and the last good badge stays in place.
- Created by Jeff, K3JRZ (BKG #454 Delaware OG).

## License

MIT License. See the `LICENSE` file.

The Bangers font is by Vernon Adams and The Bangers Project Authors, licensed under the SIL Open Font License 1.1 (see `Bangers-OFL.txt`).
