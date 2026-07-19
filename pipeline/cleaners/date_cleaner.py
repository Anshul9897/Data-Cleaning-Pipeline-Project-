import re
from datetime import datetime
import pandas as pd

class DateCleaner:
    def __init__(self, config_rules, audit_logger):
        """Initializes with the validation rules configuration and logger."""
        self.config = config_rules
        self.logger = audit_logger
        self.date_config = self.config.get("date_formatting", {})
        self.target_columns = self.date_config.get("target_columns", [])
        self.output_format = self.date_config.get("output_format", "%Y-%m-%d")

    def clean(self, df):
        """Standardizes date columns in place based on config parameters.
        
        Tries to parse date formats:
        - DD-MMM-YY / DD-MMM-YYYY (e.g. 17-DEC-24)
        - YYYY-MM-DD
        - DD/MM/YYYY
        - MM/DD/YYYY (if DD/MM/YYYY parsing results in out-of-range or is ambiguous)
        """
        cleaned_df = df.copy()
        
        # Possible datetime formats to try
        date_formats = [
            "%d-%b-%y", "%d-%b-%Y",  # 17-DEC-24, 17-DEC-2024
            "%Y-%m-%d",              # 2025-12-31
            "%d/%m/%Y",              # 31/12/2025
            "%m/%d/%Y",              # 12/31/2025
            "%d-%m-%Y",              # 31-12-2025
            "%m-%d-%Y",              # 12-31-2025
            "%Y/%m/%d"               # 2025/12/31
        ]
        
        for col in self.target_columns:
            if col not in cleaned_df.columns:
                continue
                
            for idx, raw_val in cleaned_df[col].items():
                row_num = idx + 2 # Excel row (1-indexed header + 1-indexed pandas index)
                
                if pd.isna(raw_val) or str(raw_val).strip() == "":
                    self.logger.log_issue(
                        row_num, col, raw_val, "Manual Review",
                        "Missing Date", "High", "Date must be present"
                    )
                    cleaned_df.at[idx, col] = None
                    continue
                
                raw_str = str(raw_val).strip()
                parsed_date = None
                
                # Check if it's already a datetime object or timestamp
                if isinstance(raw_val, (datetime, pd.Timestamp)):
                    parsed_date = raw_val
                else:
                    # Check if raw_str is an Excel date serial number (e.g. 44927)
                    is_excel_serial = False
                    try:
                        num_val = float(raw_str)
                        if 30000 <= num_val <= 60000:
                            is_excel_serial = True
                    except ValueError:
                        pass
                        
                    if is_excel_serial:
                        try:
                            parsed_date = pd.to_datetime(float(raw_str), unit='D', origin='1899-12-30')
                        except Exception:
                            pass
                    else:
                        # Let's clean the string a bit (convert to uppercase for month abbreviations)
                        raw_str_upper = raw_str.upper()
                        
                        # Try custom format list
                        for fmt in date_formats:
                            try:
                                # Note: handle cases where locale month is dec -> DEC
                                parsed_date = datetime.strptime(raw_str_upper, fmt)
                                break
                            except ValueError:
                                continue
                
                if parsed_date:
                    formatted_val = parsed_date.strftime(self.output_format)
                    if formatted_val != raw_str:
                        self.logger.log_issue(
                            row_num, col, raw_val, formatted_val,
                            "Date Format Normalization", "Low", "Date format standardized to ISO"
                        )
                    cleaned_df.at[idx, col] = formatted_val
                else:
                    # Try using pandas general parser
                    try:
                        # dayfirst=True is generally preferred for UK locale
                        parsed_date = pd.to_datetime(raw_str, dayfirst=True, errors='raise')
                        formatted_val = parsed_date.strftime(self.output_format)
                        self.logger.log_issue(
                            row_num, col, raw_val, formatted_val,
                            "Date Format Normalization", "Medium", "Parsed date using pandas fallback"
                        )
                        cleaned_df.at[idx, col] = formatted_val
                    except Exception:
                        self.logger.log_issue(
                            row_num, col, raw_val, "Manual Review",
                            "Invalid Date Format", "High", "Failed to parse date string"
                        )
                        cleaned_df.at[idx, col] = None
                        
        return cleaned_df
