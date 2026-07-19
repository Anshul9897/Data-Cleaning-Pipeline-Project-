import pandas as pd
import numpy as np

class ReferenceValidator:
    def __init__(self, validation_rules, audit_logger):
        """Initializes with validation rules configuration and logger."""
        self.config = validation_rules
        self.logger = audit_logger
        self.references = self.config.get("cross_sheet_references", [])

    def validate(self, df, reference_sheets=None):
        """Validates referential integrity against configured datasets.
        
        Performs field alignments, key recovery, and column enrichments.
        """
        if df.empty or not reference_sheets:
            return df
            
        cleaned_df = df.copy()
        
        for ref in self.references:
            ref_sheet_name = ref.get("reference_sheet")
            ref_key = ref.get("reference_key")
            local_key = ref.get("local_key")
            alignments = ref.get("alignments", [])
            enrichments = ref.get("enrichments", [])
            
            if local_key not in cleaned_df.columns:
                continue
                
            if ref_sheet_name not in reference_sheets:
                # Reference dataset is missing from workbook, log a warning
                self.logger.log_issue(
                    1, local_key, "Missing Reference Sheet", "Manual Review",
                    "Missing Dataset Warning", "High", f"Reference dataset sheet '{ref_sheet_name}' is not loaded"
                )
                continue
                
            ref_df = reference_sheets[ref_sheet_name]
            
            # 1. Build lookup dictionaries from the reference sheet
            # Map: ref_key -> ref_row_dict
            ref_lookup = {}
            for _, r in ref_df.iterrows():
                key_val = str(r.get(ref_key, "")).strip()
                if key_val:
                    ref_lookup[key_val] = r.to_dict()
                    
            # Build unique reverse lookup maps for alignments to allow key recovery
            # For each alignment field: lowercase_aligned_val -> unique_ref_key
            reverse_lookups = {}
            for align in alignments:
                local_f = align.get("local_field")
                ref_f = align.get("reference_field")
                
                # Count frequency of each reference value to ensure we only map unique matches
                val_counts = ref_df[ref_f].dropna().astype(str).str.strip().str.lower().value_counts()
                unique_vals = val_counts[val_counts == 1].index
                
                rev_map = {}
                for _, r in ref_df.iterrows():
                    key_val = str(r.get(ref_key, "")).strip()
                    val_str = str(r.get(ref_f, "")).strip().lower()
                    if val_str in unique_vals and key_val:
                        rev_map[val_str] = key_val
                
                reverse_lookups[local_f] = rev_map

            # 2. Iterate through each row in the local dataframe
            for idx, row in cleaned_df.iterrows():
                row_num = idx + 2
                raw_local_key_val = row[local_key]
                local_key_val = str(raw_local_key_val).strip() if pd.notna(raw_local_key_val) else ""
                
                ref_row = None
                key_recovered = False
                
                # Check if local key is valid
                if local_key_val in ref_lookup:
                    ref_row = ref_lookup[local_key_val]
                else:
                    # Key is missing or invalid, try to recover it using unique alignments
                    for align in alignments:
                        local_f = align.get("local_field")
                        if local_f not in cleaned_df.columns:
                            continue
                        local_f_val = str(row[local_f]).strip().lower() if pd.notna(row[local_f]) else ""
                        
                        rev_map = reverse_lookups.get(local_f, {})
                        if local_f_val in rev_map:
                            recovered_key = rev_map[local_f_val]
                            ref_row = ref_lookup[recovered_key]
                            cleaned_df.at[idx, local_key] = recovered_key
                            key_recovered = True
                            
                            self.logger.log_issue(
                                row_num, local_key, raw_local_key_val, recovered_key,
                                "Reference Key Recovery", "Medium", f"Recovered missing key using unique field '{local_f}'"
                            )
                            break
                            
                # 3. Perform Alignments and Enrichments if reference row found
                if ref_row:
                    # Align existing fields
                    for align in alignments:
                        local_f = align.get("local_field")
                        ref_f = align.get("reference_field")
                        
                        if local_f not in cleaned_df.columns:
                            continue
                            
                        raw_local_f_val = row[local_f]
                        local_f_val = str(raw_local_f_val).strip() if pd.notna(raw_local_f_val) else ""
                        ref_f_val = str(ref_row.get(ref_f, "")).strip()
                        
                        if local_f_val.lower() != ref_f_val.lower():
                            cleaned_df.at[idx, local_f] = ref_f_val
                            self.logger.log_issue(
                                row_num, local_f, raw_local_f_val, ref_f_val,
                                "Field Alignment Correction", "Low", f"Aligned field to match reference canonical value"
                            )
                            
                    # Enrich new fields
                    for enrich in enrichments:
                        local_f = enrich.get("local_field")
                        ref_f = enrich.get("reference_field")
                        
                        # Fetch canonical value
                        ref_f_val = ref_row.get(ref_f)
                        
                        # Add or update local enrichment field
                        raw_local_f_val = row.get(local_f) if local_f in cleaned_df.columns else None
                        cleaned_df.at[idx, local_f] = ref_f_val
                        
                        # If a column was already present and mismatched, log it
                        if raw_local_f_val is not None and pd.notna(raw_local_f_val):
                            if str(raw_local_f_val).strip().lower() != str(ref_f_val).strip().lower():
                                self.logger.log_issue(
                                    row_num, local_f, raw_local_f_val, ref_f_val,
                                    "Field Enrichment Mismatch", "Low", f"Corrected enrichment field from reference data"
                                )
                else:
                    # Unresolved reference - log a warning and flag for manual review
                    self.logger.log_issue(
                        row_num, local_key, raw_local_key_val, "Manual Review",
                        "Unresolved Reference Error", "High", f"Value does not match any entry in reference '{ref_sheet_name}'"
                    )
                    # Set key and alignments to None or flag
                    cleaned_df.at[idx, local_key] = None
                    for align in alignments:
                        local_f = align.get("local_field")
                        if local_f in cleaned_df.columns:
                            cleaned_df.at[idx, local_f] = None
                            
        return cleaned_df
