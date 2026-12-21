"""
generate_azure_mock_data.py
===========================
FinOpsFlow - Azure Billing Mock Dataset Generator

*** SYNTHETIC MOCK DATA ***
Every value produced by this script is randomly generated. It is NOT actual
Azure customer billing data, and the IDs, account numbers and costs do not
refer to any real organisation, subscription or resource.

What it does
------------
Generates exactly 1,000,000 rows of Azure-style billing records and saves them to:
    data/raw/azure_billing_1m.csv

Run from the project root (the Finopsflow/ folder):
    python src/generate_azure_mock_data.py

The random seed is fixed (SEED = 42), so every run produces the same dataset.
"""

import time
import uuid
from pathlib import Path

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------------
# Settings
# ----------------------------------------------------------------------------
SEED = 42                      # fixed seed -> reproducible dataset
N_ROWS = 1_000_000             # exactly one million rows
N_BILLING_ACCOUNTS = 5         # top-level (mock) billing accounts
N_SUBACCOUNTS = 40             # mock subscriptions (8 per billing account)
N_RESOURCES_PER_SERVICE = 5000 # distinct resource numbers per service
START_DATE = "2025-01-01"      # charge periods cover calendar year 2025
N_DAYS = 365

OUTPUT_CSV = Path("data/raw/azure_billing_1m.csv")

# Azure regions used in the dataset
REGIONS = [
    "eastus", "eastus2", "westus2", "centralus", "northeurope",
    "westeurope", "uksouth", "southeastasia", "centralindia", "australiaeast",
]

# Service catalogue.
# Each entry: name, share of rows, usage unit, resource provider path,
# resource-name prefix, (min usage, max usage) per daily record,
# (base price per unit in USD).
SERVICES = [
    ("Virtual Machines",          0.25, "Hours",        "Microsoft.Compute/virtualMachines",          "vm",     (1, 24),     0.20),
    ("Azure SQL Database",        0.14, "Hours",        "Microsoft.Sql/servers/databases",            "sqldb",  (1, 24),     0.35),
    ("Blob Storage",              0.16, "GB",           "Microsoft.Storage/storageAccounts",          "stblob", (1, 20000),  0.0006),
    ("Azure Kubernetes Service",  0.10, "Hours",        "Microsoft.ContainerService/managedClusters", "aks",    (1, 240),    0.12),
    ("Azure Functions",           0.08, "1M Executions", "Microsoft.Web/sites",                       "func",   (0.01, 100), 0.20),
    ("App Service",               0.12, "Hours",        "Microsoft.Web/serverfarms",                  "app",    (1, 24),     0.10),
    ("Azure Cosmos DB",           0.07, "100 RU/s Hours", "Microsoft.DocumentDB/databaseAccounts",    "cosmos", (1, 2400),   0.008),
    ("Bandwidth",                 0.08, "GB",           "Microsoft.Network/publicIPAddresses",        "pip",    (0.01, 500), 0.087),
]


