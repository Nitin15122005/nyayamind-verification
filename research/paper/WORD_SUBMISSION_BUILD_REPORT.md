# Word submission build and formatting check

**Date:** 2026-11-28 (latest successful build: workflow run 46162476800)  
**Workflow:** [Build journal submission Word files](https://github.com/Nitin15122005/nyayamind-verification/actions/runs/46162476800)  
**Workflow result:** success  
**Workflow artifact:** `nyayamind-word-submission-draft` (artifact ID 15270407660)  
**Workflow artifact SHA-256:** `89c8bdf3410b884a8aa2e7ef884cf3f0f0c3b44d25d6a5b782aa50a602ce6357`

## Generated files

- `anonymous_manuscript.docx`
- `title_page.docx`
- `ESM_1.zip` — author-anonymized supplementary reproducibility archive (Online Resource 1)
- `figures/Fig1.png`
- `figures/Fig2.png`
- `figures/Fig3.png`
- `figures/Fig4.png`

**ESM_1 SHA-256:** `698f2c1ca138e95fbd042e19860aec99428766b40f85667b4b820d072ce6674c`

The anonymous manuscript contains four embedded figures and one editable Word table. Figure 1 is a simplified, high-resolution, author-anonymized architecture diagram. Figures 2–4 are anonymized copies of the canonical empirical plots; project-branded labels and internal source-path footers are removed. The four figure files are also supplied separately using the journal's Fig1–Fig4 naming convention.

## Automated and document-level checks

- Word build completed successfully with Python 3.11 and `python-docx`.
- Anonymous manuscript contains 146 paragraphs, one Word table, and four embedded images.
- No supplied author names, project name, or upstream system name were found in the anonymous manuscript text.
- Main document metadata title is the anonymous manuscript title.
- Abstract: 228 words (journal limit 150–250).
- Keywords: six (journal limit 4–6).
- References: author–year citations and alphabetized reference list.
- Headings: decimal numbering, no more than three levels.
- Figures: four figures cited in consecutive order; captions use bold `Fig.` and figure number with no terminal punctuation.
- Table: Table 1 is cited in the text and has a descriptive caption.
- Generative-AI use is documented in the Methods section and in the AI Use Declaration.
- LibreOffice rendering check: 14-page PDF, US Letter page size; figures, table, declarations, Online Resource 1 citation, and references are present.

## Supplementary archive reproduction

The author-anonymized `ESM_1.zip` contains the controlled benchmark fixture, frozen bare/labelled predictions, metrics, saved cluster-analysis record, paired 209-claim records and metrics, and two standard-library Python reproduction scripts.

Both scripts were executed from the extracted archive. The latest Word-build workflow also completed successfully after the final related-work citation update:

- GOLD-01: **PASS** — 420 paired examples, 59 clusters, point estimates, both confidence intervals, and cluster sign-flip p-value reproduced against the saved record.
- Paired natural-data coverage: **PASS** — 209 claims, 132 versus 147 matches, 15 gains, zero losses, and continuity-corrected McNemar p = 0.0003005976 reproduced against the saved record.

The archive does not contain model weights or a complete environment for rerunning the original generation and verifier inference; this is disclosed in the manuscript.

## Items intentionally not fabricated

The separate title page retains placeholders for affiliations, corresponding-author email, ORCIDs, author contributions, acknowledgements, funding, and competing-interest declarations. These require factual author confirmation. All authors must approve the final manuscript and submission declarations. The original production model-weight revisions remain unpinned and are disclosed as a reproducibility limitation.
