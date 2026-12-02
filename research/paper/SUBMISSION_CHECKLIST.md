# Submission checklist: diagnostic manuscript v2

**Date:** 2 December 2026. **Sources:** `NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v2_ANONYMISED.md` and `NYAYAMIND_TITLE_PAGE_v2.md`, built by `build_submission_docs.py`; Online Resource 1 built by `build_esm_v2.py`. **Builds checked:** local builds with the committed scripts. CI builds the same files on push (workflow "Build journal submission Word files").

**Source of the rules.** These are the rules listed by the research lead. The publisher's guideline pages could not be read from this environment, because every link.springer.com and www.springer.com URL redirected to a sign-in page. Confirm each rule against the current guidelines before submitting.

**Result: 13 of 13 PASS.**

| # | Rule | Result | Evidence |
|---|---|---|---|
| 1 | Double-blind: the manuscript file identifies no author | PASS | Every part of `anonymous_manuscript.docx` was scanned: text, tables, core and app properties, custom XML, attributes and the metadata chunks of the 7 embedded images. No author name, email, "NyayaMind", "SPIT", "Sardar Patel", GitHub URL or username, and no absolute path, was found. The only match is "Sharma A", a different co-author in Joshi et al. (2024) and Vats et al. (2023). Core properties: author, last modified by, comments and keywords are empty. The embedded images carry no metadata. |
| 2 | Double-blind: figure files identify no author | PASS | `Fig1.pdf`–`Fig7.pdf` were scanned, raw and with streams decompressed: no matches. Document information is limited to Creator and Producer ("Matplotlib … 3.11.2") and a creation date. |
| 3 | Double-blind: author details and declarations in a separate title page | PASS | `title_page.docx` is built separately from `NYAYAMIND_TITLE_PAGE_v2.md` (authors, affiliations, emails, declarations). The manuscript states that these are in the separate title page. |
| 4 | Double-blind: supplementary material is anonymised | PASS | `ESM_1.zip` (13 files): no identifying string or absolute path in any file name, file content or zip metadata. The archive comment, member comments and extra fields are empty, timestamps are fixed at 1980-01-01, and permissions are uniform. The build refuses to finish if any identifier remains, and an independent scan found none. The inputs needed no removals. |
| 5 | Word format | PASS | `anonymous_manuscript.docx` (7 figures, 5 tables) and `title_page.docx` build without errors. |
| 6 | Abstract of 150–250 words | PASS | 223 words. |
| 7 | 4–6 keywords | PASS | 6: legal NLP; natural language inference; claim verification; citation verification; statutory provisions; hallucination. |
| 8 | Author-year references | PASS | In-text citations are author-year. There are 36 entries, alphabetical by first author, with the three Kim et al. entries in chronological order. Every in-text citation has an entry and every entry is cited. 5 random entries were checked against Crossref, arXiv and the ACL Anthology: all exist, with capitalisation differences only. Demir and Canbaz (2026) is cited as arXiv:2610.10971. The ICAIL DOI that its arXiv page lists (10.1145/3836937.3836948) returned 404 from doi.org and Crossref on 2 December 2026. |
| 9 | Declarations | PASS | The title page has Funding, Competing interests, Ethics approval, Consent to participate, Consent for publication, Data and code availability, Author contributions and Use of generative AI. |
| 10 | Use of AI described in Methods | PASS | Section 5.4, "Use of generative AI", is in Section 5, "Models and Analysis". |
| 11 | ESM naming, caption and content | PASS | The file is named `ESM_1.zip`. The manuscript refers to it as "Online Resource 1" (Section 5.2 and Data and Code Availability), and its README is titled "Online Resource 1" with the paper title. Its contents match the manuscript's description; each check below was run on an extracted copy: `diagnostic_stats.py` reproduces both shipped statistics files exactly; the Section 5.3 cluster analysis of the pinned GOLD-01 predictions reports PASS against the saved record; and `make_figures.py` redraws Figures 1, 3, 4, 5, 6 and 7 pixel-identically. Figure 2 redraws with identical content but 31 pixels wider, a font-measurement difference between machines. |
| 12 | Figures cited in numerical order, each with a caption | PASS | First citations run Figure 1, 2, 3, 4, 5, 6, 7, each before its figure. In the .docx, each figure fills the 6.5-inch text width with its "Figure N." caption directly below it, in caption style. |
| 13 | Tables cited in numerical order, each with a caption | PASS | First citations run Table 1, 2, 3, 4, 5, each before its table. Each has a "Table N." caption above it, in caption style. |

## Upload

Upload only the files in `submission/` of the Word-build artifact:

- `anonymous_manuscript.docx`
- `title_page.docx`
- `ESM_1.zip`
- `Fig1.pdf` to `Fig7.pdf`

The artifact also contains superseded files under `superseded/`, including a draft that is **not anonymised**.
