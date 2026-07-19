from datetime import datetime
import pandas as pd

class AuditLogger:
    def __init__(self):
        self.logs = []

    def log_issue(self, row_idx, column, original_value, corrected_value, issue_type, severity, correction_rule, confidence="Rule-Based"):
        """Logs a data correction or validation warning.
        
        Args:
            row_idx: 1-indexed row number in raw Excel file
            column: Name of standard column
            original_value: Uncleaned raw cell value
            corrected_value: Cleaned/Modified cell value (or 'Manual Review')
            issue_type: Type classification (e.g. 'Date Format', 'Missing Value')
            severity: 'Low', 'Medium', 'High'
            correction_rule: Human readable rule tag
            confidence: Conf level ('Rule-Based', 'AI-High', 'AI-Low')
        """
        self.logs.append({
            "Row Number": row_idx,
            "Column": column,
            "Original Value": str(original_value) if original_value is not None else "",
            "Corrected Value": str(corrected_value) if corrected_value is not None else "",
            "Issue Type": issue_type,
            "Severity": severity,
            "Correction Rule": correction_rule,
            "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "Confidence": confidence
        })

    def get_logs(self):
        return self.logs

    def to_dataframe(self):
        if not self.logs:
            return pd.DataFrame(columns=[
                "Row Number", "Column", "Original Value", "Corrected Value",
                "Issue Type", "Severity", "Correction Rule", "Timestamp", "Confidence"
            ])
        return pd.DataFrame(self.logs)

    def clear(self):
        self.logs = []
