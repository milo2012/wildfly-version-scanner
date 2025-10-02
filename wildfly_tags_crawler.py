import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re
import time
import json

import requests
import time

"""
Author: @rogueasian (Twitter)
"""

def crawl_wildfly_tags(max_pages=None, per_page=100):
    """
    Crawl GitHub releases page to get WildFly download links without using the API.
    Only returns URLs that exist (Final releases and available assets).
    """
    releases = []
    page = 1
    headers = {'User-Agent': 'Mozilla/5.0'}

    while True:
        if max_pages and page > max_pages:
            break

        url = f"https://github.com/wildfly/wildfly/releases?page={page}"
        print(f"Crawling page {page}: {url}")

        try:
            resp = requests.get(url, headers=headers)
            resp.raise_for_status()
        except requests.RequestException as e:
            print(f"Error fetching page {page}: {e}")
            break

        soup = BeautifulSoup(resp.content, 'html.parser')

        # Find all release links
        release_links = soup.find_all('a', href=re.compile(r'/wildfly/wildfly/releases/tag/'))
        if not release_links:
            print(f"No releases found on page {page}")
            break

        for link in release_links:
            version_name = link.get_text(strip=True)
            if not re.match(r'^\d+\.\d+\.\d+', version_name):
                continue  # skip non-version links like "Read more"

            base_url = f"https://github.com/wildfly/wildfly/releases/download/{version_name}"
            zip_files = [
                f"wildfly-{version_name}.zip",
                f"wildfly-preview-{version_name}.zip",
                f"wildfly-{version_name}-src.zip",
            ]

            # Only include files that actually exist
            for zip_file in zip_files:
                zip_url = f"{base_url}/{zip_file}"
                try:
                    r = requests.head(zip_url, allow_redirects=True, timeout=5)
                    if r.status_code == 200:
                        releases.append({
                            'version': version_name,
                            'filename': zip_file,
                            'url': zip_url
                        })
                except requests.RequestException:
                    continue

        # Check for "Next" button
        next_btn = soup.find('a', string=re.compile(r'Next', re.IGNORECASE))
        if not next_btn or next_btn.get('aria-disabled') == 'true':
            break

        page += 1
        time.sleep(1)

    return releases

def crawl_wildfly_releases(base_url="https://github.com/wildfly/wildfly/releases", max_pages=None):
    """
    Crawl WildFly GitHub releases and list all zip releases with version names.
    
    Args:
        base_url: Base URL for WildFly releases (default: https://github.com/wildfly/wildfly/releases)
        max_pages: Maximum number of pages to crawl (None for all pages)
    
    Returns:
        List of dictionaries containing version name and zip download URLs
    """
    releases = []
    page = 1
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    while True:
        if max_pages and page > max_pages:
            break
            
        url = f"{base_url}?page={page}"
        print(f"Crawling page {page}: {url}")
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Error fetching page {page}: {e}")
            break
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all release tag links
        version_links = soup.find_all('a', href=re.compile(r'/wildfly/wildfly/releases/tag/[^/]+$'))
        
        if not version_links:
            print(f"No more releases found on page {page}")
            break
        
        versions_found = 0
        
        for version_link in version_links:
            version_name = version_link.get_text(strip=True)
            
            # Skip non-version links like "Read more"
            if not re.match(r'^\d+\.\d+\.\d+', version_name):
                continue
            
            versions_found += 1
            print(f"  Found release: {version_name}")
            
            # Generate standard WildFly download URLs
            # Standard distributions
            base_download_url = f"https://github.com/wildfly/wildfly/releases/download/{version_name}"
            
            zip_files = [
                f"wildfly-{version_name}.zip",
                f"wildfly-preview-{version_name}.zip",
                f"wildfly-{version_name}-src.zip",
            ]
            
            for zip_file in zip_files:
                zip_url = f"{base_download_url}/{zip_file}"
                
                releases.append({
                    'version': version_name,
                    'filename': zip_file,
                    'url': zip_url
                })
        
        if versions_found == 0:
            print(f"No valid versions found on page {page}")
            break
        
        print(f"  Processed {versions_found} version(s)")
        
        # Check if there's a next page
        next_link = soup.find('a', attrs={'data-testid': 'pagination-next-button'})
        if not next_link:
            # Alternative: look for "Next" text
            next_link = soup.find('a', string=re.compile(r'Next', re.IGNORECASE))
        
        if not next_link or next_link.get('aria-disabled') == 'true':
            print(f"Reached last page at page {page}")
            break
        
        page += 1
        time.sleep(1)  # Delay between page requests
    
    return releases


def verify_urls(releases, max_check=999):
    """
    Verify a sample of URLs to ensure they exist.
    
    Args:
        releases: List of release dictionaries
        max_check: Maximum number of URLs to check
    """
    print(f"\nVerifying {min(max_check, len(releases))} sample URLs...")
    
    for i, release in enumerate(releases[:max_check]):
        try:
            response = requests.head(release['url'], allow_redirects=True, timeout=5)
            status = "✓ EXISTS" if response.status_code == 200 else f"✗ {response.status_code}"
            print(f"  {release['filename']}: {status}")
        except Exception as e:
            print(f"  {release['filename']}: ✗ ERROR")
        
        if i < max_check - 1:
            time.sleep(0.5)


def print_releases(releases):
    """Pretty print the releases."""
    print(f"\nFound {len(releases)} zip releases:\n")
    print(f"{'Version':<20} {'Filename':<60}")
    print("-" * 80)
    
    for release in releases:
        print(f"{release['version']:<20} {release['filename']:<60}")
    
    print(f"\nTotal: {len(releases)} zip files")


def save_releases(releases, txt_filename='wildfly_releases.txt', json_filename='wildfly_urls.json'):
    """Save releases to text and JSON files."""
    # Save as text
    '''
    with open(txt_filename, 'w') as f:
        f.write(f"Version\tFilename\tURL\n")
        for release in releases:
            f.write(f"{release['version']}\t{release['filename']}\t{release['url']}\n")
    print(f"\nResults saved to {txt_filename}")
    '''
    
    # Save as JSON
    with open(json_filename, 'w') as f:
        json.dump(releases, f, indent=2)
    print(f"Results saved to {json_filename}")


# Example usage
if __name__ == "__main__":
    # Crawl first 2 pages (set to None to crawl all pages)
    #releases = crawl_wildfly_releases(max_pages=2)
    releases = crawl_wildfly_tags()
    
    # Verify a sample of URLs
    #verify_urls(releases)
    
    # Print results
    print_releases(releases)
    
    # Save to file
    save_releases(releases)