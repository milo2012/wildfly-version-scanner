# wildfly-version-scanner

A collection of Python scripts to discover, track, and detect WildFly server versions.

```
__      __ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
\ \    / / | | | | | | | | | | | | | | | |
 \ \  / /  | | | | | | | | | | | | | | | |
  \ \/ /   | | | | | | | | | | | | | | | |
   \  /    | | | | | | | | | | | | | | | |
    \/     W I L D F L Y  V E R S I O N
```

## Scripts Overview

---

### 1. `wildfly_tags_crawler.py`

- **Purpose:** Crawl WildFly GitHub repository tags to retrieve all version source ZIP URLs.

- **Description:**  
  Scrapes [WildFly GitHub tags](https://github.com/wildfly/wildfly/tags) and saves a JSON file `wildfly_urls.json` containing:

  ```json
  {
    "version": "source_zip_download_url",
    ...
  }
  ```

- **Usage:**

  ```bash
  python3 wildfly_tags_crawler.py -o wildfly_urls.json
  ```

- **Arguments:**

  - `-o, --output` (optional) – Output JSON file. Default: `wildfly_urls.json`.

---

### 2. `wildfly_versions_from_source.py`

- **Purpose:** Download WildFly ZIPs and read `wildfly_logo.png` timestamps.

- **Description:**  
  Downloads WildFly source ZIPs from the URLs in `wildfly_urls.json`, extracts `wildfly_logo.png`, and records its **Last-Modified date** in `wildfly_versions.json`.

- **Usage:**

  ```bash
  python3 wildfly_versions_from_source.py --json wildfly_urls.json -o wildfly_versions.json
  ```

- **Arguments:**

  - `--json` – Path to `wildfly_urls.json`.
  - `-o, --output` (optional) – Output JSON file to store results (default: `wildfly_versions.json`).
  - `--threads` (optional) – Number of parallel threads (default: 4).

---

### 3. `wildfly_detect_version.py`

- **Purpose:** Detect if a URL or list of URLs is a WildFly server and determine its version.

- **Description:**  
  Checks for `wildfly_logo.png` on a live server, reads the **Last-Modified header**, and matches it against known versions from `wildfly_versions.json` or the built-in version dictionary. Supports concurrency for multiple URLs.

- **Usage:**

  ```bash
  # Check a single URL
  python3 wildfly_detect_version.py -u https://example.com
  
  # Check multiple URLs from a file
  python3 wildfly_detect_version.py -f urls.txt
  
  # Specify custom JSON file and threads
  python3 wildfly_detect_version.py -f urls.txt -j wildfly_versions.json -n 8
  ```

- **Arguments:**

  - `-u, --url` – Single URL to check.
  - `-f, --file` – File containing list of URLs.
  - `-j, --json` (optional) – JSON file with WildFly versions (defaults to `wildfly_versions.json` if present).
  - `-n, --threads` (optional) – Number of concurrent threads (default: 4).

---

## Workflow

1. **Crawl WildFly tags:**

   ```bash
   python3 wildfly_tags_crawler.py -o wildfly_urls.json
   ```

2. **Download ZIPs and get `wildfly_logo.png` timestamps:**

   ```bash
   python3 wildfly_versions_from_source.py --json wildfly_urls.json -o wildfly_versions.json
   ```

3. **Check live servers for WildFly version:**

   ```bash
   python3 wildfly_detect_version.py -f urls.txt
   ```

This workflow allows you to maintain an up-to-date list of WildFly versions and identify server versions in the wild.

---

## License

MIT License – feel free to use and modify these scripts.

---

## Author

`@rogueasian` on Twitter
