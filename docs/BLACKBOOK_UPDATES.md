# Blackbook corrections

Replacement text for `7th sem/Blackbook.pdf`, so the report matches the code. Page numbers are PDF page numbers.

## 1. Clinician interface and access (pages 16, 34, 39, 65, 75)

Remove every statement that no clinician interface exists, including limitation 6, "Missing Clinician Interface". Use this instead.

> The system includes a web interface built with Next.js and served by a FastAPI backend. It follows the processing pipeline: the oncologist opens a case and moves through Record (source documents), Interpret (extracted findings, checked against the report text), Decide (safety results and candidate options, each accepted, modified or rejected) and Report (a signed summary and the structured JSON record).

> **Role-based access.** The system has two roles. The oncologist is the main user and has full access. The diagnostics role is for staff who send pathology, radiology and laboratory reports: they can upload a report with a case ID and date of birth, and receive a receipt, but cannot view any patient data. The backend enforces both roles on every request and records sign-ins, uploads and clinical actions in an activity log.

Replacement for limitation 6:

> **Demonstration-level access control.** Sign-in uses two demonstration accounts. There is no user management, no encryption at rest, and case records are held in the oncologist's browser instead of a server database. The system is not suitable for real patient data.

Page 16, "Out of Scope": keep HIPAA audit logging and database encryption. The activity log described above is not a HIPAA audit trail.

## 2. Future scope (page 79)

Replace items 1 and 6.

> 1. **Server-side case storage:** Move case records from the browser into an encrypted database shared between users.

> 6. **Security and EHR integration:** Replace the demonstration accounts with managed authentication, and add interoperability with electronic health record systems.

## 3. Bio_ClinicalBERT (section 4.2.5, from page 56)

The report lists twelve *topic* classes (ER Status, Margin Status and so on). The code classifies twelve *values*. Replace the whole section.

> Bio_ClinicalBERT (`emilyalsentzer/Bio_ClinicalBERT`, 12 layers, 768 hidden dimensions, 12 attention heads, about 108 million parameters) is used as an auxiliary sentence classifier. It assigns one of twelve labels: ER positive, ER negative, ER low, HER2 positive, HER2 negative, HER2 equivocal, grade 1, grade 2, grade 3, invasive ductal carcinoma, invasive lobular carcinoma, and normal or benign.
>
> The embeddings and the first nine encoder layers are frozen. The top three layers and the classification head are trained with AdamW (learning rate 3 × 10⁻⁵, weight decay 0.01), batch size 16, maximum length 64 tokens, {{EPOCHS}} epochs and cross-entropy loss.

**Table: training data**

| Source | Sentences | How the label was obtained |
|---|---|---|
| TCGA-BRCA pathology reports | 3,793 | Rule-based extractor |
| ACRIN-FLT-Breast case forms | 315 | Codes recorded by clinicians; sentence written from a template |
| TCIA Breast Diagnosis | 3 | Rule-based extractor |
| Control sentences | 10 | Written by hand |
| **Total** | **4,121** | 1,041 patients |

> The data is split by patient into {{TRAIN}} training, {{VAL}} validation and {{TEST}} test sentences.

**Table: test results** (also replaces the figures on pages 66 and 67)

| Measure | Value |
|---|---|
| Accuracy | {{ACC}} |
| Macro precision | {{MP}} |
| Macro recall | {{MR}} |
| Macro F1 | {{MF1}} |
| Accuracy on {{UNSEEN_N}} test sentences whose wording was not in training | {{UNSEEN}} |

> These figures measure agreement with automatically generated labels, not with a pathologist. ACRIN-FLT-Breast contains no pathology reports, so its sentences do not test the reading of real report text. The classifier does not change any decision. The interface shows it only as a second opinion beside the rule-based result.

Also update the same figures on pages 4, 70, 72, 76, 78 and 80. The statement that the trained weights are not packaged with the repository is still true.

## 4. Tests (pages 4, 76, 78, 80, 86)

> The repository contains 72 test functions in 13 files, which expand to 98 test cases. {{PYTEST}}

Remove the statement that two DICOM SR tests fail for lack of `pydicom`.

## 5. Inventory and file paths

Page 86: 11 packages, 46 Python source files (not counting `__init__.py`), 5 JSON Schema files.

| The report says | The code has |
|---|---|
| `src/pipeline/pipeline_orchestrator.py` | `src/integration/pipeline.py` |
| `src/rules/biomarkers.py` | `src/biomarkers/` |
| `src/rules/staging.py` | `src/biomarkers/staging_assessor.py` |

Section 4.2.5 also calls the base model "BERT Base uncased". Its vocabulary is cased (28,996 tokens), although the default tokenizer lower-cases the input.

## 6. Engine behaviour that changed

Mention these where the safety and staging modules are described.

- AJCC 8th anatomical stage groups are now derived from T, N and M.
- All eleven safety rules run. Three were previously listed but not evaluated.
- With HER2 equivocal, anti-HER2 options are still screened for heart function.
- An absolute contraindication now blocks an option even when other information is missing.
- CSV, XLSX and DICOM SR files can be uploaded through the interface.
