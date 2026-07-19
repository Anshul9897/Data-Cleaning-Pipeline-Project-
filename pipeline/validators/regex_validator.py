import re
import pandas as pd

class RegexValidator:
    def __init__(self, validation_rules, audit_logger):
        """Initializes with validation rules configuration and logger."""
        self.config = validation_rules
        self.logger = audit_logger
        self.regex_config = self.config.get("regex_validation", {})

    def validate(self, df):
        if df.empty:
            return df
            
        cleaned_df = df.copy()
        
        for col, rules in self.regex_config.items():
            if col not in cleaned_df.columns:
                continue
                
            pattern = rules.get("pattern")
            severity = rules.get("severity", "Medium")
            message = rules.get("message", "Regex format mismatch")
            
            if not pattern:
                continue
                
            compiled_pat = re.compile(pattern)
            
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2
                if pd.isna(raw_val) or str(raw_val).strip() == "":
                    continue
                
                val_str = str(raw_val).strip()
                if not compiled_pat.match(val_str):
                    self.logger.log_issue(
                        row_num, col, raw_val, val_str,
                        "Regex Format Mismatch", severity, message,
                        confidence="Rule-Based"
                    )
                    
        return cleaned_df
