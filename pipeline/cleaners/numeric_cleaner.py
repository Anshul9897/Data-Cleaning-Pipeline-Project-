import pandas as pd
import numpy as np

class NumericCleaner:
    def __init__(self, validation_rules, audit_logger):
        """Initializes with validation rules configuration and logger."""
        self.config = validation_rules
        self.logger = audit_logger
        
        # Extract configurations
        self.currency_config = self.config.get("currency_stripping", {})
        self.string_num_config = self.config.get("string_numbers", {})
        self.type_config = self.config.get("types", {})

    def clean(self, df):
        cleaned_df = df.copy()
        
        # 1. Resolve Word Numbers (e.g. 'ten' -> 10)
        str_num_cols = self.string_num_config.get("target_columns", [])
        word_to_num_map = self.string_num_config.get("word_to_num", {})
        
        for col in str_num_cols:
            if col not in cleaned_df.columns:
                continue
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2
                if pd.isna(raw_val):
                    continue
                
                raw_str = str(raw_val).strip().lower()
                if raw_str in word_to_num_map:
                    numeric_val = word_to_num_map[raw_str]
                    self.logger.log_issue(
                        row_num, col, raw_val, numeric_val,
                        "Numeric Text Normalization", "Medium", f"Converted number word '{raw_val}' to {numeric_val}"
                    )
                    cleaned_df.at[idx, col] = numeric_val

        # 2. Currency Symbol and Punctuation Stripping
        currency_cols = self.currency_config.get("target_columns", [])
        chars_to_strip = self.currency_config.get("chars_to_remove", [])
        
        for col in currency_cols:
            if col not in cleaned_df.columns:
                continue
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2
                if pd.isna(raw_val) or isinstance(raw_val, (int, float)):
                    continue
                
                raw_str = str(raw_val).strip()
                cleaned_str = raw_str
                for char in chars_to_strip:
                    cleaned_str = cleaned_str.replace(char, "")
                
                # Check if it was modified
                if cleaned_str != raw_str:
                    try:
                        numeric_val = float(cleaned_str)
                        self.logger.log_issue(
                            row_num, col, raw_val, numeric_val,
                            "Currency Format Cleaning", "Low", f"Stripped currency formatting from: {raw_str}"
                        )
                        cleaned_df.at[idx, col] = numeric_val
                    except ValueError:
                        self.logger.log_issue(
                            row_num, col, raw_val, "Manual Review",
                            "Invalid Numeric Format", "High", f"Unable to parse number after stripping: {cleaned_str}"
                        )
                        cleaned_df.at[idx, col] = None

        # 3. Standard Cast Types
        for col, target_type in self.type_config.items():
            if col not in cleaned_df.columns:
                continue
            
            # Run cast row-by-row to log exceptions and handle errors gracefully
            for idx, val in cleaned_df[col].items():
                row_num = idx + 2
                if pd.isna(val) or val == "":
                    cleaned_df.at[idx, col] = None
                    continue
                
                try:
                    if target_type == "integer":
                        # Convert to float first, then round to avoid int conversion of decimal strings
                        cleaned_df.at[idx, col] = int(round(float(val)))
                    elif target_type == "float":
                        cleaned_df.at[idx, col] = float(val)
                    elif target_type == "string":
                        cleaned_df.at[idx, col] = str(val)
                except Exception as e:
                    self.logger.log_issue(
                        row_num, col, val, "Manual Review",
                        "Type Casting Mismatch", "High", f"Failed to cast to type '{target_type}': {str(e)}"
                    )
                    cleaned_df.at[idx, col] = None

        # 4. Percentage Normalization
        pct_config = self.config.get("percentage_normalization", {})
        pct_cols = pct_config.get("target_columns", [])
        pct_scale = pct_config.get("target_scale", 100)
        
        for col in pct_cols:
            if col not in cleaned_df.columns:
                continue
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2
                if pd.isna(raw_val) or raw_val == "":
                    continue
                try:
                    val = float(raw_val)
                    # If target_scale is 100, scale any value <= 1.0 (excluding 0)
                    if pct_scale == 100 and 0.0 < val <= 1.0:
                        corrected_val = val * 100
                        self.logger.log_issue(
                            row_num, col, raw_val, corrected_val,
                            "Percentage Normalization", "Low", f"Converted percentage fraction '{raw_val}' to '{corrected_val}%'"
                        )
                        cleaned_df.at[idx, col] = corrected_val
                except ValueError:
                    pass

        return cleaned_df