def main() -> None:
    start = time.perf_counter()
    rng = np.random.default_rng(SEED)          # all randomness comes from this generator

    # ------------------------------------------------------------------
    # 1. Mock account hierarchy (billing account -> sub account)
    # ------------------------------------------------------------------
    billing_accounts = [f"MOCK-BA-{i:04d}" for i in range(1, N_BILLING_ACCOUNTS + 1)]
    # Deterministic GUID-style subscription IDs (built from the seeded generator)
    sub_ids = [str(uuid.UUID(int=int(rng.integers(0, 2**63)) << 64 | int(rng.integers(0, 2**63))))
               for _ in range(N_SUBACCOUNTS)]
    subs_per_account = N_SUBACCOUNTS // N_BILLING_ACCOUNTS

    # ------------------------------------------------------------------
    # 2. Pick a service, sub account and resource number for every row
    # ------------------------------------------------------------------
    shares = np.array([s[1] for s in SERVICES])
    svc_idx = rng.choice(len(SERVICES), size=N_ROWS, p=shares / shares.sum())
    sub_idx = rng.integers(0, N_SUBACCOUNTS, size=N_ROWS)
    res_no = rng.integers(1, N_RESOURCES_PER_SERVICE + 1, size=N_ROWS)

    # A resource always lives in the same region (derived from its numbers)
    region_idx = (sub_idx * 31 + res_no * 17 + svc_idx * 5) % len(REGIONS)

    # ------------------------------------------------------------------
    # 3. Usage quantity and billed cost (always positive)
    # ------------------------------------------------------------------
    usage = np.zeros(N_ROWS)
    price = np.zeros(N_ROWS)
    for i, (_, _, _, _, _, (lo, hi), base_price) in enumerate(SERVICES):
        mask = svc_idx == i
        n = int(mask.sum())
        # log-normal gives many small values and a few large ones (like real usage)
        raw = rng.lognormal(mean=0.0, sigma=1.0, size=n)
        fraction = raw / (raw + 3.0)                # maps (0, inf) into (0, 1), skewed towards small values
        usage[mask] = lo + fraction * (hi - lo)     # stays inside [lo, hi] without clipping
        price[mask] = base_price * rng.uniform(0.6, 1.6, size=n)  # SKU / tier variation

    usage = np.round(np.maximum(usage, 0.0001), 4)
    cost = np.round(np.maximum(usage * price * rng.uniform(0.9, 1.1, size=N_ROWS), 0.0001), 4)

    # ------------------------------------------------------------------
    # 4. Daily charge periods: [start, start + 1 day)
    # ------------------------------------------------------------------
    day_no = rng.integers(0, N_DAYS, size=N_ROWS)
    period_start = pd.Timestamp(START_DATE) + pd.to_timedelta(day_no, unit="D")
    period_end = period_start + pd.Timedelta(days=1)

    # ------------------------------------------------------------------
    # 5. Text columns
    # ------------------------------------------------------------------
    service_names = np.array([s[0] for s in SERVICES])
    units = np.array([s[2] for s in SERVICES])
    providers = [s[3] for s in SERVICES]
    prefixes = [s[4] for s in SERVICES]

    resource_ids = [
        f"/subscriptions/{sub_ids[s]}/resourceGroups/rg-mock-{(r % 25) + 1:02d}"
        f"/providers/{providers[v]}/{prefixes[v]}-mock-{r:05d}"
        for s, v, r in zip(sub_idx.tolist(), svc_idx.tolist(), res_no.tolist())
    ]

    df = pd.DataFrame({
        "BillingAccountId": np.array(billing_accounts)[sub_idx // subs_per_account],
        "SubAccountId": np.array(sub_ids)[sub_idx],
        "ProviderName": "Microsoft",
        "ServiceName": service_names[svc_idx],
        "ResourceId": resource_ids,
        "Region": np.array(REGIONS)[region_idx],
        "UsageQuantity": usage,
        "UsageUnit": units[svc_idx],
        "BillingCurrency": "USD",
        "BilledCost": cost,
        "ChargePeriodStart": period_start,
        "ChargePeriodEnd": period_end,
    })

    # ------------------------------------------------------------------
    # 6. Sanity checks, then save
    # ------------------------------------------------------------------
    assert len(df) == N_ROWS
    assert df.isna().sum().sum() == 0
    assert (df["UsageQuantity"] > 0).all() and (df["BilledCost"] > 0).all()

    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_CSV, index=False, date_format="%Y-%m-%d %H:%M:%S")

    size_mb = OUTPUT_CSV.stat().st_size / (1024 * 1024)
    print("SYNTHETIC MOCK DATA - not real Azure customer billing data")
    print(f"Rows written : {len(df):,}")
    print(f"Output file  : {OUTPUT_CSV}  ({size_mb:.2f} MB)")
    print(f"Elapsed time : {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
