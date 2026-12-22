# MENA | Metaheuristic Evidence and Novelty Assessment

Electronic supplementary material • Code, study instruments and reproducibility guide

Open **index.html** for the study map. For a new assessment, read Assessment/RIME.md, inspect Assessment/MENA_Assessment.xlsx and use the blank templates. Assess claims N0–N5 separately. No composite score is calculated. Keep the claim, reference class, implementation and evaluation domain explicit.

## Reproduce the analyses

Extract the ZIP first. From the MENA directory, in a clean Python 3.12 environment run

    python -m pip install -r requirements.txt
    python -B verify.py

Use standard Python with assertions enabled. Verification checks SHA256SUMS, works in temporary directories, stops on discrepancies and leaves the supplied results intact. Paths and case are significant. Use the root requirements for the combined replay. For a specific analysis, use the commands in verify.py. Where scripts require an output path, supply a new directory. The supplied hashes detect accidental changes. They do not authenticate authorship.

## Local HTML application

    python -m http.server 8000 --bind 127.0.0.1

Visit http://127.0.0.1:8000/ and follow the manuscript assessment link. PDF.js requires HTTP. Open a text PDF of up to 25 MB and 150 pages, inspect extracted evidence, review the scope and T1–T7 entries, then save the JSON report. Scanned pages require prior OCR. The application uses local rules and human judgments. It cannot certify novelty, resolve missing evidence or independently establish structural identities. No paper-trained model or external AI service is required.

For the interface and form tests use Node 24 and npm from Web

    npm ci --ignore-scripts
    npm test

For the optional browser integration test run from MENA

    python -m pip install playwright==1.62.0 reportlab==4.4.10
    python -m playwright install chromium
    python -B Web/tests/browser.py

Alternatively set CHROMIUM_PATH to an installed Chromium executable. The integration test creates synthetic PDFs in memory, checks blank and oversized page counts, opens a readable paper, exports a JSON decision record and loads the RIME example. It checks that observed requests remain local.

## Evidence map

| Directory | Contents and verification scope |
|---|---|
| Audit | Revised 100-algorithm coding corpus. Interpret the entries as documented judgments. |
| Assessment | Operational claim rules, workbook, RIME record, DE example and 200 donor-identity checks. The RIME N3 decision remains unresolved. |
| Protocol | CSV instruments, batch scoring, execution manifests and eight toolkit tests. Use the schema for batch labels. Assessment defines the worked manuscript decision path. |
| Benchmark | Original archive, explicit exclusions and ten reference tables for 323 tasks × 39 settings × 30 executions. |
| Analysis | Criterion-specific ranks, statistical tests, dimensionality, behavior, runtime and intervention effects. See METHODS.md. |
| Portfolio | Exhaustive competitor subsets, eleven criteria, and 448 intervention decisions. |
| Consistency | Seven paired rule checks. These are designed perturbations of evidence inputs. |
| structural | Cases A/B, source, matrix, 17 × 200 numerical checks and scope transitions. The archived design identifier retains its original status. No preregistration is inferred. |
| controls | Original optimizer pipelines, five control dossiers, manifest, seed pairs, references, runtime data, trajectories, ten overview figures and five campaign tests. |
| reliability | Distribution and quality checks, 12,597 task-setting groups, 6,783 full–reduction comparisons and figures. |
| Human | Blank forms, stage-specific LLM materials and pseudonymized or aggregated results. |
| Web | Browser source, local PDF.js distribution and license, regression tests and browser test. |

## Study instruments and limits

Study C contains four form assignments for each stage. Three human assessors and ten model assessments contribute to the distributions. Lock the 19 structural judgments before disclosing the six dossiers to the matching assessor. Study D has eight form assignments. Its primary analysis uses six unaided assessors and the sensitivity analysis includes one additional AI-assisted assessor. Blank forms are available for inspection. Keep separate browser profiles for independent ratings and treat browser storage as local working data.

The verifier recomputes 20 Study C agreement summaries including pairwise agreement and nominal alpha. Alpha is undefined at zero expected disagreement. Study D checks eight case distributions against provisional keys, including 41/48 and 49/56 matches. Supplemental N3 and presentation-order summaries are retained as reported. Individual responses, contact details and private correspondence are excluded. The public aggregates cannot reconstruct all participant-level analyses.

The scripts replay archived measurements. Running verify.py does not repeat the optimizer campaigns or human studies. The numerical structural checks are limited to the tested cases. Scientific judgments still require independent review.
