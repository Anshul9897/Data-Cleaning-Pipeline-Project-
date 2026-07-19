# FreshRetail Markets – Intelligent Data Cleaning Pipeline
## Master Implementation Plan (Generic Engine Architecture)

This document serves as the project's technical blueprint for automating data cleaning and validation using a reusable, metadata-driven, dataset-agnostic pipeline engine.

---

## 1. Project Overview & Problem Statement

Supermarket sales data consolidated from legacy POS systems and spreadsheets contain duplicates, incorrect formulas, formatting errors, invalid codes, and missing details. 

Rather than building a pipeline coupled to the FreshRetail dataset, this system implements a **Generic Data Quality Engine**. All business logic (column names, verification rules, mapping tables, custom formulas, and cross-reference keys) is separated into external YAML configuration files. The python pipeline itself is dataset-agnostic, loading data and execution configurations dynamically.

---

## 2. Goals & Scope

### In Scope
- **Generic Pipeline Engine**: Core logic that dynamically processes datasets based on schema configurations.
- **YAML-Driven Configuration Files**: Segmented configs for mappings, validation constraints, category mappings, and boolean translations.
- **Decomposed Cleaners**: Sub-modules targeting date, text, numeric, and boolean cleaning under a `cleaners` directory, managed by a `cleaning_engine.py`.
- **Decomposed Validators**: Sub-modules targeting duplicates, reference constraints, numeric boundaries, pattern matches, and business rules under a `validators` directory, managed by a `validation_engine.py`.
- **Generic Regex Validator**: Executes regex pattern assertions mapped entirely from configuration keys (e.g. Transaction IDs, Employee IDs, Customer IDs).
- **Generic Reference Validator**: Dynamic lookup engine joining main data tables with configured reference datasets using configured reference keys, alignment fields, and enrichment columns.
- **Configuration-Driven Quality Scorer**: Dynamic quality scoring module which computes quality scores using penalty weights loaded directly from configuration files (e.g. `quality_scoring` dictionary).
- **Auto-Generated Dashboard Filters**: The app sidebar automatically generates interactive filters based on categorical columns list specified in the configuration.
- **Standardized Logging & Profiling**: Track errors, modifications, null trends, and quality scores systematically across any schema.

---

## 3. Generic Pipeline Directory Structure

```
D:\D AI\
├── .venv/                         # Local virtual environment
├── app.py                         # Streamlit Web Application entry point
├── requirements.txt               # Dependencies
├── README.md                      # General user guide
│
├── config/
│   ├── settings.py                # System-level file path configurations & LLM settings
│   └── freshretail/
│       ├── column_mapping.yaml    # Raw column to standard schema column mapping
│       ├── validation_rules.yaml  # Cross-reference sheets, formulas, key constraints, scoring, filters
│       ├── category_mapping.yaml  # Canonical category translation dictionary
│       └── boolean_mapping.yaml   # True/False value lists and outputs
│
├── pipeline/
│   ├── __init__.py
│   ├── loader.py                  # Generic reader (Excel/CSV) & schema loader
│   ├── profiler.py                # Schema-independent metric tracker & Quality Scorer
│   │
│   ├── cleaning_engine.py         # Main cleaning orchestrator
│   ├── cleaners/                  # Dedicated cleaner sub-modules
│   │   ├── __init__.py
│   │   ├── date_cleaner.py        # Date string formatting and parsing
│   │   ├── text_cleaner.py        # String stripping, casing, and cleanup
│   │   ├── numeric_cleaner.py     # Quantity conversion, currency symbol stripping
│   │   └── boolean_cleaner.py     # Boolean standardizer
│   │
│   ├── validation_engine.py       # Main validation orchestrator
│   ├── validators/                # Dedicated validator sub-modules
│   │   ├── __init__.py
│   │   ├── duplicate_validator.py  # Deduplication of records and IDs
│   │   ├── reference_validator.py  # Dynamic sheet joins & foreign keys
│   │   ├── numeric_validator.py    # Out-of-bounds metrics and constraints
│   │   ├── regex_validator.py      # Format validation engine using regex expressions
│   │   └── business_rule_validator.py # Custom math formula calculations
│   │
│   ├── ai_corrector.py            # Generic prompt generator for semantic mapping suggestions
│   ├── audit_logger.py            # System for recording changes and warning flags
│   ├── exporter.py                # Generic spreadsheet exporter and summary logger
│   └── utils.py                   # Dynamic string similarity and date extraction helpers
│
├── Docs/
│   ├── MASTER_IMPLEMENTATION_PLAN.md # Master plan (This document)
│   └── PHASE_2_IMPLEMENTATION.md  # Detailed Phase 2 roadmap
│
└── tests/                         # Pytest unit testing suite
```

---

## 4. Configuration Layouts (YAML files in `config/freshretail/`)

We segment the rules into clean YAML configuration files:

### `column_mapping.yaml`
```yaml
# Mapping from raw headers to standard system keys
target_sheet: "Historical_Sales"
mappings:
  Transaction_ID: "transaction_id"
  Transaction_Date: "transaction_date"
  Fiscal_Year_Reported: "reporting_period"
  Store_ID: "store_id"
  Store_Name_Raw: "store_name"
  Product_ID: "product_id"
  Product_Name_Raw: "product_name"
  Category_Raw: "category"
  Channel: "sales_channel"
  Sales_Quantity: "quantity"
  Unit_Type_Reported: "unit_type"
  Unit_Price: "unit_price"
  Revenue: "revenue"
  Promo_Flag: "promo_flag"
  Stockout_Flag: "stockout_flag"
  Holiday_Flag: "holiday_flag"
```

