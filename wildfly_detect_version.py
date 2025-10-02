#!/usr/bin/env python3
import argparse
import json
import os
from datetime import datetime
import email.utils
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.packages.urllib3.exceptions import InsecureRequestWarning

"""
Author: @rogueasian (Twitter)
"""

# Disable SSL warnings
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
requests.packages.urllib3.disable_warnings()

wildfly_versions = {
    "wildfly-preview-37.0.1.Final": "Wed, 03 Sep 2025 06:59:38 GMT",
    "wildfly-preview-37.0.0.Final": "Thu, 31 Jul 2025 10:35:18 GMT",
    "wildfly-preview-37.0.0.Beta1": "Wed, 25 Jun 2025 06:50:00 GMT",
    "wildfly-36.0.1.Final": "Wed, 14 May 2025 09:16:34 GMT",
    "wildfly-preview-36.0.1.Final": "Wed, 14 May 2025 09:29:46 GMT",
    "wildfly-37.0.1.Final": "Wed, 03 Sep 2025 06:43:30 GMT",
    "wildfly-37.0.0.Final": "Thu, 31 Jul 2025 10:20:14 GMT",
    "wildfly-37.0.0.Beta1": "Wed, 25 Jun 2025 06:28:24 GMT",
    "wildfly-36.0.0.Final": "Wed, 09 Apr 2025 08:59:50 GMT",
    "wildfly-preview-36.0.0.Final": "Wed, 09 Apr 2025 09:11:26 GMT",
    "wildfly-preview-35.0.1.Final": "Wed, 05 Feb 2025 05:20:30 GMT",
    "wildfly-35.0.1.Final": "Wed, 05 Feb 2025 05:09:42 GMT",
    "wildfly-preview-35.0.0.Final": "Tue, 07 Jan 2025 11:20:08 GMT",
    "wildfly-35.0.0.Final": "Tue, 07 Jan 2025 11:08:28 GMT",
    "wildfly-preview-34.0.1.Final": "Thu, 21 Nov 2024 14:17:04 GMT",
    "wildfly-34.0.0.Final": "Wed, 16 Oct 2024 14:36:44 GMT",
    "wildfly-preview-33.0.1.Final": "Wed, 21 Aug 2024 13:41:30 GMT",
    "wildfly-34.0.1.Final": "Thu, 21 Nov 2024 14:03:24 GMT",
    "wildfly-33.0.1.Final": "Wed, 21 Aug 2024 13:16:28 GMT",
    "wildfly-preview-34.0.0.Final": "Wed, 16 Oct 2024 14:44:34 GMT",
    "wildfly-33.0.2.Final": "Mon, 16 Sep 2024 04:56:58 GMT",
    "wildfly-preview-33.0.2.Final": "Mon, 16 Sep 2024 05:02:56 GMT",
    "wildfly-32.0.0.Final": "Wed, 24 Apr 2024 09:33:08 GMT",
    "wildfly-33.0.0.Final": "Sun, 21 Jul 2024 09:40:36 GMT",
    "wildfly-32.0.1.Final": "Fri, 31 May 2024 03:38:02 GMT",
    "wildfly-preview-33.0.0.Final": "Sun, 21 Jul 2024 09:45:22 GMT",
    "wildfly-31.0.1.Final": "Tue, 27 Feb 2024 04:25:06 GMT",
    "wildfly-preview-31.0.1.Final": "Tue, 27 Feb 2024 04:31:32 GMT",
    "wildfly-preview-32.0.0.Final": "Wed, 24 Apr 2024 09:44:14 GMT",
    "wildfly-preview-32.0.1.Final": "Fri, 31 May 2024 03:44:50 GMT",
    "wildfly-preview-30.0.1.Final": "Tue, 05 Dec 2023 06:36:46 GMT",
    "wildfly-30.0.1.Final": "Tue, 05 Dec 2023 06:28:06 GMT",
    "wildfly-30.0.0.Final": "Wed, 18 Oct 2023 00:43:38 GMT",
    "wildfly-preview-31.0.0.Final": "Wed, 24 Jan 2024 03:45:34 GMT",
    "wildfly-31.0.0.Final": "Wed, 24 Jan 2024 03:27:32 GMT",
    "wildfly-preview-30.0.0.Final": "Wed, 18 Oct 2023 01:01:46 GMT",
    "wildfly-preview-29.0.1.Final": "Fri, 25 Aug 2023 03:44:32 GMT",
    "wildfly-29.0.0.Final": "Wed, 19 Jul 2023 14:20:44 GMT",
    "wildfly-29.0.1.Final": "Fri, 25 Aug 2023 03:34:52 GMT",
    "wildfly-28.0.0.Final": "Wed, 19 Apr 2023 14:18:00 GMT",
    "wildfly-preview-29.0.0.Final": "Wed, 19 Jul 2023 14:42:12 GMT",
    "wildfly-preview-28.0.1.Final": "Thu, 18 May 2023 07:52:00 GMT",
    "wildfly-28.0.1.Final": "Thu, 18 May 2023 07:41:04 GMT",
    "wildfly-27.0.1.Final": "Thu, 15 Dec 2022 16:28:16 GMT",
    "wildfly-preview-28.0.0.Final": "Wed, 19 Apr 2023 14:41:38 GMT",
    "wildfly-preview-27.0.1.Final": "Thu, 15 Dec 2022 16:37:58 GMT",
    "wildfly-preview-26.1.2.Final": "Sun, 28 Aug 2022 14:52:32 GMT",
    "wildfly-27.0.0.Final": "Tue, 08 Nov 2022 02:36:02 GMT",
    "wildfly-preview-26.1.0.Final": "Wed, 13 Apr 2022 09:04:52 GMT",
    "wildfly-preview-26.1.3.Final": "Tue, 17 Jan 2023 13:14:14 GMT",
    "wildfly-preview-26.1.1.Final": "Wed, 18 May 2022 04:15:20 GMT",
    "wildfly-preview-27.0.0.Alpha5": "Fri, 09 Sep 2022 13:33:02 GMT",
    "wildfly-preview-27.0.0.Final": "Tue, 08 Nov 2022 03:00:54 GMT",
    "wildfly-27.0.0.Alpha5": "Fri, 09 Sep 2022 13:02:36 GMT",
    "wildfly-preview-26.0.1.Final": "Thu, 20 Jan 2022 04:01:06 GMT",
    "wildfly-preview-26.0.0.Final": "Tue, 14 Dec 2021 09:45:00 GMT",
    "wildfly-preview-25.0.1.Final": "Tue, 02 Nov 2021 10:38:28 GMT",
    "wildfly-preview-25.0.0.Final": "Mon, 04 Oct 2021 03:34:12 GMT",
    "wildfly-preview-23.0.2.Final": "Tue, 27 Apr 2021 05:46:56 GMT",
    "wildfly-preview-22.0.1.Final": "Thu, 11 Feb 2021 01:59:18 GMT",
    "wildfly-21.0.2.Final": "Tue, 15 Dec 2020 13:22:40 GMT",
    "wildfly-preview-23.0.0.Final": "Wed, 10 Mar 2021 06:01:00 GMT",
    "wildfly-preview-22.0.0.Final": "Tue, 12 Jan 2021 15:19:46 GMT",
    "wildfly-preview-23.0.1.Final": "Mon, 12 Apr 2021 12:57:44 GMT",
    "wildfly-preview-24.0.1.Final": "Tue, 27 Jul 2021 02:33:14 GMT",
    "wildfly-preview-24.0.0.Final": "Wed, 16 Jun 2021 09:09:18 GMT",
    "wildfly-20.0.1.Final": "Tue, 07 Jul 2020 10:38:08 GMT",
    "wildfly-21.0.0.Final": "Mon, 12 Oct 2020 16:24:54 GMT",
    "wildfly-21.0.1.Final": "Thu, 19 Nov 2020 08:38:10 GMT",
    "wildfly-19.0.0.Final": "Tue, 17 Mar 2020 10:00:42 GMT",
    "wildfly-18.0.1.Final": "Thu, 14 Nov 2019 11:39:22 GMT",
    "wildfly-20.0.0.Final": "Sun, 07 Jun 2020 07:45:02 GMT",
    "wildfly-18.0.0.Final": "Thu, 03 Oct 2019 01:37:54 GMT",
    "wildfly-19.1.0.Final": "Sun, 03 May 2020 12:52:04 GMT",
    "wildfly-17.0.1.Final": "Tue, 02 Jul 2019 12:59:48 GMT",
    "wildfly-17.0.0.Final": "Fri, 07 Jun 2019 02:39:00 GMT",
    "wildfly-16.0.0.Final": "Wed, 27 Feb 2019 10:49:04 GMT",
    "wildfly-15.0.1.Final": "Sat, 05 Jan 2019 05:10:16 GMT",
    "wildfly-15.0.0.Final": "Fri, 30 Nov 2018 07:03:14 GMT",
    "wildfly-14.0.1.Final": "Wed, 05 Sep 2018 09:34:52 GMT",
    "wildfly-14.0.0.Final": "Thu, 30 Aug 2018 09:09:52 GMT",
    "wildfly-13.0.0.Final": "Wed, 30 May 2018 13:30:24 GMT",
    "wildfly-12.0.0.Final": "Wed, 28 Feb 2018 16:29:00 GMT",
    "wildfly-11.0.0.Final": "Mon, 23 Oct 2017 14:30:36 GMT",
    "wildfly-10.1.0.Final": "Thu, 18 Aug 2016 11:12:48 GMT",
    "wildfly-10.0.0.Final": "Fri, 29 Jan 2016 08:12:32 GMT",
    "wildfly-9.0.2.Final": "Mon, 26 Oct 2015 09:15:18 GMT",
    "wildfly-9.0.1.Final": "Thu, 23 Jul 2015 13:01:50 GMT",
    "wildfly-9.0.0.Final": "Thu, 02 Jul 2015 04:25:46 GMT",
    "wildfly-8.2.1.Final": "Thu, 23 Jul 2015 11:27:16 GMT",
    "wildfly-8.2.0.Final": "Thu, 20 Nov 2014 14:43:22 GMT",
    "wildfly-8.1.0.Final": "Fri, 30 May 2014 13:54:26 GMT",
    "wildfly-8.0.0.Final": "Tue, 11 Feb 2014 14:43:24 GMT"
}

