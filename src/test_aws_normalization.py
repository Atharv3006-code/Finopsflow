
from pathlib import Path
import unittest
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_integration.csv"
METADATA_FILE = BASE_DIR / "outputs" / "aws_source_metadata.csv"

SOURCE_COLUMNS = [
    "bill/BillingPeriodStartDate",
    "bill/BillingPeriodEndDate",
    "lineItem/UsageAccountId",
    "lineItem/LineItemType",
    "lineItem/ProductCode",
    "lineItem/UsageType",
    "lineItem/Operation",
    "lineItem/UsageAmount",
    "lineItem/UnblendedRate",
    "lineItem/UnblendedCost",
    "product/region",
    "product/servicecode",
    "lineItem/ResourceId",
]

OUTPUT_COLUMNS = [
    "BillingAccountId", "SubAccountId", "ProviderName",
    "ServiceName", "ResourceId", "RegionName",
    "ConsumedQuantity", "ConsumedUnit", "BillingCurrency",
    "BilledCost", "ChargePeriodStart", "ChargePeriodEnd",
    "EffectiveCost", "ServiceCategory", "ChargeCategory",
    "BillingAccountName", "SubAccountName", "RegionId"
]


class TestAWSFOCUS10Normalization(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        for path in [SOURCE_FILE, OUTPUT_FILE, METADATA_FILE]:
            if not path.exists():
                raise FileNotFoundError(f"Required file not found: {path}")

        cls.source = pd.read_csv(
            SOURCE_FILE, dtype=str, keep_default_na=False
        )
        cls.output = pd.read_csv(
            OUTPUT_FILE, dtype=str, keep_default_na=False
        )
        cls.metadata = pd.read_csv(
            METADATA_FILE, dtype=str, keep_default_na=False
        )

    def test_source_schema(self):
        self.assertEqual(self.source.columns.tolist(), SOURCE_COLUMNS)

    def test_output_schema(self):
        self.assertEqual(self.output.columns.tolist(), OUTPUT_COLUMNS)

    def test_metadata_schema(self):
        self.assertEqual(self.metadata.columns.tolist(), SOURCE_COLUMNS)

    def test_record_counts_match(self):
        self.assertEqual(len(self.source), len(self.output))
        self.assertEqual(len(self.source), len(self.metadata))

    def test_metadata_preserves_complete_source(self):
        pd.testing.assert_frame_equal(self.metadata, self.source)

    def test_provider_name_mapping(self):
        self.assertTrue(self.output["ProviderName"].eq("AWS").all())

    def test_resource_ids_preserved(self):
        self.assertTrue(
            self.output["ResourceId"].equals(
                self.source["lineItem/ResourceId"]
            )
        )

    def test_region_ids_preserved(self):
        self.assertTrue(
            self.output["RegionId"].equals(
                self.source["product/region"]
            )
        )

    def test_charge_category_mapping(self):
        self.assertTrue(
            self.output["ChargeCategory"].eq("Usage").all()
        )
        self.assertTrue(
            self.source["lineItem/LineItemType"].eq("Usage").all()
        )

    def test_product_code_and_servicecode_preserved(self):
        self.assertTrue(
            self.metadata["lineItem/ProductCode"].equals(
                self.source["lineItem/ProductCode"]
            )
        )
        self.assertTrue(
            self.metadata["product/servicecode"].equals(
                self.source["product/servicecode"]
            )
        )

    def test_unsupported_account_and_service_fields_are_empty(self):
        columns = [
            "BillingAccountId", "SubAccountId",
            "BillingAccountName", "SubAccountName",
            "ServiceName", "ServiceCategory"
        ]
        self.assertTrue((self.output[columns] == "").all().all())

    def test_unsupported_region_and_quantity_fields_are_empty(self):
        columns = [
            "RegionName", "ConsumedQuantity",
            "ConsumedUnit", "BillingCurrency"
        ]
        self.assertTrue((self.output[columns] == "").all().all())

    def test_unsupported_cost_and_period_fields_are_empty(self):
        columns = [
            "BilledCost", "EffectiveCost",
            "ChargePeriodStart", "ChargePeriodEnd"
        ]
        self.assertTrue((self.output[columns] == "").all().all())

    def test_source_has_no_exact_duplicates(self):
        self.assertEqual(self.source.duplicated().sum(), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
