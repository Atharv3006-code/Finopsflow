
from pathlib import Path
import unittest
import duckdb


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_FILE = BASE_DIR / "database" / "finopsflow.duckdb"


class TestAWSNormalization(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        if not DATABASE_FILE.exists():
            raise FileNotFoundError(
                f"Database not found: {DATABASE_FILE}"
            )

        cls.con = duckdb.connect(
            str(DATABASE_FILE),
            read_only=True
        )

        tables = [
            row[0]
            for row in cls.con.execute("SHOW TABLES").fetchall()
        ]

        if "aws_billing" not in tables:
            raise ValueError("aws_billing table not found")

        if "aws_focus_staging" not in tables:
            raise ValueError("aws_focus_staging table not found")

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_source_and_normalized_record_count(self):
        source_count = self.con.execute(
            "SELECT COUNT(*) FROM aws_billing"
        ).fetchone()[0]

        normalized_count = self.con.execute(
            "SELECT COUNT(*) FROM aws_focus_staging"
        ).fetchone()[0]

        self.assertEqual(source_count, normalized_count)

    def test_required_columns_exist(self):
        required_columns = {
            "BillingPeriodStart",
            "BillingPeriodEnd",
            "ChargeCategory",
            "ServiceName",
            "RegionId",
            "ResourceId",
            "ConsumedQuantity",
            "BilledCost",
            "EffectiveCost"
        }

        actual_columns = {
            row[0]
            for row in self.con.execute(
                "DESCRIBE aws_focus_staging"
            ).fetchall()
        }

        missing_columns = required_columns - actual_columns

        self.assertFalse(
            missing_columns,
            f"Missing columns: {missing_columns}"
        )

    def test_required_columns_have_no_nulls(self):
        columns = [
            "BillingPeriodStart",
            "BillingPeriodEnd",
            "ChargeCategory",
            "ServiceName",
            "RegionId",
            "ResourceId",
            "ConsumedQuantity",
            "BilledCost",
            "EffectiveCost"
        ]

        for column in columns:
            null_count = self.con.execute(
                f'''
                SELECT COUNT(*)
                FROM aws_focus_staging
                WHERE "{column}" IS NULL
                '''
            ).fetchone()[0]

            self.assertEqual(
                null_count,
                0,
                f"{column} contains {null_count} NULL values"
            )

    def test_no_duplicate_records(self):
        total_count = self.con.execute(
            "SELECT COUNT(*) FROM aws_focus_staging"
        ).fetchone()[0]

        distinct_count = self.con.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT DISTINCT *
                FROM aws_focus_staging
            )
        """).fetchone()[0]

        self.assertEqual(total_count, distinct_count)

    def test_cost_values_are_valid(self):
        invalid_count = self.con.execute("""
            SELECT COUNT(*)
            FROM aws_focus_staging
            WHERE BilledCost < 0
               OR EffectiveCost < 0
               OR BilledCost IS NULL
               OR EffectiveCost IS NULL
        """).fetchone()[0]

        self.assertEqual(invalid_count, 0)

    def test_quantity_values_are_valid(self):
        invalid_count = self.con.execute("""
            SELECT COUNT(*)
            FROM aws_focus_staging
            WHERE ConsumedQuantity < 0
               OR ConsumedQuantity IS NULL
        """).fetchone()[0]

        self.assertEqual(invalid_count, 0)

    def test_source_and_normalized_cost_match(self):
        source_cost = self.con.execute("""
            SELECT ROUND(SUM("lineItem/UnblendedCost"), 6)
            FROM aws_billing
        """).fetchone()[0]

        normalized_cost = self.con.execute("""
            SELECT ROUND(SUM(BilledCost), 6)
            FROM aws_focus_staging
        """).fetchone()[0]

        self.assertEqual(source_cost, normalized_cost)

    def test_billing_period_dates_are_valid(self):
        invalid_count = self.con.execute("""
            SELECT COUNT(*)
            FROM aws_focus_staging
            WHERE BillingPeriodStart IS NULL
               OR BillingPeriodEnd IS NULL
               OR BillingPeriodEnd <= BillingPeriodStart
        """).fetchone()[0]

        self.assertEqual(invalid_count, 0)

    def test_charge_category_matches_source(self):
        mismatch_count = self.con.execute("""
            SELECT COUNT(*)
            FROM aws_billing AS source
            JOIN aws_focus_staging AS normalized
              ON source."lineItem/ResourceId" = normalized.ResourceId
            WHERE source."lineItem/LineItemType" = 'Usage'
              AND normalized.ChargeCategory != 'Usage'
        """).fetchone()[0]

        self.assertEqual(mismatch_count, 0)
if __name__ == "__main__":
    unittest.main(verbosity=2)
