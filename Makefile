# Rules for compiling the PDF from the LaTeX sources and displaying the output

# Full CV and edition wrappers
TEX = cv.tex cv-standard.tex cv-brief.tex
# The PDF file
PDF = $(patsubst %.tex,%.pdf,$(TEX))

# Rules for building, opening, and cleaning the PDF output
.PHONY: all show clean add status push pull commit
all: $(PDF)

cv-standard.pdf cv-brief.pdf: cv.tex

%.pdf: %.tex
	tectonic -X compile $<

show: $(PDF)
	open $< &> /dev/null || cygstart $<

add:
	@read -r -p "File(s) to add: " FTA ; \
	git add $$FTA

status:
	git status

push:
	git push

pull:
	git pull

commit:
	@read -r -p "Type commit message: " MSG ; \
	git commit -a -m "$$MSG"

clean:
	rm -f $(PDF)

