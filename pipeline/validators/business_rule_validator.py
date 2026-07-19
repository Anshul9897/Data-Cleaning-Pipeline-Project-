import pandas as pd
import numpy as np
import re
import dateutil.parser

# Date helper functions for evaluation environment
def get_year(val):
    if pd.isna(val) or str(val).strip() == "":
        return None
    try:
        dt = pd.to_datetime(val)
        return int(dt.year)
    except Exception:
        try:
            dt = dateutil.parser.parse(str(val))
            return int(dt.year)
        except Exception:
            return None

def get_month_num(val):
    if pd.isna(val) or str(val).strip() == "":
        return None
    try:
        dt = pd.to_datetime(val)
        return int(dt.month)
    except Exception:
        try:
            dt = dateutil.parser.parse(str(val))
            return int(dt.month)
        except Exception:
            return None

def get_month_short(val):
    if pd.isna(val) or str(val).strip() == "":
        return None
    try:
        dt = pd.to_datetime(val)
        return dt.strftime('%b')
    except Exception:
        try:
            dt = dateutil.parser.parse(str(val))
            return dt.strftime('%b')
        except Exception:
            return None

def get_month_long(val):
    if pd.isna(val) or str(val).strip() == "":
        return None
    try:
        dt = pd.to_datetime(val)
        return dt.strftime('%B')
    except Exception:
        try:
            dt = dateutil.parser.parse(str(val))
            return dt.strftime('%B')
        except Exception:
            return None

eval_globals = {
    "get_year": get_year,
    "get_month_num": get_month_num,
    "get_month_short": get_month_short,
    "get_month_long": get_month_long
}

def safe_eval_expression(expr, row, columns, globals_dict=None):
    """Safely evaluates a Python math expression containing column names with special chars."""
    # Sort columns by length descending to match longer names first
    sorted_cols = sorted(columns, key=len, reverse=True)
    
    modified_expr = expr
    mapping = {}
    
    for i, col in enumerate(sorted_cols):
        if col in modified_expr:
            placeholder = f"__col_{i}__"
            modified_expr = modified_expr.replace(col, placeholder)
            val = row[col]
            
            if val is None or pd.isna(val) or str(val).strip() == "":
                mapping[placeholder] = 0.0
            else:
                try:
                    mapping[placeholder] = float(val)
                except ValueError:
                    mapping[placeholder] = str(val)
                    
    env = {}
    if globals_dict:
        env.update(globals_dict)
    env.update(mapping)
    
    return eval(modified_expr, {}, env)

class BusinessRuleValidator:
    def __init__(self, validation_rules, audit_logger):
        """Initializes with validation rules configuration and logger."""
        self.config = validation_rules
        self.logger = audit_logger
        self.formulas = self.config.get("mathematical_formulas", [])

    def validate(self, df):
        if df.empty:
            return df
            
        cleaned_df = df.copy()
        
        # 1. Evaluate mathematical formulas
        for formula in self.formulas:
            formula_name = formula.get("formula_name", "Formula Validation")
            target_col = formula.get("target_column")
            expr = formula.get("expression")
            precision = formula.get("precision", 2)
            on_mismatch = formula.get("on_mismatch", "flag")
            
            if target_col not in cleaned_df.columns:
                continue
                
            for idx, row in cleaned_df.iterrows():
                row_num = idx + 2
                
                try:
                    calculated_val = safe_eval_expression(expr, row, cleaned_df.columns, eval_globals)
                    calculated_val = round(float(calculated_val), precision)
                except Exception as e:
                    # If evaluation fails, skip or warn
                    continue
                
                raw_target_val = row[target_col]
                try:
                    target_val = round(float(raw_target_val), precision) if pd.notna(raw_target_val) else None
                except ValueError:
                    target_val = None
                
                if target_val is None or not np.isclose(target_val, calculated_val, atol=1e-5):
                    if on_mismatch == "recalculate":
                        corrected_val = calculated_val
                        self.logger.log_issue(
                            row_num, target_col, raw_target_val, corrected_val,
                            "Arithmetic Correction", "Medium", f"Recalculated {target_col} to match formula: {expr}"
                        )
                        cleaned_df.at[idx, target_col] = corrected_val
                    else:
                        self.logger.log_issue(
                            row_num, target_col, raw_target_val, "Manual Review",
                            "Arithmetic Mismatch", "High", f"Value does not match calculated formula: {expr} (expected {calculated_val})"
                        )
                        cleaned_df.at[idx, target_col] = None
                        
        # 2. Evaluate custom business rule assertions
        business_rules = self.config.get("business_rules", [])
        if isinstance(business_rules, list):
            for rule in business_rules:
                rule_name = rule.get("name", "Business Rule")
                assertion = rule.get("assertion")
                severity = rule.get("severity", "Medium")
                message = rule.get("message", "Business rule violation")
                
                if not assertion:
                    continue
                    
                for idx, row in cleaned_df.iterrows():
                    row_num = idx + 2
                    try:
                        result = safe_eval_expression(assertion, row, cleaned_df.columns, eval_globals)
                        if not result:
                            self.logger.log_issue(
                                row_num, "Multiple Columns", "Business Rule Violation", "Manual Review",
                                "Business Rule Violation", severity, f"{rule_name}: {message}"
                            )
                    except Exception as e:
                        continue
                        
        return cleaned_df
