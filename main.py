#!/usr/bin/env python3
"""
K6 Load Test Generator
Create k6 load tests from simple config
"""
import json

TEMPLATE = '''
import http from 'k6/http';
import { check, sleep } from 'k6';
import { Rate, Trend } from 'k6/metrics';

// Custom metrics
let errorRate = new Rate('errors');
let responseTime = new Trend('response_time');

export let options = {{
    scenarios: {scenarios},
    thresholds: {{
        'http_req_duration': ['p(95)<500'],
        'errors': ['rate<0.1'],
    }},
}};

// Test data
const BASE_URL = '{base_url}';
const USERS = {users};

export default function () {{
    // Make request
    let res = http.{method}(BASE_URL + '{path}');
    
    // Track metrics
    responseTime.add(res.timings.duration);
    errorRate.add(res.status !== {expected_status});
    
    // Check response
    check(res, {{
        'status {expected_status}': (r) => r.status === {expected_status},
        'has content': (r) => r.body.length > 0,
    }});
    
    sleep({sleep});
}}
'''

def generate_load_test(config: dict) -> str:
    scenarios = json.dumps(config.get('scenarios', {
        'main': {'exec': 'default', 'vus': 10, 'duration': '30s'}
    }), indent=4)
    
    return TEMPLATE.format(
        base_url=config.get('base_url', 'https://example.com'),
        path=config.get('path', '/'),
        method=config.get('method', 'get').lower(),
        expected_status=config.get('expected_status', 200),
        users=config.get('users', 10),
        sleep=config.get('sleep', '1'),
        scenarios=scenarios
    )

def run_test(script_path: str):
    import subprocess
    result = subprocess.run(['k6', 'run', script_path])
    return result.returncode

def main():
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='K6 Load Test Generator')
    parser.add_argument('--url', default='https://example.com', help='Base URL')
    parser.add_argument('--path', default='/', help='Request path')
    parser.add_argument('--method', default='GET', help='HTTP method')
    parser.add_argument('--vus', type=int, default=10, help='Virtual users')
    parser.add_argument('--duration', default='30s', help='Test duration')
    parser.add_argument('--output', default='load-test.js', help='Output file')
    args = parser.parse_args()
    
    config = {
        'base_url': args.url,
        'path': args.path,
        'method': args.method,
        'users': args.vus,
        'scenarios': {
            'default': {
                'exec': 'default',
                'vus': args.vus,
                'duration': args.duration
            }
        }
    }
    
    script = generate_load_test(config)
    
    with open(args.output, 'w') as f:
        f.write(script)
    
    print(f"✓ Generated {args.output}")
    print(f"  Run: k6 run {args.output}")

if __name__ == "__main__":
    main()