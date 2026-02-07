#!/usr/bin/env python3
import requests
import json

headers = {
    'Authorization': 'Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzYW0iLCJleHAiOjk5OTk5OTk5OTl9.MOmeVEXdT5bQ7a9XhGiKPPMfPtQJiZlGfM9d_-zMdOA',
    'Content-Type': 'application/json'
}

test_cases = [1, 2, 3, 5]

for num_recs in test_cases:
    data = {'user_id': 1, 'num_recommendations': num_recs}
    try:
        r = requests.post('http://127.0.0.1:8000/recommendations', json=data, headers=headers, timeout=10)
        result = r.json()
        print(f"\n=== Testing num_recommendations={num_recs} ===")
        print(f"Status: {r.status_code}")
        print(f"Recommendations returned: {len(result.get('recommendations', []))}")
        for rec in result.get('recommendations', [])[:3]:
            print(f"  - {rec['product_name']} (score: {rec['score']:.2f})")
    except Exception as e:
        print(f"\n=== Testing num_recommendations={num_recs} ===")
        print(f"ERROR: {e}")
