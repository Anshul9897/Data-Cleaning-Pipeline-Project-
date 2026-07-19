import pandas as pd

class CategoryValidator:
    def __init__(self, validation_rules, audit_logger):
        self.config = validation_rules
        self.logger = audit_logger
        self.allowed_values = self.config.get("allowed_values", {})

    def validate(self, df):
        cleaned_df = df.copy()
        if not self.allowed_values:
            return cleaned_df
            
        category_mappings = self.config.get("category_mappings", {})
            
        for col, allowed in self.allowed_values.items():
            if col not in cleaned_df.columns or allowed is None:
                continue
            allowed_set = set(allowed)
            
            # Normalize keys of mappings for this column
            col_mappings = category_mappings.get(col, {})
            norm_col_mappings = {str(k).strip().lower(): v for k, v in col_mappings.items()}
            
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2
                if raw_val is None or pd.isna(raw_val) or str(raw_val).strip() == "":
                    continue
                
                val_str = str(raw_val).strip()
                val_lower = val_str.lower()
                
                # 1. Apply category mapping first to correct typos
                if val_lower in norm_col_mappings:
                    mapped_val = norm_col_mappings[val_lower]
                    if mapped_val != raw_val:
                        cleaned_df.at[idx, col] = mapped_val
                        self.logger.log_issue(
                            row_num, col, raw_val, mapped_val,
                            "Category Mapping Correction", "Low", f"Corrected spelling typo '{raw_val}' to canonical category '{mapped_val}'"
                        )
                    val_str = mapped_val
                    val_lower = val_str.lower()
                
                # 2. Validate allowed values
                if val_str not in allowed_set:
                    # Try case-insensitive match to align case
                    matched_align = None
                    for a_val in allowed:
                        if a_val.lower() == val_lower:
                            matched_align = a_val
                            break
                    if matched_align:
                        if matched_align != cleaned_df.at[idx, col]:
                            cleaned_df.at[idx, col] = matched_align
                            self.logger.log_issue(
                                row_num, col, raw_val, matched_align,
                                "Category Alignment", "Low", f"Aligned category to standard casing: '{matched_align}'"
                            )
                    else:
                        self.logger.log_issue(
                            row_num, col, raw_val, "Manual Review",
                            "Invalid Category", "High", f"Value '{raw_val}' is not in configured allowed list: {allowed}"
                        )
                        cleaned_df.at[idx, col] = None
        return cleaned_df