### `boolean_mapping.yaml`
```yaml
# Rules for standardizing boolean fields
target_columns:
  - "promo_flag"
  - "stockout_flag"
  - "holiday_flag"
true_values:
  - "yes"
  - "y"
  - "true"
  - "1"
false_values:
  - "no"
  - "n"
  - "false"
  - "0"
output_true: "Yes"
output_false: "No"
```

### `category_mapping.yaml`
```yaml
# Maps category inputs to canonical values
target_column: "category"
mappings:
  "food": "Food & Drinks"
  "beverages": "Beverages"
  "snacks": "Snacks"
  "dairy": "Dairy"
  "frozen": "Frozen"
  "bulk": "Bulk"
  "fresh produce": "Fresh Produce"
  "bakery": "Bakery"
  "household": "Household"
  "personal care": "Personal Care"
  "staples": "Staples"
  "sauces": "Staples"
  "f&d": "Food & Drinks"
  "food & drinks": "Food & Drinks"
```

### `validation_rules.yaml`
```yaml
# Core business assertions and lookups
unique_keys:
  - "transaction_id"

types:
  transaction_id: "string"
  transaction_date: "date"
  reporting_period: "string"
  store_id: "string"
  store_name: "string"
  product_id: "string"
  product_name: "string"
  category: "string"
  sales_channel: "string"
  quantity: "integer"
  unit_type: "string"
  unit_price: "float"
  revenue: "float"
  promo_flag: "string"
  stockout_flag: "string"
  holiday_flag: "string"

date_formatting:
  target_columns:
    - "transaction_date"
  output_format: "%Y-%m-%d"

reporting_period_normalization:
  target_column: "reporting_period"
  patterns:
    - match: "^(FY)?(20)?23$"
      replace: "FY2023"
    - match: "^(FY)?(20)?24$"
      replace: "FY2024"
    - match: "^(FY)?(20)?25$"
      replace: "FY2025"
    - match: "^(FY)?(20)?26$"
      replace: "FY2026"
    - match: "Financial Year 2024"
      replace: "FY2024"

currency_stripping:
  target_columns:
    - "unit_price"
  chars_to_remove: ["£", "", "$", " ", ","]

string_numbers:
  target_columns:
    - "quantity"
  word_to_num:
    "ten": 10
    "five": 5
    "zero": 0

numeric_boundaries:
  quantity:
    min: 1
    on_failure: "convert_to_absolute"

regex_validation:
  transaction_id:
    pattern: "^TXN-\\d{5}$"
    severity: "High"
    message: "Invalid transaction ID format"
  product_id:
    pattern: "^PRD-\\d{3}$"
    severity: "Medium"
    message: "Invalid product ID format"
  store_id:
    pattern: "^ST-\\d{3}$"
    severity: "Medium"
    message: "Invalid store ID format"

cross_sheet_references:
  - reference_sheet: "Product_Master"
    reference_key: "Product_ID"
    local_key: "product_id"
    alignments:
      - local_field: "product_name"
        reference_field: "Product_Name"
      - local_field: "category"
        reference_field: "Category"
  - reference_sheet: "Store_Master"
    reference_key: "Store_ID_Master"
    local_key: "store_id"
    alignments:
      - local_field: "store_name"
        reference_field: "Store_Name_Standard"
    enrichments:
      - local_field: "region"
        reference_field: "Region"

mathematical_formulas:
  - formula_name: "Revenue Validation"
    target_column: "revenue"
    expression: "quantity * unit_price"
    precision: 2
    on_mismatch: "recalculate"

quality_scoring:
  duplicate: 2.0
  arithmetic_mismatch: 1.0
  normalization: 0.5
  missing_value: 5.0
  regex_failure: 1.0
  unresolved_reference: 5.0

dashboard_filters:
  - "region"
  - "store_name"
  - "category"
  - "sales_channel"
```

---

## 5. Decomposed Pipeline Orchestration

### Core Ingestion (`loader.py`)
- Reads the Excel workbook sheet named in `column_mapping.yaml`'s `target_sheet`.
- Standards raw columns by loading yaml files via `pyyaml` and running renames.

### Cleaner Pipeline (`pipeline/cleaning_engine.py`)
- Loads configurations for clean routines.
- Invokes sub-cleaners sequentially:
  1. `date_cleaner.py`: Parses string dates against known formats and standardizes to ISO string.
  2. `text_cleaner.py`: Removes trailing whitespaces, performs regex-based string replacements (e.g. reporting periods).
  3. `numeric_cleaner.py`: Strips currency, maps words to numbers, coerces types.
  4. `boolean_cleaner.py`: Normalizes flags using list rules.

### Validator Pipeline (`pipeline/validation_engine.py`)
- Invokes validators sequentially:
  1. `duplicate_validator.py`: Identifies duplicate rows and key entries.
  2. `regex_validator.py`: Executes regex pattern matches loaded from YAML rules.
  3. `reference_validator.py`: Handles cross-sheet reference alignments and enrichments using configured local and reference keys.
  4. `numeric_validator.py`: Asserts numeric floor/ceil constraints.
  5. `business_rule_validator.py`: Parses and validates configured mathematical formulas (e.g., checks quantity * unit_price).
