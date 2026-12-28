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

