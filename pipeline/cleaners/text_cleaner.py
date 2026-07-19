import re
import pandas as pd

class TextCleaner:
    def __init__(self, validation_rules, category_mapping, audit_logger):
        """Initializes with the rules configuration, category mapping configuration, and logger."""
        self.rules = validation_rules
        self.category_config = category_mapping
        self.logger = audit_logger
        
        # Extract reporting period configs
        period_config = self.rules.get("reporting_period_normalization", {})
        self.period_col = period_config.get("target_column")
        self.period_patterns = period_config.get("patterns", [])

        # Extract category configs
        self.category_col = self.category_config.get("target_column")
        self.category_maps = self.category_config.get("mappings", {})

    def clean(self, df):
        cleaned_df = df.copy()
        
        # 1. Clean Reporting Period
        if self.period_col and self.period_col in cleaned_df.columns:
            for idx, raw_val in cleaned_df[self.period_col].items():
                row_num = idx + 2
                if pd.isna(raw_val) or str(raw_val).strip() == "":
                    continue
                
                raw_str = str(raw_val).strip()
                normalized_str = raw_str
                matched = False
                
                for item in self.period_patterns:
                    match_pat = item.get("match")
                    replace_val = item.get("replace")
                    if re.match(match_pat, raw_str, re.IGNORECASE):
                        normalized_str = replace_val
                        matched = True
                        break
                
                if matched and normalized_str != raw_str:
                    self.logger.log_issue(
                        row_num, self.period_col, raw_val, normalized_str,
                        "Period Normalization", "Low", f"Standardized reporting period using match pattern"
                    )
                cleaned_df.at[idx, self.period_col] = normalized_str

        # 2. Clean Categories
        if self.category_col and self.category_col in cleaned_df.columns:
            for idx, raw_val in cleaned_df[self.category_col].items():
                row_num = idx + 2
                if pd.isna(raw_val) or str(raw_val).strip() == "":
                    continue
                
                raw_str = str(raw_val).strip()
                raw_lower = raw_str.lower()
                
                if raw_lower in self.category_maps:
                    canonical_val = self.category_maps[raw_lower]
                    if canonical_val != raw_str:
                        self.logger.log_issue(
                            row_num, self.category_col, raw_val, canonical_val,
                            "Category Standardization", "Low", f"Normalized category to canonical: {canonical_val}"
                        )
                    cleaned_df.at[idx, self.category_col] = canonical_val
                else:
                    self.logger.log_issue(
                        row_num, self.category_col, raw_val, raw_str,
                        "Unknown Category Warning", "Medium", "Value not matching canonical category list"
                    )

        # 3. Clean Month Names (if present)
        month_config = self.rules.get("month_normalization", {})
        month_col = month_config.get("target_column") if isinstance(month_config, dict) else None
        month_output = month_config.get("output_format", "auto") if isinstance(month_config, dict) else "auto"
        
        month_cols = []
        if month_col and month_col in cleaned_df.columns:
            month_cols.append(month_col)
        else:
            month_cols = [col for col in cleaned_df.columns if str(col).strip().lower() in ["month", "month_name"]]
            
        for m_col in month_cols:
            month_map = {
                "january": "Jan", "jan": "Jan", "janaury": "Jan", "januray": "Jan",
                "february": "Feb", "feb": "Feb", "feburary": "Feb", "febuary": "Feb",
                "march": "Mar", "mar": "Mar",
                "april": "Apr", "apr": "Apr",
                "may": "May",
                "june": "Jun", "jun": "Jun",
                "july": "Jul", "jul": "Jul",
                "august": "Aug", "aug": "Aug",
                "september": "Sep", "sep": "Sep", "sept": "Sep",
                "october": "Oct", "oct": "Oct",
                "november": "Nov", "nov": "Nov",
                "december": "Dec", "dec": "Dec"
            }
            # Determine if the column is mostly full month names or short month names
            full_names_count = 0
            short_names_count = 0
            for idx, raw_val in cleaned_df[m_col].items():
                if pd.isna(raw_val):
                    continue
                val_str = str(raw_val).strip().lower()
                if val_str in ["january", "february", "march", "april", "june", "july", "august", "september", "october", "november", "december"]:
                    full_names_count += 1
                elif val_str in ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]:
                    short_names_count += 1
            
            if month_output == "short":
                use_full_name = False
            elif month_output == "long":
                use_full_name = True
            else:
                use_full_name = full_names_count > short_names_count
            
            full_month_map = {
                "Jan": "January", "Feb": "February", "Mar": "March", "Apr": "April",
                "May": "May", "Jun": "June", "Jul": "July", "Aug": "August",
                "Sep": "September", "Oct": "October", "Nov": "November", "Dec": "December"
            }
            
            for idx, raw_val in cleaned_df[m_col].items():
                row_num = idx + 2
                if pd.isna(raw_val) or str(raw_val).strip() == "":
                    continue
                
                raw_str = str(raw_val).strip()
                raw_lower = raw_str.lower()
                
                if raw_lower in month_map:
                    std_val = month_map[raw_lower]
                    if use_full_name:
                        std_val = full_month_map[std_val]
                        
                    if std_val != raw_str:
                        self.logger.log_issue(
                            row_num, m_col, raw_val, std_val,
                            "Month Name Standardization", "Low", f"Standardized inconsistent month name: {raw_str} -> {std_val}"
                        )
                        cleaned_df.at[idx, m_col] = std_val

        # 4. Strip spaces, collapse spaces, remove hidden/control chars, and casing standardization
        casing_config = self.rules.get("casing_normalization", {})
        for col in cleaned_df.columns:
            if pd.api.types.is_object_dtype(cleaned_df[col]) or pd.api.types.is_string_dtype(cleaned_df[col]):
                for idx, raw_val in cleaned_df[col].items():
                    if pd.isna(raw_val) or not isinstance(raw_val, str):
                        continue
                    
                    row_num = idx + 2
                    # Collapse multiple spaces, remove control/hidden chars
                    val_clean = re.sub(r'[\x00-\x1f\x7f-\x9f\u200b-\u200d\ufeff]', '', raw_val)
                    val_clean = re.sub(r'\s+', ' ', val_clean).strip()
                    
                    # Casing standardization
                    if col in casing_config:
                        case_type = casing_config[col].lower()
                        if case_type in ["upper", "uppercase"]:
                            val_clean = val_clean.upper()
                        elif case_type in ["lower", "lowercase"]:
                            val_clean = val_clean.lower()
                        elif case_type in ["title", "titlecase", "title case"]:
                            val_clean = val_clean.title()
                            
                    if val_clean != raw_val:
                        self.logger.log_issue(
                            row_num, col, raw_val, val_clean,
                            "Text Normalization", "Low", f"Standardized text formatting / casing"
                        )
                        cleaned_df.at[idx, col] = val_clean

        return cleaned_df

