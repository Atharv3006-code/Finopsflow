
import csv
import random
from pathlib import Path

random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"

# Upgrade to 1 million records
RECORD_COUNT = 1_000_000

BILLING_START = "2026-11-01 00:00:00"
BILLING_END = "2026-12-01 00:00:00"

ACCOUNTS = [
    "100000000001",
    "100000000002",
    "100000000003",
    "100000000004",
    "100000000005",
]

SERVICES = {
    "AmazonEC2": {
        "servicecode": "AmazonEC2",
        "usage_types": [
            "USE1-BoxUsage:m6i.large",
            "USE1-BoxUsage:t3.medium",
            "USE2-BoxUsage:m5.large",
        ],
        "operations": ["RunInstances"],
        "rate_range": (0.05, 0.15),
    },
    "AmazonS3": {
        "servicecode": "AmazonS3",
        "usage_types": [
            "TimedStorage-ByteHrs",
            "Requests-Tier1",
        ],
        "operations": ["PutObject", "GetObject"],
        "rate_range": (0.02, 0.08),
    },
    "AmazonRDS": {
        "servicecode": "AmazonRDS",
        "usage_types": [
            "InstanceUsage:db.t3.medium",
            "InstanceUsage:db.m6g.large",
        ],
        "operations": ["CreateDBInstance"],
        "rate_range": (0.08, 0.25),
    },
    "AWSLambda": {
        "servicecode": "AWSLambda",
        "usage_types": [
            "Lambda-GB-Second",
            "Lambda-Requests",
        ],
        "operations": ["Invoke"],
        "rate_range": (0.00001, 0.00003),
    },
    "AmazonEBS": {
        "servicecode": "AmazonEBS",
        "usage_types": [
            "EBS:VolumeUsage.gp3",
            "EBS:SnapshotUsage",
        ],
        "operations": ["CreateVolume", "CreateSnapshot"],
        "rate_range": (0.03, 0.12),
    },
}

REGIONS = [
    "us-east-1",
    "us-west-2",
    "ap-south-1",
    "eu-west-1",
]

FIELDS = [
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



def generate_record(record_number):
    account = ACCOUNTS[(record_number - 1) % len(ACCOUNTS)]

    service_name = list(SERVICES.keys())[
        ((record_number - 1) // len(ACCOUNTS)) % len(SERVICES)
    ]

    service = SERVICES[service_name]

    usage_amount = round(random.uniform(1, 500), 4)
    rate = round(random.uniform(*service["rate_range"]), 6)

    cost = round(usage_amount * rate, 6)

    return {
        "bill/BillingPeriodStartDate": BILLING_START,
        "bill/BillingPeriodEndDate": BILLING_END,
        "lineItem/UsageAccountId": account,
        "lineItem/LineItemType": "Usage",
        "lineItem/ProductCode": service_name,
        "lineItem/UsageType": random.choice(service["usage_types"]),
        "lineItem/Operation": random.choice(service["operations"]),
        "lineItem/UsageAmount": usage_amount,
        "lineItem/UnblendedRate": rate,
        "lineItem/UnblendedCost": cost,
        "product/region": random.choice(REGIONS),
        "product/servicecode": service["servicecode"],
        "lineItem/ResourceId": (
            f"synthetic-{service_name.lower()}-{record_number:07d}"
        ),
    }


def main():
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()

        for i in range(1, RECORD_COUNT + 1):
            writer.writerow(generate_record(i))

            if i % 100_000 == 0:
                print(f"Generated {i:,} records...")

    print("\nSynthetic AWS CUR dataset created successfully.")
    print(f"File: {OUTPUT_FILE}")
    print(f"Records: {RECORD_COUNT:,}")
    print(f"Columns: {len(FIELDS)}")
    print("Data type: Synthetic / Mock")


if __name__ == "__main__":
    main()