# Load versions from JSON and merge with built-in dictionary
def merge_versions(json_path: str, base_versions: dict):
    if not os.path.isfile(json_path):
        print(f"Warning: JSON file '{json_path}' not found, using built-in versions only.")
        json_versions = {}
    else:
        with open(json_path, "r") as f:
            json_versions = json.load(f)
    
    # Only add entries from JSON that are not in base_versions
    for version, date_str in json_versions.items():
        if version not in base_versions:
            base_versions[version] = date_str
    
    # Convert all date strings to datetime.date objects
    return {
        version: datetime(*email.utils.parsedate(date_str)[:3]).date()
        for version, date_str in base_versions.items()
    }

def load_versions_from_json(json_path: str):
    """Load WildFly versions from a JSON file."""
    if not os.path.isfile(json_path):
        print(f"Error: JSON file '{json_path}' not found.")
        exit(1)

    with open(json_path, "r") as f:
        versions = json.load(f)
    # Convert string dates to datetime.date objects
    return {
        version: datetime(*email.utils.parsedate(date_str)[:3]).date()
        for version, date_str in versions.items()
    }

def get_version_from_date(target_date: datetime.date, wildfly_versions_date):
    """Return the latest WildFly version released on or before the given date."""
    candidates = [
        version for version, release_date in wildfly_versions_date.items()
        if release_date <= target_date
    ]
    if not candidates:
        return None
    return max(candidates, key=lambda v: wildfly_versions_date[v])

