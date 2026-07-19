from pipeline.validators.duplicate_validator import DuplicateValidator
from pipeline.validators.regex_validator import RegexValidator
from pipeline.validators.reference_validator import ReferenceValidator
from pipeline.validators.numeric_validator import NumericValidator
from pipeline.validators.business_rule_validator import BusinessRuleValidator
from pipeline.validators.category_validator import CategoryValidator

class ValidationEngine:
    def __init__(self, loader, audit_logger):
        """Initializes validation engines using config definitions.
        
        Args:
            loader: The DatasetLoader instance.
            audit_logger: The shared AuditLogger instance.
        """
        self.loader = loader
        self.logger = audit_logger
        
        # Instantiate sub-validators
        self.duplicate_validator = DuplicateValidator(self.loader.validation_rules, self.logger)
        self.regex_validator = RegexValidator(self.loader.validation_rules, self.logger)
        self.reference_validator = ReferenceValidator(self.loader.validation_rules, self.logger)
        self.numeric_validator = NumericValidator(self.loader.validation_rules, self.logger)
        self.business_rule_validator = BusinessRuleValidator(self.loader.validation_rules, self.logger)
        self.category_validator = CategoryValidator(self.loader.validation_rules, self.logger)

    def validate(self, df, reference_sheets=None):
        """Runs the validation chain sequentially on the clean DataFrame."""
        validated_df = df.copy()
        
        # 1. Deduplicate records and key elements
        validated_df = self.duplicate_validator.validate(validated_df)
        
        # 2. Run generic regex format validators
        validated_df = self.regex_validator.validate(validated_df)
        
        # 3. Validate categorical allowed values
        validated_df = self.category_validator.validate(validated_df)
        
        # 4. Check for key integrity and perform joins/alignments/enrichments
        validated_df = self.reference_validator.validate(validated_df, reference_sheets)
        
        # 5. Assert numeric floor/ceil boundaries
        validated_df = self.numeric_validator.validate(validated_df)
        
        # 6. Assess formula matches and custom business rule assertions
        validated_df = self.business_rule_validator.validate(validated_df)
        
        return validated_df
