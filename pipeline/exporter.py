import os
import openpyxl
import pandas as pd

class Exporter:
    def __init__(self, loader, audit_logger):
        """Initializes the Exporter with configs and logger.
        
        Args:
            loader: The DatasetLoader instance.
            audit_logger: The AuditLogger instance.
        """
        self.loader = loader
        self.logger = audit_logger
        self.column_mapping = self.loader.column_mapping

    def export_excel(self, cleaned_df, raw_file_path, output_dir, original_df):
        """Modifies the target sheet in-place in the raw workbook and saves it.
        
        Preserves formatting and sheet structures.
        """
        os.makedirs(output_dir, exist_ok=True)
        output_file_path = os.path.join(output_dir, "Cleaned_Data.xlsx")
        
        target_sheet_name = getattr(self.loader, "resolved_target_sheet", self.column_mapping.get("target_sheet"))
        
        # Load the workbook
        wb = openpyxl.load_workbook(raw_file_path)
        if target_sheet_name not in wb.sheetnames:
            if len(wb.sheetnames) == 1:
                target_sheet_name = wb.sheetnames[0]
            else:
                raise ValueError(f"Target sheet '{target_sheet_name}' not found in loaded workbook.")
            
        ws = wb[target_sheet_name]
        
        # Map cleaned_df columns back to their original names
        export_df = cleaned_df.rename(columns=self.loader.standard_to_original)
        
        # 1. Update changed cells in-place
        # Find column position in the excel sheet based on header name
        header_row = 1
        excel_col_mapping = {}
        for col_idx in range(1, ws.max_column + 1):
            header_val = ws.cell(row=header_row, column=col_idx).value
            if header_val is not None:
                excel_col_mapping[str(header_val).strip()] = col_idx
                
        # Compare and update cells for remaining indices
        for idx in export_df.index:
            excel_row = idx + 2 # Row 1 is header, index 0 is row 2
            
            for col_name in export_df.columns:
                if col_name in excel_col_mapping:
                    excel_col_idx = excel_col_mapping[col_name]
                    cleaned_val = export_df.loc[idx, col_name]
                    original_val = original_df.loc[idx, col_name] if col_name in original_df.columns else None
                    
                    # Convert to comparable formats
                    def get_comparable(val):
                        if val is None or pd.isna(val) or str(val).strip() == "":
                            return None
                        try:
                            return round(float(val), 6)
                        except (ValueError, TypeError):
                            return str(val).strip()
                            
                    comp_clean = get_comparable(cleaned_val)
                    comp_orig = get_comparable(original_val)
                    
                    if comp_clean != comp_orig:
                        ws.cell(row=excel_row, column=excel_col_idx, value=cleaned_val)
                        
        # 2. Delete empty or duplicate rows
        deleted_indices = sorted(list(set(original_df.index) - set(export_df.index)), reverse=True)
        
        for idx in deleted_indices:
            excel_row = idx + 2
            ws.delete_rows(excel_row)
            
        # Save output workbook
        wb.save(output_file_path)
        return output_file_path

    def export_issue_log(self, output_dir):
        """Saves the logged issues to output_dir/Issue_Log.csv."""
        os.makedirs(output_dir, exist_ok=True)
        log_file_path = os.path.join(output_dir, "Issue_Log.csv")
        df_logs = self.logger.to_dataframe()
        df_logs.to_csv(log_file_path, index=False)
        return log_file_path

    def generate_summary_report(self, output_dir, stats):
        """Generates outputs/Pipeline_Summary.md with run statistics."""
        os.makedirs(output_dir, exist_ok=True)
        summary_path = os.path.join(output_dir, "Pipeline_Summary.md")
        
        df_logs = self.logger.to_dataframe()
        
        total_issues = len(df_logs)
        corrected_issues = len(df_logs[df_logs["Corrected Value"] != "Manual Review"])
        manual_review = len(df_logs[df_logs["Corrected Value"] == "Manual Review"])
        
        breakdown = df_logs["Issue Type"].value_counts().to_dict()
        breakdown_str = ""
        for issue_type, count in breakdown.items():
            breakdown_str += f"- **{issue_type}**: {count}\n"
            
        report_content = f"""# Data Cleaning Summary Report

## Execution Metadata
- **Status**: Completed Successfully
- **Run Date**: {stats.get('run_date', '')}
- **Duration**: {stats.get('execution_time_seconds', 0.0):.3f} seconds
- **Rows Processed**: {stats.get('rows_processed', 0)}
- **Initial Quality Score**: {stats.get('score_before', 0.0):.1f}%
- **Final Quality Score**: {stats.get('score_after', 0.0):.1f}%

## Quality Metrics Summary
- **Total Issues Detected**: {total_issues}
- **Issues Automatically Corrected**: {corrected_issues}
- **Records Flagged for Manual Review**: {manual_review}

## Detailed Issue Breakdown
{breakdown_str if breakdown_str else "No issues detected."}

## Output Files Generated
1. **Cleaned_Data.xlsx**: Contains fully sanitized, typecasted transaction data alongside reference master tabs.
2. **Issue_Log.csv**: Detailed row-by-row audit log of all changes and warnings.
"""
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write(report_content)
        return summary_path

    def generate_html_report(self, output_dir, stats):
        """Generates outputs/Validation_Report.html containing styled stats and manual review lists."""
        os.makedirs(output_dir, exist_ok=True)
        report_path = os.path.join(output_dir, "Validation_Report.html")
        
        df_logs = self.logger.to_dataframe()
        manual_review_df = df_logs[df_logs["Corrected Value"] == "Manual Review"]
        
        # Build HTML table for manual review items
        manual_rows_html = ""
        if manual_review_df.empty:
            manual_rows_html = "<tr><td colspan='6' style='text-align: center; color: #00e676;'>No items require manual review.</td></tr>"
        else:
            for _, r in manual_review_df.iterrows():
                manual_rows_html += f"""
                <tr>
                    <td>{r['Row Number']}</td>
                    <td><b>{r['Column']}</b></td>
                    <td style='color: #ff3d00;'>{r['Original Value']}</td>
                    <td><i>{r['Issue Type']}</i></td>
                    <td>{r['Severity']}</td>
                    <td>{r['Correction Rule']}</td>
                </tr>
                """
                
        # Build issue breakdown table
        breakdown = df_logs["Issue Type"].value_counts().to_dict()
        breakdown_rows = ""
        for issue, cnt in breakdown.items():
            breakdown_rows += f"<tr><td>{issue}</td><td>{cnt}</td></tr>"
            
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Data Validation Summary Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background-color: #f8f9fa;
            color: #333333;
            margin: 0;
            padding: 40px;
        }}
        .container {{
            max-width: 1000px;
            background-color: #ffffff;
            margin: 0 auto;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.08);
        }}
        h1 {{
            border-bottom: 2px solid #2b5c8f;
            color: #2b5c8f;
            padding-bottom: 10px;
            margin-top: 0;
        }}
        h2 {{
            color: #4a5568;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 5px;
        }}
        .score-box {{
            display: flex;
            justify-content: space-between;
            margin-bottom: 30px;
        }}
        .score-card {{
            flex: 1;
            background-color: #f7fafc;
            border: 1px solid #e2e8f0;
            border-radius: 6px;
            padding: 20px;
            text-align: center;
            margin: 0 10px;
        }}
        .score-card h3 {{
            margin: 0 0 10px 0;
            font-size: 14px;
            text-transform: uppercase;
            color: #718096;
        }}
        .score-card .value {{
            font-size: 36px;
            font-weight: bold;
        }}
        .score-card.before .value {{ color: #e53e3e; }}
        .score-card.after .value {{ color: #38a169; }}
        .stats-table, .review-table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
        }}
        .stats-table th, .stats-table td, .review-table th, .review-table td {{
            border: 1px solid #e2e8f0;
            padding: 10px;
            text-align: left;
        }}
        .stats-table th, .review-table th {{
            background-color: #edf2f7;
            color: #4a5568;
        }}
        .review-table tr:nth-child(even) {{
            background-color: #fcfcfc;
        }}
        .btn-print {{
            float: right;
            background-color: #2b5c8f;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 4px;
            cursor: pointer;
            font-weight: bold;
        }}
        @media print {{
            body {{ padding: 0; background-color: #ffffff; }}
            .container {{ box-shadow: none; padding: 0; }}
            .btn-print {{ display: none; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <button class="btn-print" onclick="window.print()">Print / Save as PDF</button>
        <h1>Data Validation & Cleaning Summary</h1>
        
        <div class="score-box">
            <div class="score-card before">
                <h3>Initial Quality Score</h3>
                <div class="value">{stats.get('score_before', 0.0):.1f}%</div>
            </div>
            <div class="score-card after">
                <h3>Final Quality Score</h3>
                <div class="value">{stats.get('score_after', 0.0):.1f}%</div>
            </div>
            <div class="score-card">
                <h3>Execution Duration</h3>
                <div class="value">{stats.get('execution_time_seconds', 0.0):.3f}s</div>
            </div>
        </div>

        <h2>Execution Metadata</h2>
        <table class="stats-table">
            <tr>
                <td><b>Run Date</b></td>
                <td>{stats.get('run_date', '')}</td>
            </tr>
            <tr>
                <td><b>Rows Ingested</b></td>
                <td>{stats.get('rows_processed', 0)}</td>
            </tr>
            <tr>
                <td><b>Total Validation Anomalies Found</b></td>
                <td>{len(df_logs)}</td>
            </tr>
        </table>

        <h2>Issue Breakdown by Type</h2>
        <table class="stats-table">
            <thead>
                <tr>
                    <th>Anomaly Category</th>
                    <th>Count</th>
                </tr>
            </thead>
            <tbody>
                {breakdown_rows if breakdown_rows else "<tr><td colspan='2'>No anomalies registered.</td></tr>"}
            </tbody>
        </table>

        <h2>Items Flagged for Manual Review</h2>
        <p>The following records require manual inspection before final ledger integration:</p>
        <table class="review-table">
            <thead>
                <tr>
                    <th>Row Number</th>
                    <th>Target Column</th>
                    <th>Raw Value</th>
                    <th>Anomaly Category</th>
                    <th>Severity</th>
                    <th>Validation Rule Description</th>
                </tr>
            </thead>
            <tbody>
                {manual_rows_html}
            </tbody>
        </table>
    </div>
</body>
</html>
"""
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        return report_path
