
from pathlib import Path
import unittest
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_integration.csv"
METADATA_FILE = BASE_DIR / "outputs" / "aws_source_metadata.csv"

EXPECTED_RECORDS = 10_000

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
    "ProviderName",
    "ChargeCategory",
    "BillingAccountId",
    "SubAccountId",
    "ServiceName",
    "ResourceId",
    "RegionName",
    "ConsumedQuantity",
    "ConsumedUnit",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "BillingCurrency",
    "BilledCost",
    "EffectiveCost",
    "SourceCost",
    "SourceCostType",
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

    def test_expected_source_record_count(self):
        self.assertEqual(len(self.source), EXPECTED_RECORDS)

    def test_output_and_metadata_record_counts(self):
        self.assertEqual(len(self.output), EXPECTED_RECORDS)
        self.assertEqual(len(self.metadata), EXPECTED_RECORDS)

    def test_metadata_preserves_complete_source(self):
        pd.testing.assert_frame_equal(self.metadata, self.source)

    def test_provider_name_mapping(self):
        self.assertTrue(self.output["ProviderName"].eq("AWS").all())

    def test_charge_category_mapping(self):
        self.assertTrue(self.output["ChargeCategory"].eq("Usage").all())
        self.assertTrue(self.source["lineItem/LineItemType"].eq("Usage").all())

    def test_subaccount_mapping(self):
        self.assertTrue(
            self.output["SubAccountId"].equals(
                self.source["lineItem/UsageAccountId"]
            )
        )

    def test_service_name_mapping(self):
        self.assertTrue(
            self.output["ServiceName"].equals(
                self.source["product/servicecode"]
            )
        )

    def test_resource_id_mapping(self):
        self.assertTrue(
            self.output["ResourceId"].equals(
                self.source["lineItem/ResourceId"]
            )
        )

    def test_region_name_mapping(self):
        self.assertTrue(
            self.output["RegionName"].equals(
                self.source["product/region"]
            )
        )

    def test_consumed_quantity_mapping(self):
        actual = pd.to_numeric(self.output["ConsumedQuantity"])
        expected = pd.to_numeric(self.source["lineItem/UsageAmount"])
        self.assertTrue(actual.equals(expected))

    def test_billing_period_mapping(self):
        self.assertTrue(
            self.output["BillingPeriodStart"].equals(
                self.source["bill/BillingPeriodStartDate"]
            )
        )
        self.assertTrue(
            self.output["BillingPeriodEnd"].equals(
                self.source["bill/BillingPeriodEndDate"]
            )
        )

    def test_source_cost_preserved(self):
        actual = pd.to_numeric(self.output["SourceCost"])
        expected = pd.to_numeric(self.source["lineItem/UnblendedCost"])
        self.assertTrue(actual.equals(expected))

    def test_source_cost_type(self):
        self.assertTrue(
            self.output["SourceCostType"].eq("UnblendedCost").all()
        )

    def test_product_code_retained_in_metadata(self):
        self.assertTrue(
            self.metadata["lineItem/ProductCode"].equals(
                self.source["lineItem/ProductCode"]
            )
        )

    def test_unsupported_fields_are_empty(self):
        columns = [
            "BillingAccountId",
            "ConsumedUnit",
            "ChargePeriodStart",
            "ChargePeriodEnd",
            "BillingCurrency",
            "BilledCost",
            "EffectiveCost",
        ]
        self.assertTrue((self.output[columns] == "").all().all())

    def test_source_has_no_duplicates(self):
        self.assertFalse(self.source.duplicated().any())


if __name__ == "__main__":
    unittest.main(verbosity=2)
