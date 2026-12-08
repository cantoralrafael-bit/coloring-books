# Building books with GitHub Actions

Books are built on GitHub's servers, so nothing needs installing locally.
Standard runners are free on public repositories.

## One-time setup

1. Put these files in your copy of the repo (fork, or your own repo):
   - `.github/workflows/build-coloring-book.yml`
   - `pollinations_client.py`
   - updated `coloring_book_generator.py` and `cover_generator.py`
2. Optional but recommended: create a free key at https://enter.pollinations.ai,
   then in the repo go to **Settings → Secrets and variables → Actions →
   New repository secret**, name it `POLLINATIONS_API_KEY`, and paste the key.
   Without it, the anonymous tier works but allows ~1 image per 15 s
   and may add a watermark.

## Making a book

1. Open the **Actions** tab → **Build coloring book** → **Run workflow**.
2. Pick a theme, page count, optional title and line weight → **Run workflow**.
3. When the run finishes (about 15–25 min for 30 pages without a key),
   open it and download the book from **Artifacts**: the PDF interior,
   the cover image, every page PNG, and `metadata.json`.
   Artifacts are kept for 30 days.

The run summary shows how many pages succeeded. The run fails if no PDF
was produced, and warns if some pages were skipped.

## Automatic weekly build

Uncomment the `schedule:` lines in the workflow to build one book every
Monday at 12:00 UTC.

## Before uploading to KDP

- KDP paperbacks need at least 24 pages; the PDF has one image per page,
  so review it and consider adding blank backs if you want single-sided art.
- The generated cover is front-cover art only. KDP needs a full wrap
  (back + spine + front) sized by page count: use KDP's cover template
  or Cover Creator with this image as the front.
- AI-generated content must be disclosed during KDP setup.
