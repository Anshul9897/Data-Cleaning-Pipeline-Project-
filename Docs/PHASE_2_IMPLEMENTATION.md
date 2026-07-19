# Phase 2 Implementation Plan – Advanced Validation & Dashboard
## Decompiled Generic Engine Architecture

This document details the tasks required to implement the Advanced Validation & Dashboard phase of our reusable, configuration-driven data quality pipeline.

---

## 1. Decomposed Validator Specifications

All validation rules are generic and read constraints directly from YAML.

### Generic Reference Validator (`pipeline/validators/reference_validator.py`)
- **Responsibility**: Load and parse configured reference datasets defined in the configuration. Perform validation, field alignment, and optional enrichment using configured reference keys and mapping rules.
  - *Example (FreshRetail)*: `Product_Master` validates `Product_ID` and aligns `Product_Name`; `Store_Master` validates `Store_ID` and enriches `Region`.
- **Core Reference Validation Algorithm**:
  1. Validate records using configured reference keys.
  2. If the key is valid but aligned fields differ, replace with canonical values and log.
  3. If the key is missing but another configured unique field matches, recover the key and log.
  4. If multiple or no matches exist, flag for manual review.
  5. *Note*: Never reject or delete records automatically.

### Generic Regex Validator (`pipeline/validators/regex_validator.py`)
- **Responsibility**: Validate configured columns against regex patterns defined in `validation_rules.yaml`.
  - *Example (FreshRetail)*: Checks pattern matching for transaction keys (`^TXN-\d{5}$`), product keys (`^PRD-\d{3}$`), and store keys (`^ST-\d{3}$`).
- **Workflow**:
  1. Load regex rules from the `regex_validation` section in `validation_rules.yaml`.
  2. For each configured column, run pattern match:
     `re.match(pattern, str(val))`
  3. If a value does not match, log a validation issue with the configured warning message and severity.

### Config-Driven Quality Scorer (`pipeline/profiler.py` modification)
- **Responsibility**: Compute quality score dynamically using penalty weights loaded directly from configuration files.
  - *Example configuration*:
    ```yaml
    quality_scoring:
      duplicate: 2.0
      missing_value: 5.0
      regex_failure: 1.0
      arithmetic_mismatch: 1.0
      unresolved_reference: 5.0
    ```
- **Workflow**:
  1. Map issues logged by the `AuditLogger` to their corresponding penalty keys.
  2. Deduct weights dynamically, capping the final score at a minimum of `0.0`.

---

## 2. Generic User Interface & Advanced Reporting (`app.py` & `exporter.py`)

### Metadata-Driven Dashboard Filters
- **Dynamic Filters**: Automatically generate filters for configured categorical columns defined in `validation_rules.yaml` (e.g. `dashboard_filters` list).
- **KPI Metrics**: Generate KPI cards and charts dynamically from configured metrics and columns.
- **Drill-Down**: Allow drill-down into issue logs and cleaned data.

### Advanced HTML/PDF Summary Report Generation (`pipeline/exporter.py`)
- **Responsibility**: Write printable validation summary document.
- **Content**:
  - Quality score progression (gauge metrics, before vs after comparison).
  - Profiling and validation statistics (rows processed, issues detected/fixed, manual review items).
  - Categorized list of all warnings and issues.
- **Format**: Dynamic HTML page containing styled tables and charts (can be printed or saved to PDF by the user).

---

## 3. Checklist of Implementation Tasks

1. **Update YAML Configurations**:
   - Add `regex_validation`, `quality_scoring`, and `dashboard_filters` to `config/freshretail/validation_rules.yaml`.
2. **Regex Validator Implementation (`pipeline/validators/regex_validator.py`)**:
   - Write standard pattern matcher.
3. **Reference Validator Implementation (`pipeline/validators/reference_validator.py`)**:
   - Rename file from `lookup_validator.py` and write generic join alignment, key recovery, and column enrichment loops.
4. **Validation Orchestrator Update (`pipeline/validation_engine.py`)**:
   - Import `RegexValidator` and swap `LookupValidator` for `ReferenceValidator`.
   - Update `validate` sequence to pass loaded sheets.
5. **Quality Scorer Update (`pipeline/profiler.py`)**:
   - Modify `calculate_quality_score` to use loaded config penalties.
6. **Reporting Enhancements (`pipeline/exporter.py`)**:
   - Add `generate_html_report(output_dir, stats)` to write styled summary documents.
7. **Dashboard Improvements (`app.py`)**:
   - Read `dashboard_filters` and render sidebar selectboxes.
   - Build Plotly Gauge widget for quality score rendering.
8. **Test Updates (`tests/test_pipeline.py`)**:
   - Write tests for regex checking, reference lookups, alignments, and custom quality scores.
