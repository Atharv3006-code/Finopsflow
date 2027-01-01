"""Unit tests for the evidence-aware FinOpsFlow EffectiveCost model."""
import unittest
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from effective_cost_model import calculate_effective_cost, validate_output


class EffectiveCostModelTests(unittest.TestCase):
    def source(self):
        return pd.DataFrame([
            {
                "ProviderName": "AWS", "SourceRowNumber": 1,
                "BilledCost": 100.0, "SourceCost": 100.0,
                "SourceCostType": "UnblendedCost", "BillingCurrency": "USD",
                "ChargeCategory": "Usage",
            },
            {
                "ProviderName": "Microsoft", "SourceRowNumber": 1,
                "BilledCost": 50.0, "SourceCost": 50.0,
                "SourceCostType": "BilledCost", "BillingCurrency": "USD",
                "ChargeCategory": pd.NA,
            },
        ])

    def test_no_inputs_keeps_estimates_and_labels_them_unverified(self):
        result = calculate_effective_cost(self.source(), pd.DataFrame())
        self.assertTrue(validate_output(result, expected_rows=2))
        self.assertEqual(result.loc[0, "EffectiveCost"], 100.0)
        self.assertEqual(result.loc[0, "EffectiveCostMethod"], "SOURCE_COST_ESTIMATE")
        self.assertEqual(result.loc[0, "EvidenceStatus"], "NOT_VERIFIED_NO_ADJUSTMENT_EVIDENCE")
        self.assertEqual(result.loc[1, "EvidenceStatus"], "SOURCE_CHARGE_CATEGORY_UNAVAILABLE")
        self.assertTrue(result["EffectiveCostBasis"].eq("UNVERIFIED_SOURCE_COST_ESTIMATE").all())

    def test_usage_rule_adds_reduced_rate_and_amortized_commitment_cost(self):
        inputs = pd.DataFrame([{
            "ProviderName": "AWS", "SourceRowNumber": 1,
            "EffectiveCostRule": "USAGE", "EvidenceChargeCategory": "Usage",
            "ReducedRateCost": 80.0, "AmortizedCommitmentCost": 10.0,
            "AllocatedEffectiveCost": pd.NA, "EvidenceReference": "test-fixture",
        }])
        result = calculate_effective_cost(self.source(), inputs)
        self.assertEqual(result.loc[0, "EffectiveCost"], 90.0)
        self.assertEqual(result.loc[0, "EffectiveCostMethod"], "USAGE")
        self.assertEqual(result.loc[0, "EvidenceStatus"], "EXPLICIT_INPUT_APPLIED")
        self.assertEqual(result.loc[0, "EvidenceReference"], "test-fixture")
        self.assertEqual(result.loc[0, "EffectiveCostBasis"], "EVIDENCE_REFERENCED_INPUT")
        self.assertTrue(validate_output(result, expected_rows=2))

    def test_future_commitment_purchase_is_zero(self):
        inputs = pd.DataFrame([{
            "ProviderName": "Microsoft", "SourceRowNumber": 1,
            "EffectiveCostRule": "FUTURE_COMMITMENT_PURCHASE",
            "EvidenceChargeCategory": "Purchase",
            "ReducedRateCost": pd.NA, "AmortizedCommitmentCost": pd.NA,
            "AllocatedEffectiveCost": pd.NA, "EvidenceReference": "test-fixture",
        }])
        result = calculate_effective_cost(self.source(), inputs)
        self.assertEqual(result.loc[1, "EffectiveCost"], 0.0)

    def test_unrelated_credit_or_adjustment_keeps_billed_cost(self):
        source = self.source()
        source.loc[0, "ChargeCategory"] = "Credit"
        inputs = pd.DataFrame([{
            "ProviderName": "AWS", "SourceRowNumber": 1,
            "EffectiveCostRule": "UNRELATED_CREDIT_OR_ADJUSTMENT",
            "EvidenceChargeCategory": "Credit",
            "ReducedRateCost": pd.NA, "AmortizedCommitmentCost": pd.NA,
            "AllocatedEffectiveCost": pd.NA, "EvidenceReference": "test-fixture",
        }])
        result = calculate_effective_cost(source, inputs)
        self.assertEqual(result.loc[0, "EffectiveCost"], 100.0)

    def test_dependent_tax_uses_explicit_allocation(self):
        source = self.source()
        source.loc[0, "ChargeCategory"] = "Tax"
        inputs = pd.DataFrame([{
            "ProviderName": "AWS", "SourceRowNumber": 1,
            "EffectiveCostRule": "DEPENDENT_TAX", "EvidenceChargeCategory": "Tax",
            "ReducedRateCost": pd.NA, "AmortizedCommitmentCost": pd.NA,
            "AllocatedEffectiveCost": 7.5, "EvidenceReference": "test-fixture",
        }])
        result = calculate_effective_cost(source, inputs)
        self.assertEqual(result.loc[0, "EffectiveCost"], 7.5)

    def test_rejects_missing_evidence_reference(self):
        inputs = pd.DataFrame([{
            "ProviderName": "AWS", "SourceRowNumber": 1,
            "EffectiveCostRule": "USAGE", "EvidenceChargeCategory": "Usage",
            "ReducedRateCost": 80.0, "AmortizedCommitmentCost": 10.0,
            "AllocatedEffectiveCost": pd.NA, "EvidenceReference": " ",
        }])
        with self.assertRaisesRegex(ValueError, "EvidenceReference is compulsory"):
            calculate_effective_cost(self.source(), inputs)

    def test_rejects_category_rule_mismatch(self):
        inputs = pd.DataFrame([{
            "ProviderName": "AWS", "SourceRowNumber": 1,
            "EffectiveCostRule": "USAGE", "EvidenceChargeCategory": "Credit",
            "ReducedRateCost": 80.0, "AmortizedCommitmentCost": 10.0,
            "AllocatedEffectiveCost": pd.NA, "EvidenceReference": "test-fixture",
        }])
        with self.assertRaisesRegex(ValueError, "does not support evidence category"):
            calculate_effective_cost(self.source(), inputs)

    def test_rejects_duplicate_input_keys(self):
        row = {
            "ProviderName": "AWS", "SourceRowNumber": 1,
            "EffectiveCostRule": "USAGE", "EvidenceChargeCategory": "Usage",
            "ReducedRateCost": 80.0, "AmortizedCommitmentCost": 10.0,
            "AllocatedEffectiveCost": pd.NA, "EvidenceReference": "test-fixture",
        }
        inputs = pd.DataFrame([row, row])
        with self.assertRaisesRegex(ValueError, "Duplicate model input keys"):
            calculate_effective_cost(self.source(), inputs)

    def test_rejects_non_finite_output(self):
        result = calculate_effective_cost(self.source(), pd.DataFrame())
        result.loc[0, "EffectiveCost"] = float("inf")
        with self.assertRaisesRegex(ValueError, "non-finite"):
            validate_output(result, expected_rows=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
