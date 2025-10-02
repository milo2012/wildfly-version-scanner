#!/usr/bin/env python3
import requests
import tempfile
import zipfile
import os
import io
import time
import argparse
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

"""
Author: @rogueasian (Twitter)
"""

def load_versions_from_json(json_file='wildfly_versions.json'):
    """Load WildFly versions from JSON file."""
    try:
        with open(json_file, 'r') as f:
            data = json.load(f)
        
        urls = []
        for entry in data:
            urls.append(entry['url'])
        
        return urls
    except FileNotFoundError:
        print(f"Error: {json_file} not found. Please run the crawler script first.")
        return []
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {json_file}: {e}")
        return []


def load_existing_results(output_file):
    """Load existing results from JSON to avoid re-downloading."""
    try:
        with open(output_file, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError as e:
        print(f"Warning: Failed to read {output_file}: {e}")
        return {}

def download_and_extract(url, session=None):
    version = os.path.basename(url).replace(".zip", "")
    session = session or requests.Session()
    try:
        response = session.get(url, timeout=30)
        response.raise_for_status()

        tmp_file = io.BytesIO(response.content)  # fully seekable in memory

        with zipfile.ZipFile(tmp_file) as zip_ref:
            for info in zip_ref.infolist():
                if os.path.basename(info.filename) == "wildfly_logo.png":
                    with zip_ref.open(info) as src:
                        _ = src.read()
                    mod_time = time.mktime(info.date_time + (0,0,-1))
                    rfc_date = time.strftime("%a, %d %b %Y %H:%M:%S GMT", time.gmtime(mod_time))
                    return version, rfc_date
            return version, "wildfly_logo.png not found"

    except Exception as e:
        return version, f"Error: {e}"


def main():
    parser = argparse.ArgumentParser(description="Download WildFly ZIPs and get wildfly_logo.png timestamp")
    parser.add_argument("--threads", type=int, default=4, help="Number of parallel threads")
    parser.add_argument("--json", type=str, default="wildfly_urls.json", 
                        help="Path to wildfly_urls.json file")
    parser.add_argument("-o", "--output", type=str, default="wildfly_versions.json",
                        help="Output JSON file to store results (wildfly_versions.json)")
    args = parser.parse_args()

    # Load URLs from JSON file
    urls = load_versions_from_json(args.json)
    if not urls:
        print("No URLs to process. Exiting.")
        return
    
    # Load existing results to skip already fetched versions
    results = load_existing_results(args.output)
    urls_to_fetch = []
    for url in urls:
        version = os.path.basename(url).replace(".zip", "")
        if version not in results:
            urls_to_fetch.append(url)

    if not urls_to_fetch:
        print(f"All versions already fetched in {args.output}. Nothing to do.")
        return

    print(f"{len(urls_to_fetch)} versions to fetch out of {len(urls)} total")
    print(f"Processing with {args.threads} threads...\n")

    session = requests.Session()
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = {executor.submit(download_and_extract, url, session): url for url in urls_to_fetch}
        for future in as_completed(futures):
            version, value = future.result()
            results[version] = value
            print(version, value)

    # Write results to output JSON
    try:
        with open(args.output, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\nResults written to {args.output}")
    except Exception as e:
        print(f"Failed to write output file: {e}")


if __name__ == "__main__":
    main()
