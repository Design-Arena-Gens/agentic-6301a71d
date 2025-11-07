#!/bin/bash

# Test API with sample data
curl -X POST http://localhost:8001/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      {
        "Campaign name": "Summer Sale 2024",
        "Ad name": "Hook Test",
        "Spend": 450.00,
        "ROAS": 1.8,
        "CTR %": 2.0,
        "Frequency": 2.5,
        "Purchases": 45,
        "Adds to cart": 120
      }
    ],
    "analysis_types": ["roas", "ctr", "frequency"]
  }' | python3 -m json.tool
