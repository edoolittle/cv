# Curriculum Vitae

These are the LaTeX sources for my academic CV.

**Download** the latest compiled PDF:
[cv.pdf](https://raw.githubusercontent.com/edoolittle/cv/pdf/cv.pdf)

## Three editions from one record

Run `make` with [Tectonic](https://tectonic-typesetting.github.io) installed
(see `environment.yml`). To build one edition, run e.g. `make cv-brief.pdf`.

| Output | Source | Scope |
| --- | --- | --- |
| cv.pdf | cv.tex | Full record with citation and acknowledgment appendices |
| cv-standard.pdf | cv-standard.tex | Academic CV with selected service and presentations |
| cv-brief.pdf | cv-brief.tex | Selected appointments, awards, research, teaching and service |

Edit **cv.tex** only. The two wrappers set `\CVEdition` to 1 (brief) or 2
(standard) before reading the shared file. The default is 3 (full).
An unmarked row appears in every edition that contains its section.
For subsequent rows, include the leading row separator inside
`\StandardPlus{...}` (standard and full) or `\FullOnly{...}` (full only).
Use the existing edition conditionals outside tables for whole sections.
Keep the first row visible in every edition that includes its table.

Check page breaks after editing. `make show` opens the full CV on macOS
or Cygwin and `make clean` removes the three generated PDFs.

## Layout checks

With Tectonic and Python 3.12 available, install the PDF reader in your
Python environment with `python -m pip install PyMuPDF==1.26.6` and run
`make check`. This builds all three editions, runs synthetic regression
tests and inspects every PDF page. There is no fixed page count.

GitHub Actions lists findings by file and page in the run summary.
Download the **cv-editions** artifact to inspect the pages, even when
the layout check fails.

* Errors block publication. Examples include isolated DOI or arrow labels,
  text beyond the margins, empty pages, bad footer numbering, stranded
  headings, missing rules, spacing outside 7–16 pt below a section rule,
  and appendices missing or starting partway down a page.
* Warnings invite visual review without blocking publication. These include
  possible split entries, unusually wide word spacing, gaps outside 10–22 pt
  above headings, and more than 150 pt unused above the footer.

These are visual heuristics for this template. If the fonts, heading sizes,
19 mm margins or footer position change, revisit the measurements in
`scripts/check_layout.py` and the examples in `scripts/test_layout.py`.

## Hyperlink and DOI audit

In GitHub Actions, open the **compile-pdf** run summary for a list of
findings by edition and page. Download **cv-link-report** for the full
inventory. The **Audit links and DOIs** job runs after a successful build,
using the three PDFs from that run. Findings are advisory and do not stop
publication. A failure in the checker itself fails the audit job.

* **Broken** means a malformed destination (including an accidental local
  file), a malformed DOI, or HTTP 404/410 after a retry. The report
  distinguishes a DOI the resolver cannot find from a DOI that resolves
  to a missing publisher page.
* **Review** covers timeouts, DNS and certificate failures, blocked requests,
  rate limits, redirect loops and other uncertain responses.
* **OK** means the final server returned a successful HTTP status. The
  checker follows redirects and reads response headers. It cannot verify
  article identity, paywall access, in-page anchors or error pages served
  with status 200. Email addresses are checked for syntax only.
* **Verified** means a manual check is on record and the audit returned
  the same uncertain response. The full report retains these entries and
  their evidence. The warning list omits them.

### Recording a manual review

Every live run still requests every URL. After checking a destination,
add one row to `scripts/verified_links.csv` with its exact PDF URL, the
original review reason (including any DOI prefix, host and HTTP code),
the date in YYYY-MM-DD format and a short description of the evidence.
Use plain URLs, e.g. `&` instead of HTML entities. If a result changed,
omit the appended `(previously: ...)` text. Update an existing row only
after checking the destination again.

A different URL, review reason, HTTP code or reported host receives no
exemption. Broken links always appear. Successful requests count as OK.
The comparison uses the last manually approved result, not the previous
automated run. Timeout and certificate errors are compared by error type
and DOI resolution status because the report has no final host for them.

The initial records cover 31 pages, 45 resolved DOIs and four files
reached in a browser. File access may depend on sign-in. DOI resolution
does not establish access to the publisher's full text.

Identical destinations share one result across all pages. The audit
contacts the linked sites, including the DOI resolver and publishers,
without uploading the PDFs. It uses up to 12 workers, two per host.

With the layout dependencies installed, run `make check-links` for the
same audit locally. Use `LINK_FLAGS=--offline` to check syntax only, or
`LINK_FLAGS=--strict` to exit unsuccessfully for broken links. The full
report is written to `link-report.md`.

## Deployment

Pull requests and pushes to `cv-editions` and `main` build all three PDFs
as the **cv-editions** workflow artifact. Only pushes to `main` publish
them to the `pdf` branch. The existing download URL continues to serve
the comprehensive edition.

## Template

You're free to reuse and modify this template under the terms of the BSD
3-clause License (see `LICENSE.txt`).

To use it:

* Click on the ["Use this template"](https://github.com/edoolittle/cv/generate)
  button to grab a copy of the repository.
* Install Tectonic, either from their website or using the conda
  `environment.yml` file provided in the repository.
* Fill out the variables and fields in the `.tex` file.
* Compile the PDF to check the results with `make show`.
* Push your changes and GitHub Actions should do its magic and make the PDF
  available at `https://github.com/YOURUSERNAME/cv/raw/pdf/cv.pdf`.

### About

This project is adapted from
["leouieda/cv"](https://github.com/leouieda/cv), with some corrections
and improvements.  It builds on GitHub using Tectonic on pushes to main, but you can build it on your local machine too, with your local
LaTeX environment, which you should do to check your work before
pushing it to your GitHub site.  I have also added "make commit" and
"make push" instructions to the Makefile, but it is probably better if
you commit and push using custom git commands (or however you would
normally interact with GitHub).

I find the CV to be quite readable, with important information easily
accessible, and the typesetting is better than a typical effort with
Microsoft Word.

I have left some of the original leouieda CV in cv.tex, in comments,
but I may eventually remove it.

### Original Documentation by leouieda

I decided to make my own template after using `moderncv` for a while.
I wanted a cleaner look and something that is more unique (as much as
an academic CV can be).  It was also a chance for me to learn some
LaTeX templating (and procrastihack a little).

## License

All LaTeX template source code is distributed under the [BSD 3-clause
License](https://opensource.org/licenses/BSD-3-Clause).

