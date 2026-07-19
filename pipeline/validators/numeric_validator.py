import pandas as pd
import numpy as np

class NumericValidator:
    def __init__(self, validation_rules, audit_logger):
        """Initializes with validation rules configuration and logger."""
        self.config = validation_rules
        self.logger = audit_logger
        self.boundaries = self.config.get("numeric_boundaries", {})

    def validate(self, df):
        cleaned_df = df.copy()
        
        for col, rules in self.boundaries.items():
            if col not in cleaned_df.columns:
                continue
                
            min_val = rules.get("min")
            max_val = rules.get("max")
            on_failure = rules.get("on_failure", "flag")
            
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2
                if pd.isna(raw_val):
                    continue
                
                try:
                    val = float(raw_val)
                except ValueError:
                    continue
                
                # Check min constraint
                if min_val is not None and val < min_val:
                    if val < 0 and on_failure == "convert_to_absolute":
                        corrected_val = abs(val)
                        # Re-check min constraint after absolute conversion
                        if corrected_val >= min_val:
                            self.logger.log_issue(
                                row_num, col, raw_val, corrected_val,
                                "Negative Value Correction", "Medium", f"Converted negative value to absolute value"
                            )
                            cleaned_df.at[idx, col] = type(raw_val)(corrected_val) if isinstance(raw_val, (int, float)) else corrected_val
                        else:
                            self.logger.log_issue(
                                row_num, col, raw_val, "Manual Review",
                                "Out of Bounds Value", "High", f"Value is negative. Absolute value {corrected_val} is still below minimum {min_val}"
                            )
                            cleaned_df.at[idx, col] = None
                    else:
                        self.logger.log_issue(
                            row_num, col, raw_val, "Manual Review",
                            "Out of Bounds Value", "High", f"Value {val} is below minimum allowed value {min_val}"
                        )
                        cleaned_df.at[idx, col] = None
                
                # Check max constraint
                if max_val is not None and val > max_val:
                    self.logger.log_issue(
                        row_num, col, raw_val, "Manual Review",
                        "Out of Bounds Value", "High", f"Value {val} is above maximum allowed value {max_val}"
                    )
                    cleaned_df.at[idx, col] = None
                    
        return cleaned_df
