# Phase 1 Implementation Plan – Core Data Cleaning Pipeline (MVP)
## Generic Engine with Decomposed Architecture

This document outlines the Phase 1 implementation details. The pipeline is designed around a decomposed architecture of sub-cleaners and sub-validators, driven by YAML files in `config/freshretail/`.

---

## 1. Phase 1 Scope and Module Decomposition

We establish the skeleton and first-layer modules:

### Config Directory (`config/freshretail/`)
- `column_mapping.yaml`
- `boolean_mapping.yaml`
- `category_mapping.yaml`
- `validation_rules.yaml`

### Ingestion & Orchestration Layer
- **`loader.py`**: Loads spreadsheet sheets, reads YAML configs using `PyYAML`, and maps column headers.
- **`cleaning_engine.py`**: Sequentially coordinates all sub-cleaners.
- **`validation_engine.py`**: Sequentially coordinates all sub-validators.

### Decomposed Cleaners (`pipeline/cleaners/`)
- **`date_cleaner.py`**: Inspects configured date fields. Attempts parsing mixed string dates (e.g., `'17-DEC-24'`, `'10/06/2023'`) and standardizes formatting.
- **`text_cleaner.py`**: Cleans spaces, normalizes cases, and standardizes reporting periods (using regex patterns in `validation_rules.yaml`).
- **`numeric_cleaner.py`**: Removes currency strings, converts text representations like `'ten'` to numeric values, and enforces basic data types.
- **`boolean_cleaner.py`**: standardizes flags to `'Yes'` / `'No'` based on lists of candidates.

### Decomposed Validators (`pipeline/validators/`)
- **`duplicate_validator.py`**: Detects complete row duplicates and matches on configured unique keys.
- **`numeric_validator.py`**: Enforces boundaries (e.g., checks if quantity < min value).
- **`business_rule_validator.py`**: Performs algebraic verification of mathematical expressions (e.g. `quantity * unit_price == revenue`) and auto-adjusts mismatches.
- **`lookup_validator.py`**: (Shell for Phase 1, fully implemented in Phase 2) Placeholder for reference spreadsheet joins.

---

## 2. Dependencies (Phase 1 additions)
- **`PyYAML`**: Required to parse YAML configuration files.

---

## 3. Detailed Phase 1 Task List

1. **Virtual Environment & Config Setup**:
   - Install `pyyaml` in `.venv`.
   - Create YAML config files under `config/freshretail/`.
2. **Ingestion & Loader (`pipeline/loader.py`)**:
   - Write standard yaml loader helper.
   - Load the sheet named in `column_mapping.yaml` and rename headers using the map.
3. **Core Cleaners (`pipeline/cleaners/`)**:
   - Build sub-cleaners (`date_cleaner.py`, `text_cleaner.py`, `numeric_cleaner.py`, `boolean_cleaner.py`).
   - Implement `cleaning_engine.py` to chain their execution.
4. **Core Validators (`pipeline/validators/`)**:
   - Build `duplicate_validator.py` to identify and remove duplicate rows.
   - Build `numeric_validator.py` to enforce min thresholds.
   - Build `business_rule_validator.py` to verify mathematical expressions.
   - Implement `validation_engine.py` to chain validation execution.
5. **Auditing & Exporting (`pipeline/audit_logger.py` & `pipeline/exporter.py`)**:
   - Accumulate issues. Export cleaned sheet back to the workbook, substitution of target sheet.
6. **Streamlit UI (`app.py`)**:
   - Render file upload widget, display summary KPIs, issue tables, and provide file downloads.

---

## 4. MVP Verification Plan

### Automated Tests (`tests/test_pipeline.py`)
- Test date conversion formats.
- Test numeric parsing on word keys ("ten").
- Test math formula checks.
- Assert that validation engines run correctly using custom yaml strings.
