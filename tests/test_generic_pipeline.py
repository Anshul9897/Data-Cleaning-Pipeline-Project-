import pytest
import pandas as pd
import numpy as np
import os
from pipeline.loader import DatasetLoader
from pipeline.cleaning_engine import CleaningEngine
from pipeline.validation_engine import ValidationEngine
from pipeline.audit_logger import AuditLogger

def test_uncleaned_sample_pipeline():
    logger = AuditLogger()
    config_path = os.path.join("config", "profiles", "uncleaned_sample")
    loader = DatasetLoader(config_path)
    clean_engine = CleaningEngine(loader, logger)
    val_engine = ValidationEngine(loader, logger)
    
    # Create a raw mock DataFrame representing the uploaded sheet
    raw_df = pd.DataFrame({
        "Period": ["2025-12-31", "2025-12-31", "2025-12-31", "invalid-date", "2025-12-31"],
        "Year": [2025, 2025, 2024, 2025, 2025], # Row 2 has Year mismatch (2024 vs 2025-12-31)
        "Month": ["December", "Febuary", "Dec", "Dec", "Dec"], # Row 1 has misspelled Febuary
        "Region": ["north", "south", "East", "West", "north"], # case normalization
        "Channel": ["online", "Retial", "Retail", "online", "online"], # Row 1 has misspelled Retial
        "Customer_Segment": ["Student", "SMEs", "SMEs", "Student", "Student"], # Row 1 has SMEs
        "SKU_ID": ["sku-001", "sku-002", "sku-003", "sku-004", "sku-001"], # SKU-001 is duplicate (warning-only check)
        "Units_Sold": [10, -5, 20, 0, 12], # Row 1 has negative value -5 (should be converted to 5)
        "Avg_Selling_Price": [15.0, 10.0, 5.0, 1.0, 15.0],
        "Discount_%": [10.0, 0.10, 0.0, 0.0, 10.0], # Row 1 has fraction representation (0.10 -> 10%)
        "Gross_Revenue": [150.0, 50.0, 100.0, 0.0, 180.0],
        "Net_Revenue": [135.0, 45.0, 100.0, 0.0, 135.0],
        "Unit_Cost": [8.0, 6.0, 3.0, 0.5, 8.0],
        "Total_Cost": [80.0, 30.0, 60.0, 0.0, 80.0],
        "Gross_Margin": [55.0, 15.0, 40.0, 0.0, 55.0],
        "Gross_Margin_%": [40.74, 33.33, 40.0, 0.0, 40.74],
        "Marketing_Spend": [100.0, None, 50.0, 10.0, 100.0], # Row 1 missing marketing spend -> should fill with 0
        "Promo_Flag": ["Yes", "No", "No", "Yes", "Yes"]
    })
    
    # Run the loaders standard preparation (1-to-1 map since names match)
    prepared_df = loader.prepare_target_data({"Sheet1": raw_df})
    
    # Run cleaning engine
    cleaned_df = clean_engine.clean(prepared_df)
    
    # Run validation engine
    validated_df = val_engine.validate(cleaned_df)
    
    # 1. Check casing standardization
    assert validated_df.at[0, "Region"] == "North"
    assert validated_df.at[1, "Region"] == "South"
    assert validated_df.at[0, "SKU_ID"] == "SKU-001"
    
    # 2. Check month name standardization (short format output is configured)
    assert validated_df.at[0, "Month"] == "Dec"
    assert validated_df.at[1, "Month"] == "Feb"
    
    # 3. Check spelling corrections in categories
    assert validated_df.at[1, "Channel"] == "Retail"
    assert validated_df.at[1, "Customer_Segment"] == "SME"
    
    # 4. Check negative number conversion to absolute
    assert validated_df.at[1, "Units_Sold"] == 5.0
    
    # 5. Check percentage representation normalization (Discount_% = 0.10 should scale to 10%)
    assert validated_df.at[1, "Discount_%"] == 10.0
    
    # 6. Check Marketing_Spend missing value replacement (None -> 0.0)
    assert validated_df.at[1, "Marketing_Spend"] == 0.0
    
    # 5. Check duplicate warning logs
    logs = logger.get_logs()
    
    # Check if duplicate SKU warning is logged
    sku_dup_logs = [log for log in logs if log["Issue Type"] == "Duplicate Value Warning"]
    assert len(sku_dup_logs) > 0
    
    # Check if Period Year mismatch is logged (Row 2: 2024 vs 2025-12-31)
    year_mismatch_logs = [log for log in logs if "Year does not match Period" in log["Correction Rule"]]
    assert len(year_mismatch_logs) > 0
