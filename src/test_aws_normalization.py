
from pathlib import Path
import unittest
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock_10000_backup.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_10k_candidate.csv"


class TestAWSFOCUS10Normalization(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not SOURCE_FILE.exists():
            raise FileNotFoundError(f"Source file not found: {SOURCE_FILE}")

        if not OUTPUT_FILE.exists():
            raise FileNotFoundError(f"Output file not found: {OUTPUT_FILE}")

        cls.source = pd.read_csv(SOURCE_FILE)
        cls.output = pd.read_csv(OUTPUT_FILE)

    def test_record_counts_match(self):
        self.assertEqual(len(self.source), 10000)
        self.assertEqual(len(self.output), 10000)

    def test_billing_period_start_preserved(self):
        expected = pd.to_datetime(
            self.source["bill/BillingPeriodStartDate"]
        )
        actual = pd.to_datetime(self.output["BillingPeriodStart"])
        self.assertTrue(expected.equals(actual))

    def test_billing_period_end_preserved(self):
        expected = pd.to_datetime(
            self.source["bill/BillingPeriodEndDate"]
        )
        actual = pd.to_datetime(self.output["BillingPeriodEnd"])
        self.assertTrue(expected.equals(actual))

    def test_billing_period_dates_are_valid(self):
        start = pd.to_datetime(self.output["BillingPeriodStart"])
        end = pd.to_datetime(self.output["BillingPeriodEnd"])

        self.assertTrue(start.notna().all())
        self.assertTrue(end.notna().all())
        self.assertTrue((end > start).all())

    def test_charge_category_mapping(self):
        self.assertTrue(
            self.output["ChargeCategory"].eq("Usage").all()
        )

    def test_region_preserved(self):
        self.assertTrue(
            self.output["RegionId"].equals(
                self.source["product/region"]
            )
        )

    def test_resource_ids_preserved(self):
        self.assertTrue(
            self.output["ResourceId"].equals(
                self.source["lineItem/ResourceId"]
            )
        )

    def test_aws_costs_preserved(self):
        self.assertTrue(
            self.output["AwsUnblendedCost"].equals(
                self.source["lineItem/UnblendedCost"]
            )
        )

    def test_aws_accounts_preserved(self):
        self.assertTrue(
            self.output["AwsUsageAccountId"].astype(str).equals(
                self.source["lineItem/UsageAccountId"].astype(str)
            )
        )

    def test_mapped_fields_have_no_nulls(self):
        columns = [
            "BillingPeriodStart",
            "BillingPeriodEnd",
            "ChargeCategory",
            "RegionId",
            "ResourceId"
        ]

        self.assertTrue(
            self.output[columns].notna().all().all()
        )

    def test_source_has_no_exact_duplicates(self):
        self.assertEqual(self.source.duplicated().sum(), 0)

    def test_output_has_no_exact_duplicates(self):
        self.assertEqual(self.output.duplicated().sum(), 0)

    def test_billed_cost_not_fabricated(self):
        self.assertNotIn("BilledCost", self.output.columns)

    def test_effective_cost_not_fabricated(self):
        self.assertNotIn("EffectiveCost", self.output.columns)


if __name__ == "__main__":
    unittest.main(verbosity=2)
