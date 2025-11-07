"""Example usage of InsightAgent Engine."""

import os
from insight_agent import InsightEngine, AnalysisRequest

# Sample marketing data
sample_data = [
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
    },
    {
        "Campaign name": "Summer Sale 2024",
        "Ad set name": "Interest - Fitness",
        "Ad name": "Creative A - Before/After",
        "Ad ID": "87654321",
        "Spend": 300.00,
        "Impressions": 60000,
        "Clicks": 600,
        "CTR %": 1.0,
        "Frequency": 4.2,
        "ROAS": 0.8,
        "Purchases": 12,
        "Purchase value": 240.00,
        "Adds to cart": 80,
        "ATC→Purchase %": 15.0,
        "CTR 7d %": 1.0,
        "CTR prev7 %": 1.8,
        "CTR drop vs prev7 %": -44.4
    },
    {
        "Campaign name": "Black Friday Prep",
        "Ad set name": "Retargeting - 7 Day",
        "Ad name": "Urgency - Limited Stock",
        "Ad ID": "11223344",
        "Spend": 150.00,
        "Impressions": 8000,
        "Clicks": 320,
        "CTR %": 4.0,
        "Frequency": 1.8,
        "ROAS": 5.2,
        "Purchases": 39,
        "Purchase value": 780.00,
        "Adds to cart": 120,
        "ATC→Purchase %": 32.5,
        "CTR 7d %": 4.0,
        "CTR prev7 %": 3.8,
        "CTR drop vs prev7 %": 5.3
    }
]


def main():
    """Run example analysis."""

    # Initialize engine
    # Set OPENAI_API_KEY environment variable for LLM-enhanced column identification
    engine = InsightEngine(
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        enable_llm=False  # Set to True to enable LLM-based column identification
    )

    # Create analysis request
    request = AnalysisRequest(
        data=sample_data,
        analysis_types=["roas", "ctr", "conversion", "frequency"]
    )

    # Run analysis
    print("Running InsightAgent Engine analysis...")
    response = engine.analyze(request)

    # Display results
    print(f"\n{'='*80}")
    print(f"ANALYSIS SUMMARY")
    print(f"{'='*80}")
    print(f"Total Insights: {response.summary['total_insights']}")
    print(f"Columns Identified: {response.summary['columns_identified']}")
    print(f"\nInsights by Type:")
    for insight_type, count in response.summary['by_type'].items():
        print(f"  - {insight_type}: {count}")
    print(f"\nInsights by Priority:")
    for priority, count in response.summary['by_priority'].items():
        print(f"  - {priority}: {count}")

    print(f"\n{'='*80}")
    print(f"DETAILED INSIGHTS")
    print(f"{'='*80}")

    for i, insight in enumerate(response.insights, 1):
        print(f"\n[{i}] {insight.type.upper()} - Priority: {insight.priority.upper()}")
        print(f"Ad: {insight.ad_identifiers.get('ad_name', 'N/A')}")
        print(f"Condition: {insight.condition}")
        print(f"Recommendation: {insight.recommendation}")
        print(f"Metrics: {insight.metrics}")

    print(f"\n{'='*80}")
    print(f"AGENT TRACE")
    print(f"{'='*80}")

    for trace in response.agent_trace:
        print(f"Agent: {trace['agent']} - Status: {trace['status']}")
        if trace['status'] == 'success':
            if 'insights_count' in trace:
                print(f"  Insights Generated: {trace['insights_count']}")
            if 'columns_identified' in trace:
                print(f"  Columns Identified: {trace['columns_identified']}")

    print(f"\n{'='*80}")


if __name__ == "__main__":
    main()
