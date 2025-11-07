"""Example API usage with requests."""

import requests
import json

# API endpoint
API_URL = "http://localhost:8000"

# Sample marketing data
sample_data = {
    "data": [
        {
            "Campaign name": "Summer Sale 2024",
            "Ad set name": "Lookalike - Purchasers",
            "Ad name": "Hook Test - Pain Point",
            "Ad ID": "12345678",
            "Spend": 450.00,
            "Impressions": 45000,
            "Clicks": 900,
            "CTR %": 2.0,
            "Frequency": 2.5,
            "ROAS": 1.8,
            "Purchases": 45,
            "Purchase value": 810.00,
            "Adds to cart": 120,
            "ATC→Purchase %": 37.5,
            "CTR 7d %": 2.0,
            "CTR prev7 %": 2.8,
            "CTR drop vs prev7 %": -28.6
        }
    ],
    "analysis_types": ["roas", "ctr", "conversion", "frequency"]
}


def test_health():
    """Test health endpoint."""
    response = requests.get(f"{API_URL}/health")
    print(f"Health Check: {response.json()}")


def test_analysis():
    """Test analysis endpoint."""
    response = requests.post(
        f"{API_URL}/analyze",
        json=sample_data,
        headers={"Content-Type": "application/json"}
    )

    if response.status_code == 200:
        result = response.json()
        print(json.dumps(result, indent=2))
    else:
        print(f"Error: {response.status_code} - {response.text}")


if __name__ == "__main__":
    print("Testing InsightAgent Engine API...")
    test_health()
    print("\nRunning analysis...")
    test_analysis()
