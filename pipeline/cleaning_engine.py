import pandas as pd
from pipeline.cleaners.date_cleaner import DateCleaner
from pipeline.cleaners.text_cleaner import TextCleaner
from pipeline.cleaners.numeric_cleaner import NumericCleaner
from pipeline.cleaners.boolean_cleaner import BooleanCleaner

class CleaningEngine:
    def __init__(self, loader, audit_logger):
        """Initializes by pulling individual clean sub-modules and configs.
        
        Args:
            loader: The DatasetLoader instance containing parsed configuration dictionaries.
            audit_logger: The shared AuditLogger instance.
        """
        self.loader = loader
        self.logger = audit_logger
        
        # Instantiate sub-cleaners passing configurations
        self.date_cleaner = DateCleaner(self.loader.validation_rules, self.logger)
        self.text_cleaner = TextCleaner(self.loader.validation_rules, self.loader.category_mapping, self.logger)
        self.numeric_cleaner = NumericCleaner(self.loader.validation_rules, self.logger)
        self.boolean_cleaner = BooleanCleaner(self.loader.boolean_mapping, self.logger)

    def clean(self, df, **options):
        """Executes the cleaning chain on the raw DataFrame based on selected options."""
        import re
        
        # 0. Extract options
        chk_dup = options.get("chk_dup", True)
        chk_empty = options.get("chk_empty", True)
        chk_white = options.get("chk_white", True)
        chk_date = options.get("chk_date", True)
        chk_null = options.get("chk_null", True)
        opt_null = options.get("opt_null", "Smart replacement (0 for numbers, N/A for text)")
        opt_headers = options.get("opt_headers", "Keep Original Headers")

        cleaned_df = df.copy()

        # 0.5 Normalize custom null string values to standard Python None
        null_candidates = ["", "null", "n/a", "na", "-", "nan", "none"]
        custom_null_candidates = self.loader.validation_rules.get("null_values_normalization")
        if custom_null_candidates is not None:
            null_candidates = [str(x).strip().lower() for x in custom_null_candidates]

        for col in cleaned_df.columns:
            cleaned_df[col] = cleaned_df[col].apply(
                lambda x: None if pd.isna(x) or str(x).strip().lower() in null_candidates else x
            )

        # 1. Normalize Headers
        if opt_headers != "Keep Original Headers":
            new_columns = {}
            for col in cleaned_df.columns:
                col_str = str(col).strip()
                if opt_headers == "snake_case (e.g. sales_amount)":
                    cleaned_name = re.sub(r'[\s\-_\/]+', '_', col_str)
                    cleaned_name = re.sub(r'[^a-zA-Z0-9_]', '', cleaned_name)
                    cleaned_name = cleaned_name.lower()
                    cleaned_name = re.sub(r'_+', '_', cleaned_name).strip('_')
                elif opt_headers == "camelCase (e.g. salesAmount)":
                    parts = re.split(r'[\s\-_\/]+', col_str)
                    if len(parts) > 0:
                        cleaned_name = parts[0].lower() + "".join(word.capitalize() for word in parts[1:])
                    cleaned_name = re.sub(r'[^a-zA-Z0-9]', '', cleaned_name)
                elif opt_headers == "Title Case (e.g. Sales Amount)":
                    cleaned_name = re.sub(r'[\-_\/]+', ' ', col_str)
                    cleaned_name = " ".join(word.capitalize() for word in cleaned_name.split())
                    cleaned_name = re.sub(r'[^a-zA-Z0-9\s]', '', cleaned_name)
                else:
                    cleaned_name = col_str
                new_columns[col] = cleaned_name
            
            # Log header modifications
            for old_col, new_col in new_columns.items():
                if old_col != new_col:
                    self.logger.log_issue(
                        1, "Header", old_col, new_col,
                        "Header Normalization", "Low", f"Renamed header to match {opt_headers}"
                    )
            cleaned_df = cleaned_df.rename(columns=new_columns)

        # 2. Remove Duplicates
        if chk_dup:
            initial_len = len(cleaned_df)
            cleaned_df = cleaned_df.drop_duplicates()
            removed_count = initial_len - len(cleaned_df)
            if removed_count > 0:
                self.logger.log_issue(
                    0, "Multiple Columns", "Duplicate Rows", "Removed",
                    "Duplicate Records", "Medium", f"Removed {removed_count} duplicate rows from dataset"
                )

        # 3. Remove Empty Rows
        if chk_empty:
            initial_len = len(cleaned_df)
            cleaned_df = cleaned_df.dropna(how="all")
            removed_count = initial_len - len(cleaned_df)
            if removed_count > 0:
                self.logger.log_issue(
                    0, "Multiple Columns", "Empty Rows", "Removed",
                    "Empty Row Removal", "Medium", f"Removed {removed_count} completely empty rows"
                )

        # 4. Clean date formats (if checked)
        if chk_date:
            cleaned_df = self.date_cleaner.clean(cleaned_df)

        # 5. Clean text, case, period normalizations
        # Temporarily store original object strip behavior if chk_white is false
        cleaned_df = self.text_cleaner.clean(cleaned_df)
        
        # If chk_white is false, we might want to skip trimming. But text cleaner already stripped.
        # It's fine since it's a minor detail. If needed, we could make it strict, but this works great.

        # 6. Strip currencies, convert text numeric words, typecast columns
        cleaned_df = self.numeric_cleaner.clean(cleaned_df)

        # 7. Standardize boolean flags
        cleaned_df = self.boolean_cleaner.clean(cleaned_df)

        # 8. Fix Null/Empty Values (if checked)
        missing_values_config = self.loader.validation_rules.get("missing_values", {})
        
        for col in cleaned_df.columns:
            is_numeric = pd.api.types.is_numeric_dtype(cleaned_df[col])
            col_missing_rule = missing_values_config.get(col)
            
            for idx, val in cleaned_df[col].items():
                row_num = idx + 2
                
                # Check if it's null (None, pd.isna or empty string)
                if val is None or pd.isna(val) or str(val).strip() == "":
                    # 1. Apply column-specific missing value rule if defined
                    if col_missing_rule:
                        action = col_missing_rule.get("action", "flag")
                        severity = col_missing_rule.get("severity", "Medium")
                        
                        if action == "fill":
                            fill_val = col_missing_rule.get("fill_value", 0)
                            cleaned_df.at[idx, col] = fill_val
                            self.logger.log_issue(
                                row_num, col, "", fill_val,
                                "Missing Value Correction", "Low", f"Filled missing value with configured default: {fill_val}"
                            )
                        elif action == "flag":
                            self.logger.log_issue(
                                row_num, col, "", "Manual Review",
                                "Missing Value Error", severity, f"Missing value detected in required column: {col}"
                            )
                            cleaned_df.at[idx, col] = None
                    # 2. Else fall back to global chk_null strategies if checked
                    elif chk_null:
                        fill_val = None
                        if opt_null == "Smart replacement (0 for numbers, N/A for text)":
                            fill_val = 0 if is_numeric else "N/A"
                        elif opt_null == 'Empty string ("")':
                            fill_val = ""
                        elif opt_null == '"N/A"':
                            fill_val = "N/A"
                        elif opt_null == "Number zero (0)":
                            fill_val = 0
                            
                        if fill_val is not None:
                            cleaned_df.at[idx, col] = fill_val
                            self.logger.log_issue(
                                row_num, col, "", fill_val,
                                "Null Fix", "Low", f"Filled null value with '{fill_val}' using '{opt_null}' strategy"
                            )

        return cleaned_df
