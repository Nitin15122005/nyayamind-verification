# Word submission build and formatting check

**Date:** 2026-11-28  
**Workflow:** [Build journal submission Word files](https://github.com/Nitin15122005/nyayamind-verification/actions/runs/46161660339)  
**Workflow result:** success  
**Artifact:** `nyayamind-word-submission-draft` (artifact ID 15269902120)  
**Artifact SHA-256:** `867299fbecf61af69f227c1d36b4fe618d546f87beaf4fa9be31d04a7f7ab5ec`

## Generated files

- `anonymous_manuscript.docx`
- `title_page.docx`
- `figures/Fig1.png`
- `figures/Fig2.png`
- `figures/Fig3.png`
- `figures/Fig4.png`

The anonymous manuscript includes four embedded figures and one editable Word table. Figure 1 is a simplified, high-resolution, author-anonymized architecture diagram. Figures 2–4 are anonymized copies of the canonical empirical plots; project-branded labels and internal source-path footers are removed. The four figure files are also supplied separately using the journal's Fig1–Fig4 naming convention.

## Automated and document-level checks

- Word build completed successfully with Python 3.11 and `python-docx`.
- Anonymous manuscript contains 145 paragraphs, one Word table, and four embedded images.
- No supplied author names were found in the anonymous manuscript text.
- Main document metadata title is the anonymous manuscript title.
- Abstract: 228 words (journal limit 150–250).
- Keywords: six (journal limit 4–6).
- References: author–year citations and alphabetized reference list.
- Headings: decimal numbering, no more than three levels.
- Figures: four figures cited in consecutive order; captions use bold `Fig.` and figure number with no terminal punctuation.
- Table: Table 1 is cited in the text and has a descriptive caption.
- Generative-AI use is documented in the Methods section and in the AI Use Declaration.
- LibreOffice rendering check: 14-page PDF, US Letter page size; figures, table, declarations, and references are present in the rendered output.

## Items intentionally not fabricated

The separate title page retains placeholders for affiliations, corresponding-author email, ORCIDs, author contributions, acknowledgements, funding, and competing-interest declarations. These require factual author confirmation. The repository URL is withheld from the anonymous manuscript; a blinded reviewer-access archive still needs to accompany the submission. The original production model-weight revisions remain unpinned and are disclosed as a reproducibility limitation.

This build confirms file generation and document structure; it is not a journal acceptance or a claim that every submission declaration is complete.