def check_wildfly_logo(url: str, wildfly_versions_date):
    full_url = url.rstrip("/") + "/wildfly_logo.png"
    try:
        response = requests.head(full_url, timeout=10, allow_redirects=True, verify=False)
    except requests.RequestException as e:
        print(f"Error connecting to {full_url}: {e}")
        return

    if response.status_code != 200:
        print(f"{full_url} returned HTTP {response.status_code}")
        return

    content_type = response.headers.get("Content-Type", "")
    if content_type.lower() != "image/png":
        print(f"{full_url} returned Content-Type: {content_type}")
        return

    last_modified = response.headers.get("Last-Modified")
    if not last_modified:
        print(f"{full_url} has no Last-Modified header")
        return

    try:
        gmt_date = datetime(*email.utils.parsedate(last_modified)[:3]).date()
    except Exception as e:
        print(f"Failed to parse Last-Modified '{last_modified}': {e}")
        return

    version = get_version_from_date(gmt_date, wildfly_versions_date)
    if version:
        print(f"{full_url} → {version} (Last-Modified: {gmt_date})")
    else:
        print(f"{full_url} → No matching version found, Last-Modified: {gmt_date}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Check WildFly logo Last-Modified date against known versions (date only)."
    )
    parser.add_argument(
        "-j", "--json", help="JSON file containing wildfly_versions dictionary (optional)"
    )
    parser.add_argument(
        "-n", "--threads", type=int, default=4,
        help="Number of concurrent threads (default: 4)"
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("-f", "--file", help="File containing URLs (one per line)")
    group.add_argument("-u", "--url", help="Single URL to check")

    args = parser.parse_args()

    # Determine JSON file
    json_file = args.json
    if not json_file:
        if os.path.isfile("wildfly_versions.json"):
            json_file = "wildfly_versions.json"
            print("No JSON file provided, using 'wildfly_versions.json' in current directory.")
        else:
            print("Error: No JSON file provided and 'wildfly_versions.json' not found.")
            exit(1)

    # Load versions from JSON
    #wildfly_versions_date = load_versions_from_json(json_file)

    # Merge JSON versions with built-in dictionary
    wildfly_versions_date = merge_versions(json_file, wildfly_versions)

    # Load URLs
    urls = []
    if args.file:
        if not os.path.isfile(args.file):
            print(f"Error: URL file '{args.file}' not found.")
            exit(1)
        with open(args.file, "r") as f:
            urls = [line.strip() for line in f if line.strip()]
    elif args.url:
        urls = [args.url.strip()]

    # Process URLs concurrently
    with ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = [executor.submit(check_wildfly_logo, url, wildfly_versions_date) for url in urls]
        for future in as_completed(futures):
            pass  # results are printed directly by check_wildfly_logo
