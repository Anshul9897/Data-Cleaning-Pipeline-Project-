# 📊 Advanced Agentic Data Ingestion & Quality Dashboard

An advanced, configuration-driven data cleaning and validation pipeline featuring a premium real-time monitoring dashboard. 

![Dashboard Preview](assets/image.png)

---

## ✨ Features

* **Dynamic Dataset Configuration Profiles**: Add support for any dataset (e.g., `uncleaned_sample` or `freshretail`) by writing YAML configurations under `config/profiles/` without changing any Python code.
* **Preserved Formatting & Workbook Structure**: Modifies Excel files in-place using `openpyxl`. Only target cell values are updated and invalid/duplicate rows deleted, preserving all fonts, borders, alignments, formulas, and other sheets.
* **Custom Mathematical Formula & Business Rule Engine**: 
  - Safe-evaluates algebraic expressions (such as `Gross_Revenue = Units_Sold * Avg_Selling_Price`) by rewriting column names to secure environment variables.
  - Supports cross-column logical constraints (e.g. comparing month/year values using built-in date helper functions `get_year()`, `get_month_short()`, etc.).
* **Automatic Dataset Profiling**: Provides detailed data quality metrics, issue counts, and before-and-after quality improvement profiling charts.
* **Premium UX/UI**: Styled with a dark glassmorphic design system, customized classic selectbox dropdowns, search tools, and clean table paginations.

---

## 🛠️ Tech Stack

* **Core Language**: Python (>= 3.10)
* **Data Processing & Math**: Pandas, NumPy
* **Excel Engine**: Openpyxl (for style preservation and in-place updates)
* **Interactive UI**: Streamlit
* **Visualizations & Charts**: Plotly Express, Plotly Graph Objects
* **Configuration Loader**: PyYAML
* **Data Serialization**: PyArrow (Arrow-compatible typecast formatting)
* **Automated Testing**: Pytest

---

## 🔄 Ingestion & Cleaning Workflow

```text
Upload Dataset
        │
        ▼
Profile Detection
        │
        ▼
Data Cleaning
        │
        ▼
Business Validation
        │
        ▼
Issue Detection
        │
        ▼
Report Generation
        │
        ▼
Cleaned Workbook
```

1. **Ingestion & Auto-Detection**:
   - The user uploads an Excel workbook or CSV.
   - The pipeline reads the sheets and automatically matches the dataset columns with the appropriate profile config (e.g. `uncleaned_sample`).
2. **Global Pre-cleaning**:
   - Standardizes empty cells and string representations (`"N/A"`, `"-"`, `"nan"`) to standard Python `None` values.
   - Cleans white-spaces, collapses multiple spaces, and normalizes casings.
3. **Typo Spelling Mapping**:
   - Evaluates categories against custom spelling maps configured in `category_mapping.yaml` (e.g. converting `Onlin` to `Online` or `studnet` to `Student`).
4. **Validation & Recalculation Engine**:
   - Validates category elements against `allowed_values.yaml`.
   - Runs numeric range checks and converts negative values to absolute values (if configured).
   - Dynamically recalculates algebraic formulas and validates date-parity business rules.
   - Validates primary key / foreign key relations against trusted reference sheets or files (cross-sheet referential integrity, field alignments, and key recovery).
5. **In-place Style-safe Export**:
   - Cell updates are written back directly into the original worksheet row/column cells.
   - Duplicate/empty rows are deleted in descending order (bottom-to-top) to preserve spreadsheet styling and target formatting.
6. **Dashboard Profiling**:
   - Renders data previews, quality metrics before/after, and downloads for Cleaned Workbooks, CSV Issue Logs, and HTML reports.

---

## 🚀 Quick Start

1. **Activate Environment & Install Dependencies**:
   ```bash
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the Dashboard**:
   ```bash
   streamlit run app.py
   ```

3. **Run Automated Test Suite**:
   ```bash
   pytest
   ```

---

## 🔮 Future Enhancements

* **AI-Assisted Data Correction**: Leverage generative AI/LLMs to automatically suggest fixes for complex, unstructured data quality issues.
* **Machine Learning Anomaly Detection**: Integrate fuzzy string matching or isolation forests to detect outliers and suggest category typo alignments dynamically.
* **Database Connectivity**: Connect the pipeline directly to PostgreSQL, MySQL, or Snowflake to ingest and output data directly from tables.
* **REST API**: Wrap the cleaning engine in a FastAPI web service to trigger validation runs via HTTP requests.
* **Additional Dataset Profiles**: Expand the `config/profiles/` directory to support more enterprise templates.
* **Real-Time Validation**: Stream live data feeds (like Kafka) through the rules engine to check data quality in flight.
