
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ROWS = 1_000_000
SEED = 42

SERVICES = [
    "Virtual Machines",
    "Blob Storage",
    "Azure SQL Database",
    "Azure Functions",
    "App Service",
    "Azure Kubernetes Service",
    "Azure Cosmos DB",
    "Azure Networking",
]

REGIONS = [
    "eastus", "westus", "centralindia", "uksouth",
    "northeurope", "southeastasia", "australiaeast",
    "japaneast", "westindia", "eastasia",
]


def generate_dataset(output_path, rows=ROWS, seed=SEED):
    rng = np.random.default_rng(seed)

    accounts = [f"MOCK-BA-{i:04d}" for i in range(1, 6)]
    account_ids = rng.choice(accounts, rows)
    subaccounts = rng.integers(1, 1000, rows)

    service = rng.choice(SERVICES, rows)
    region = rng.choice(REGIONS, rows)

    start_dates = (
        pd.Timestamp("2025-01-01")
        + pd.to_timedelta(
            rng.integers(0, 365, rows), unit="D"
        )
    )

    usage = np.round(rng.uniform(1, 10000, rows), 4)
    cost = np.round(usage * rng.uniform(0.0001, 0.05, rows), 4)

    resource_ids = [
        f"/subscriptions/{subaccounts[i]:08d}/resources/{i:08d}"
        for i in range(rows)
    ]

    df = pd.DataFrame({
        "BillingAccountId": account_ids,
        "SubAccountId": [
            f"SUB-{value:04d}" for value in subaccounts
        ],
        "ProviderName": "Microsoft",
        "ServiceName": service,
        "ResourceId": resource_ids,
        "Region": region,
        "UsageQuantity": usage,
        "UsageUnit": "Hours",
        "BillingCurrency": "USD",
        "BilledCost": cost,
        "ChargePeriodStart": start_dates,
        "ChargePeriodEnd": start_dates + pd.Timedelta(days=1),
    })

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"Generated rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")
    print(f"Total billed cost: {df['BilledCost'].sum():.4f}")
    print(f"Output: {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default=str(PROJECT_ROOT / "data" / "azure" / "generated_azure_billing_1m.csv"),
    )
    parser.add_argument("--rows", type=int, default=ROWS)
    parser.add_argument("--seed", type=int, default=SEED)

    args = parser.parse_args()
    generate_dataset(args.output, args.rows, args.seed)
