import pandas as pd

class BooleanCleaner:
    def __init__(self, boolean_mapping, audit_logger):
        """Initializes with boolean mapping configuration and logger."""
        self.config = boolean_mapping
        self.logger = audit_logger
        
        # Extract configurations
        self.target_columns = self.config.get("target_columns", [])
        self.true_candidates = [str(v).strip().lower() for v in self.config.get("true_values", [])]
        self.false_candidates = [str(v).strip().lower() for v in self.config.get("false_values", [])]
        self.output_true = self.config.get("output_true", "Yes")
        self.output_false = self.config.get("output_false", "No")

    def clean(self, df):
        cleaned_df = df.copy()
        
        for col in self.target_columns:
            if col not in cleaned_df.columns:
                continue
                
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2
                if pd.isna(raw_val) or str(raw_val).strip() == "":
                    # If flag is missing, log warning and set to a default (usually No)
                    self.logger.log_issue(
                        row_num, col, raw_val, self.output_false,
                        "Missing Boolean Flag", "Medium", f"Defaulted missing boolean flag to '{self.output_false}'"
                    )
                    cleaned_df.at[idx, col] = self.output_false
                    continue
                
                raw_str = str(raw_val).strip().lower()
                
                if raw_str in self.true_candidates:
                    if raw_val != self.output_true:
                        self.logger.log_issue(
                            row_num, col, raw_val, self.output_true,
                            "Boolean Normalization", "Low", f"Standardized boolean flag to '{self.output_true}'"
                        )
                    cleaned_df.at[idx, col] = self.output_true
                elif raw_str in self.false_candidates:
                    if raw_val != self.output_false:
                        self.logger.log_issue(
                            row_num, col, raw_val, self.output_false,
                            "Boolean Normalization", "Low", f"Standardized boolean flag to '{self.output_false}'"
                        )
                    cleaned_df.at[idx, col] = self.output_false
                else:
                    # Log warning for invalid value, set to output_false
                    self.logger.log_issue(
                        row_num, col, raw_val, self.output_false,
                        "Invalid Boolean Flag Warning", "Medium", f"Unrecognized boolean value '{raw_val}', defaulted to '{self.output_false}'"
                    )
                    cleaned_df.at[idx, col] = self.output_false
                    
        return cleaned_df
