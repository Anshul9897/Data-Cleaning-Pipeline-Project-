import os
import yaml
import pandas as pd

def load_yaml(file_path):
    """Safely loads a YAML file and returns a dictionary."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Configuration file not found: {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)

class DatasetLoader:
    def __init__(self, config_dir):
        """Initializes the loader with paths to yaml configuration files."""
        self.config_dir = config_dir
        
        # Load and merge all config files in config_dir
        self.validation_rules = {}
        self.column_mapping = {}
        self.boolean_mapping = {}
        self.category_mapping = {}
        self.standard_to_original = {}
        
        if os.path.exists(config_dir):
            for file_name in os.listdir(config_dir):
                if file_name.endswith(('.yaml', '.yml')):
                    file_path = os.path.join(config_dir, file_name)
                    data = load_yaml(file_path)
                    if not data:
                        continue
                        
                    name_without_ext = os.path.splitext(file_name)[0]
                    
                    if name_without_ext == "column_mapping":
                        self.column_mapping = data
                        self.validation_rules.update(data)
                    elif name_without_ext == "boolean_mapping":
                        self.boolean_mapping = data
                        self.validation_rules.update(data)
                    elif name_without_ext == "category_mapping":
                        self.category_mapping = data
                        self.validation_rules.update(data)
                    elif name_without_ext == "allowed_values":
                        self.validation_rules["allowed_values"] = data
                    elif name_without_ext == "missing_values":
                        self.validation_rules["missing_values"] = data
                    elif name_without_ext == "numeric_rules":
                        self.validation_rules["numeric_boundaries"] = data
                    elif name_without_ext == "formulas":
                        self.validation_rules["formulas"] = data
                        # Also support mathematical_formulas format for generic rule engine compatibility
                        math_formulas = []
                        for target_col, f_info in data.items():
                            if isinstance(f_info, dict):
                                math_formulas.append({
                                    "formula_name": f"{target_col} Recalculation",
                                    "target_column": target_col,
                                    "expression": f_info.get("formula"),
                                    "precision": f_info.get("precision", 2),
                                    "on_mismatch": f_info.get("on_mismatch", "recalculate")
                                })
                        self.validation_rules["mathematical_formulas"] = math_formulas
                    elif name_without_ext == "business_rules":
                        self.validation_rules["business_rules"] = data
                    else:
                        if isinstance(data, dict):
                            self.validation_rules.update(data)
                        else:
                            self.validation_rules[name_without_ext] = data

    def load_workbook(self, file_path):
        """Loads all sheets from the Excel file or a single CSV.
        
        Returns:
            dict of DataFrames for excel, or single DataFrame for csv.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Input file not found at: {file_path}")
        
        ext = os.path.splitext(file_path)[1].lower()
        if ext in ['.xlsx', '.xls']:
            xl = pd.ExcelFile(file_path)
            sheets = {}
            for name in xl.sheet_names:
                # Load all sheets as raw DataFrames (no type conversions yet)
                sheets[name] = pd.read_excel(xl, name, dtype=object)
            return sheets
        elif ext == '.csv':
            # Returns a dict with a single sheet key 'default'
            return {'default': pd.read_csv(file_path, dtype=object)}
        else:
            raise ValueError(f"Unsupported file format: {ext}")

    def prepare_target_data(self, sheets):
        """Extracts the main sheet, standardizes headers, and aligns it.
        
        Returns:
            DataFrame: rename-mapped columns
        """
        target_sheet = self.column_mapping.get("target_sheet")
        if target_sheet not in sheets:
            # Fallback if there is only one sheet loaded (e.g. CSV)
            if len(sheets) == 1:
                target_sheet = list(sheets.keys())[0]
            else:
                raise ValueError(f"Target sheet '{target_sheet}' not found in loaded workbook.")
        
        self.resolved_target_sheet = target_sheet
        raw_df = sheets[target_sheet].copy()
        
        # Apply column mapping
        mappings = self.column_mapping.get("mappings", {})
        
        rename_map = {}
        mapped_targets = set()
        
        # Priority 1: Exact matches from column_mapping.yaml (strip and case-insensitive)
        for raw_col in raw_df.columns:
            raw_col_clean = str(raw_col).strip()
            for mapping_key, standard_col in mappings.items():
                if raw_col_clean.lower() == str(mapping_key).strip().lower():
                    rename_map[raw_col] = standard_col
                    mapped_targets.add(standard_col)
                    break
        
        # Priority 2: Smart synonym matching for unmapped columns
        import re
        synonyms = {
            "transaction_id": ["transaction_id", "transactionid", "id", "txn_id", "txnid", "transaction_no", "txn_no"],
            "transaction_date": ["transaction_date", "transactiondate", "order_date", "orderdate", "date", "sale_date", "saledate", "period"],
            "reporting_period": ["reporting_period", "reportingperiod", "fiscal_year_reported", "fiscal_year", "period", "year", "fy"],
            "store_id": ["store_id", "storeid", "branch_id", "branchid"],
            "store_name": ["store_name", "storename", "store", "city", "location", "branch"],
            "product_id": ["product_id", "productid", "item_id", "itemid", "sku_id", "skuid", "sku"],
            "product_name": ["product_name", "productname", "product", "item", "product_description"],
            "category": ["category", "dept", "department", "group"],
            "sales_channel": ["sales_channel", "channel", "type"],
            "quantity": ["quantity", "qty", "sales_quantity", "count", "units", "units_sold", "unit_sold"],
            "unit_type": ["unit_type", "unittype", "unit", "measure"],
            "unit_price": ["unit_price", "unitprice", "price", "rate", "cost", "avg_selling_price"],
            "revenue": ["revenue", "amount", "sales_amount", "sales", "total", "net_revenue"],
            "promo_flag": ["promo_flag", "promo", "promotion"],
            "stockout_flag": ["stockout_flag", "stockout", "out_of_stock"],
            "holiday_flag": ["holiday_flag", "holiday"]
        }
        
        for raw_col in raw_df.columns:
            if raw_col in rename_map:
                continue
            
            col_str = str(raw_col).strip()
            cleaned_col = re.sub(r'[\s\-_\/]+', '_', col_str).lower().strip('_')
            
            for standard_col, syn_list in synonyms.items():
                if standard_col in mapped_targets:
                    continue
                    
                if cleaned_col in syn_list:
                    rename_map[raw_col] = standard_col
                    mapped_targets.add(standard_col)
                    break
                    
        mapped_df = raw_df.rename(columns=rename_map)
        
        # Save standard to original mapping to preserve exact headers on export
        self.standard_to_original = {rename_map.get(col, col): col for col in raw_df.columns}
        
        # Verify that required columns from validation rules are present after mapping
        required_cols = [col["name"] for col in self.validation_rules.get("schema", {}).get("columns", []) if col.get("required", False)]
        missing_cols = [col for col in required_cols if col not in mapped_df.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns after mapping: {missing_cols}")
            
        return mapped_df
