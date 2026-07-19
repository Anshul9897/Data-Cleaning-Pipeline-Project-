import pandas as pd

class DuplicateValidator:
    def __init__(self, validation_rules, audit_logger):
        """Initializes with validation rules configuration and logger."""
        self.config = validation_rules
        self.logger = audit_logger
        self.unique_keys = self.config.get("unique_keys", [])

    def validate(self, df):
        """Finds and handles duplicate records.
        
        1. Exact duplicate rows (completely identical values across all columns)
        2. Duplicate business keys (e.g. transaction_id)
        """
        if df.empty:
            return df
            
        cleaned_df = df.copy()
        
        # 1. Complete duplicate rows
        dup_mask = cleaned_df.duplicated(keep='first')
        dup_count = dup_mask.sum()
        
        if dup_count > 0:
            dup_indices = cleaned_df[dup_mask].index
            for idx in dup_indices:
                row_num = idx + 2
                self.logger.log_issue(
                    row_num, "ALL_COLUMNS", "Duplicate complete row", "Dropped",
                    "Duplicate Row Detection", "Medium", "Removed identical duplicate row"
                )
            # Drop complete duplicates (DO NOT call reset_index)
            cleaned_df = cleaned_df[~dup_mask]

        # 2. Duplicate unique business keys (e.g., transaction_id)
        for key in self.unique_keys:
            if key not in cleaned_df.columns:
                continue
                
            # Find duplicates for this key
            key_dup_mask = cleaned_df.duplicated(subset=[key], keep='first')
            key_dup_count = key_dup_mask.sum()
            
            if key_dup_count > 0:
                dup_indices = cleaned_df[key_dup_mask].index
                for idx in dup_indices:
                    row_num = idx + 2
                    val = cleaned_df.at[idx, key]
                    self.logger.log_issue(
                        row_num, key, val, "Dropped Duplicate",
                        "Duplicate Transaction_ID", "High", f"Removed record with duplicate key '{key}'"
                    )
                # Drop records containing duplicate business key (DO NOT call reset_index)
                cleaned_df = cleaned_df[~key_dup_mask]
                
        # 3. Duplicate checks (warnings only, no dropping)
        dup_detect = self.config.get("duplicate_detection", [])
        if isinstance(dup_detect, list):
            for item in dup_detect:
                col = None
                sev = "Medium"
                msg = "Duplicate value detected"
                if isinstance(item, dict):
                    col = item.get("column")
                    sev = item.get("severity", "Medium")
                    msg = item.get("message", "Duplicate value detected")
                elif isinstance(item, str):
                    col = item
                    msg = f"Duplicate value detected in column: {col}"
                
                if col and col in cleaned_df.columns:
                    dup_mask = cleaned_df.duplicated(subset=[col], keep='first')
                    for idx, val in cleaned_df[dup_mask][col].items():
                        row_num = idx + 2
                        self.logger.log_issue(
                            row_num, col, val, val,
                            "Duplicate Value Warning", sev, msg
                        )
                        
        return cleaned_df
