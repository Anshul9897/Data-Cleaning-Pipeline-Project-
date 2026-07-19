import pytest
import pandas as pd
from pipeline.audit_logger import AuditLogger
from pipeline.cleaners.date_cleaner import DateCleaner
from pipeline.cleaners.boolean_cleaner import BooleanCleaner
from pipeline.cleaners.numeric_cleaner import NumericCleaner
from pipeline.validators.duplicate_validator import DuplicateValidator
from pipeline.validators.business_rule_validator import BusinessRuleValidator

@pytest.fixture
def logger():
    return AuditLogger()

def test_date_cleaner(logger):
    config = {
        "date_formatting": {
            "target_columns": ["date_col"],
            "output_format": "%Y-%m-%d"
        }
    }
    cleaner = DateCleaner(config, logger)
    
    # Create test dataframe
    df = pd.DataFrame({
        "date_col": ["17-DEC-24", "10/06/2023", "2023-07-19", "05/18/2024"]
    })
    
    cleaned = cleaner.clean(df)
    
    assert cleaned.at[0, "date_col"] == "2024-12-17"
    assert cleaned.at[1, "date_col"] == "2023-06-10"
    assert cleaned.at[2, "date_col"] == "2023-07-19"
    assert cleaned.at[3, "date_col"] == "2024-05-18"
    assert len(logger.get_logs()) == 3

def test_boolean_cleaner(logger):
    config = {
        "target_columns": ["promo"],
        "true_values": ["yes", "y", "true", "1"],
        "false_values": ["no", "n", "false", "0"],
        "output_true": "Yes",
        "output_false": "No"
    }
    cleaner = BooleanCleaner(config, logger)
    
    df = pd.DataFrame({
        "promo": ["yes", "N", "1", "FALSE", "y", "no"]
    })
    
    cleaned = cleaner.clean(df)
    
    assert cleaned.at[0, "promo"] == "Yes"
    assert cleaned.at[1, "promo"] == "No"
    assert cleaned.at[2, "promo"] == "Yes"
    assert cleaned.at[3, "promo"] == "No"
    assert cleaned.at[4, "promo"] == "Yes"
    assert cleaned.at[5, "promo"] == "No"

def test_numeric_cleaner(logger):
    config = {
        "currency_stripping": {
            "target_columns": ["price"],
            "chars_to_remove": ["£", "$", " ", ","]
        },
        "string_numbers": {
            "target_columns": ["qty"],
            "word_to_num": {"ten": 10, "five": 5}
        },
        "types": {
            "qty": "integer",
            "price": "float"
        }
    }
    cleaner = NumericCleaner(config, logger)
    
    df = pd.DataFrame({
        "qty": ["ten", 5, "12"],
        "price": ["£41.26", " 10.50 ", 2.99]
    })
    
    cleaned = cleaner.clean(df)
    
    assert cleaned.at[0, "qty"] == 10
    assert cleaned.at[1, "qty"] == 5
    assert cleaned.at[2, "qty"] == 12
    assert cleaned.at[0, "price"] == 41.26
    assert cleaned.at[1, "price"] == 10.50
    assert cleaned.at[2, "price"] == 2.99

def test_duplicate_validator(logger):
    config = {
        "unique_keys": ["txn_id"]
    }
    validator = DuplicateValidator(config, logger)
    
    df = pd.DataFrame({
        "txn_id": ["TXN-001", "TXN-002", "TXN-001"],
        "val": [10, 20, 10] # Row 0 and Row 2 are complete duplicates
    })
    
    cleaned = validator.validate(df)
    assert len(cleaned) == 2 # Dropped exact complete duplicate
    assert cleaned.at[0, "txn_id"] == "TXN-001"
    assert cleaned.at[1, "txn_id"] == "TXN-002"

def test_business_rule_validator(logger):
    config = {
        "mathematical_formulas": [
            {
                "formula_name": "Revenue Validation",
                "target_column": "revenue",
                "expression": "quantity * unit_price",
                "precision": 2,
                "on_mismatch": "recalculate"
            }
        ]
    }
    validator = BusinessRuleValidator(config, logger)
    
    df = pd.DataFrame({
        "quantity": [10, 5, 2],
        "unit_price": [1.50, 2.00, 10.00],
        "revenue": [15.00, 9.99, 20.00] # Row 1 has mismatch (5*2 = 10, target is 9.99)
    })
    
    cleaned = validator.validate(df)
    
    assert cleaned.at[0, "revenue"] == 15.00
    assert cleaned.at[1, "revenue"] == 10.00 # Recalculated
    assert cleaned.at[2, "revenue"] == 20.00
    assert len(logger.get_logs()) == 1 # logged mismatch correction

def test_regex_validator(logger):
    from pipeline.validators.regex_validator import RegexValidator
    config = {
        "regex_validation": {
            "txn_id": {
                "pattern": "^TXN-\\d{5}$",
                "severity": "High",
                "message": "Invalid transaction ID format"
            }
        }
    }
    validator = RegexValidator(config, logger)
    df = pd.DataFrame({
        "txn_id": ["TXN-00100", "TXN-abc", "TXN-123"]
    })
    
    cleaned = validator.validate(df)
    # TXN-abc and TXN-123 fail format, producing logs
    assert len(logger.get_logs()) == 2
    assert logger.get_logs()[0]["Column"] == "txn_id"
    assert logger.get_logs()[0]["Issue Type"] == "Regex Format Mismatch"

def test_reference_validator(logger):
    from pipeline.validators.reference_validator import ReferenceValidator
    config = {
        "cross_sheet_references": [
            {
                "reference_sheet": "Product_Master",
                "reference_key": "Product_ID",
                "local_key": "product_id",
                "alignments": [
                    {"local_field": "product_name", "reference_field": "Product_Name"}
                ],
                "enrichments": [
                    {"local_field": "brand", "reference_field": "Brand"}
                ]
            }
        ]
    }
    validator = ReferenceValidator(config, logger)
    
    reference_sheets = {
        "Product_Master": pd.DataFrame({
            "Product_ID": ["PRD-001", "PRD-002"],
            "Product_Name": ["Milk 1L", "Greek Yogurt"],
            "Brand": ["FreshDairies", "GreekBrand"]
        })
    }
    
    df = pd.DataFrame({
        "product_id": ["PRD-001", None, "PRD-999"],
        "product_name": ["Milk 2L", "Greek Yogurt", "Unknown Item"]
    })
    
    cleaned = validator.validate(df, reference_sheets)
    
    # Assert Row 0 alignments
    assert cleaned.at[0, "product_name"] == "Milk 1L"
    assert cleaned.at[0, "brand"] == "FreshDairies"
    
    # Assert Row 1 key recovery
    assert cleaned.at[1, "product_id"] == "PRD-002"
    assert cleaned.at[1, "brand"] == "GreekBrand"
    
    # Assert Row 2 unresolved reference
    assert pd.isna(cleaned.at[2, "product_id"])
    assert pd.isna(cleaned.at[2, "product_name"])

