# Submission checklist: diagnostic manuscript v2

**Date:** 2 December 2026. **Files:** `NYAYAMIND_DIAGNOSTIC_MANUSCRIPT_v2_ANONYMISED.md`, `NYAYAMIND_TITLE_PAGE_v2.md`, `build_esm_v2.py` (Online Resource 1). **Builds checked:** local builds with the committed scripts; CI has not built them yet.

**Source of the rules.** These are the rules listed by the research lead. The publisher's guideline pages (link.springer.com and www.springer.com, submission guidelines and editorial policies) could not be read from this environment, because every URL redirected to a sign-in page. Confirm each rule against the current guidelines before submitting.

**Result: 8 PASS, 1 FAIL.**

| # | Rule | Result | Evidence |
|---|---|---|---|
| 1 | Double-blind: the manuscript file identifies no author | PASS | Built `anonymous_manuscript.docx` was scanned in every XML part, including document properties, custom XML and attributes. No author name, email, "NyayaMind", "SPIT", "Sardar Patel", GitHub URL or username was found. The only match is "Sharma A", a different co-author in Joshi et al. (2024) and Vats et al. (2023). Core properties: author, last modified by, comments, keywords and category are empty. The repository link is withheld in the text. |
| 2 | Double-blind: author details and declarations in a separate title page | PASS | `title_page.docx` is built separately from `NYAYAMIND_TITLE_PAGE_v2.md` (authors, affiliations, emails, declarations). The manuscript states that author details are in the separate title page. |
| 3 | Double-blind: supplementary material is anonymised | PASS | `ESM_1.zip` (8 files): no identifying string or absolute path in any file name, file content or zip metadata. The archive comment, member comments and extra fields are empty, and timestamps are fixed at 1980-01-01. The build refuses to finish if any identifier remains, and an independent scan found none. The inputs needed no removals. |
| 4 | Word format | PASS | `anonymous_manuscript.docx` (208 paragraphs, 4 tables) and `title_page.docx` build without errors. The workflow builds both on the next push. |
| 5 | Abstract of 150–250 words | PASS | 214 words. |
| 6 | 4–6 keywords | PASS | 6: legal NLP; natural language inference; claim verification; citation verification; statutory provisions; hallucination. |
| 7 | Author-year references | PASS | In-text citations are author-year, e.g. (Dahl et al. 2024; Magesh et al. 2025). There are 36 entries in alphabetical order, with the three Kim et al. entries in chronological order. Every in-text citation has an entry and every entry is cited. Spot check of 5 random entries (Goebel et al. 2026, Laurer et al. 2024, Alrajeh 2026, Demir and Canbaz 2026, Shah et al. 2026) against Crossref, arXiv and the ACL Anthology: all exist, and authors, year, pages and DOIs match; differences are capitalisation only. Demir and Canbaz (2026) is now published at ICAIL 2026 (DOI 10.1145/3836937.3836948), so the published version could be cited instead of the preprint. |
| 8 | Declarations | PASS | The title page has Funding, Competing interests, Ethics approval and consent, Data and code availability, Author contributions and Use of generative AI. The manuscript also has a Data and Code Availability section. Confirm whether the journal wants consent to participate and consent to publish as separate headings, and whether declarations belong in the title page or the manuscript under double-blind review. |
| 9 | Use of AI described in Methods | PASS | Section 5.4, "Use of generative AI", is inside Section 5, "Models and Analysis". The title page refers to it. |
| 10 | ESM naming and caption | FAIL | The name `ESM_1.zip` is correct, the manuscript text refers to it as "Online Resource 1" (Section 5.2 and Data and Code Availability), and the archive README is titled "Online Resource 1" with the paper title. **However,** Data and Code Availability says Online Resource 1 "contains everything needed to check the reported results without running any model". Section 5.3 (the GOLD-01 re-run: 840 predictions and the interval [0.218, 0.251]) and the 308/420 and 408/420 figures in Section 1 cannot be checked from it. Either narrow the sentence to Sections 4 and 6, or add the pinned GOLD-01 predictions and `reproduce_gold01_cluster_statistics.py` to the archive. |

## Other observations (not on the rule list)

- **Unnumbered table.** The table of instruments in Section 4.1 has no number or caption, while Tables 1–3 are numbered. Journals usually require every table to be numbered and cited.
- **Superseded files in the build artifact.** The Word build artifact also contains superseded files under `superseded/`, including a draft that is **not anonymised** (`diagnostic_v1/diagnostic_manuscript_v1_NOT_ANONYMISED.docx`). Upload only the three files in `submission/`.
- **Hashes cover different things.** The manuscript gives SHA-256 hashes of the original run archives. The ESM README gives SHA-256 hashes of the individual prediction files. Both are correct, but they refer to different objects; the README explains this.
