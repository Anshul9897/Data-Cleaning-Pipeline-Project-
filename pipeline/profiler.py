import pandas as pd
import numpy as np

class Profiler:
    def __init__(self, loader):
        """Initializes with DatasetLoader containing rule configs."""
        self.loader = loader
        self.scoring_config = self.loader.validation_rules.get("quality_scoring", {})

    def profile_data(self, df):
        """Profiles a DataFrame to get metadata statistics.
        
        Returns a dict of metrics:
            - total_rows
            - column_stats: dictionary containing count of nulls, unique count, data types
            - duplicate_rows: count of duplicate rows
        """
        stats = {
            "total_rows": len(df),
            "duplicate_rows": int(df.duplicated().sum()),
            "column_stats": {}
        }
        
        for col in df.columns:
            null_count = int(df[col].isna().sum())
            unique_vals = int(df[col].nunique())
            sample_vals = df[col].dropna().head(5).tolist()
            
            stats["column_stats"][col] = {
                "null_count": null_count,
                "null_percentage": float((null_count / len(df)) * 100) if len(df) > 0 else 0.0,
                "unique_count": unique_vals,
                "data_type": str(df[col].dtype),
                "samples": sample_vals
            }
            
        return stats

    def calculate_quality_score(self, total_rows, issue_logs_df):
        """Calculates a data quality score out of 100 based on validation rules.
        
        Penalties are loaded dynamically from validation_rules.yaml config.
        """
        if total_rows == 0:
            return 100.0
            
        score = 100.0
        
        # Load scoring weights or set defaults
        weights = {
            "duplicate": self.scoring_config.get("duplicate", 2.0),
            "arithmetic_mismatch": self.scoring_config.get("arithmetic_mismatch", 1.0),
            "normalization": self.scoring_config.get("normalization", 0.5),
            "missing_value": self.scoring_config.get("missing_value", 5.0),
            "regex_failure": self.scoring_config.get("regex_failure", 1.0),
            "unresolved_reference": self.scoring_config.get("unresolved_reference", 5.0)
        }
        
        for _, row in issue_logs_df.iterrows():
            issue_type = str(row.get("Issue Type", "")).lower()
            corrected_val = str(row.get("Corrected Value", ""))
            
            penalty = 0.5
            
            if "duplicate" in issue_type:
                penalty = weights["duplicate"]
            elif "arithmetic" in issue_type or "mismatch" in issue_type:
                penalty = weights["arithmetic_mismatch"]
            elif "regex" in issue_type or "pattern" in issue_type:
                penalty = weights["regex_failure"]
            elif "unresolved" in issue_type or "reference key" in issue_type:
                penalty = weights["unresolved_reference"]
            elif corrected_val == "manual review" or "missing" in issue_type:
                penalty = weights["missing_value"]
            elif "normalization" in issue_type or "standardization" in issue_type or "cleaning" in issue_type:
                penalty = weights["normalization"]
                
            score -= penalty
            
        return float(max(0.0, min(100.0, score)))
