import argparse
import os
import re
import requests

def check_external_link(link):
    """Checks an external link (HTTP/HTTPS)."""
    try:
        response = requests.head(link, timeout=10, allow_redirects=True)
        if response.status_code >= 400:
            return f"HTTP Error: {response.status_code}"
    except requests.exceptions.Timeout:
        return "Connection Timeout"
    except requests.exceptions.RequestException as e:
        # A more generic way to catch connection errors, SSL errors, etc.
        return f"Connection Error"
    return None # No error

def check_internal_link(link, file_path):
    """Checks an internal link (relative file path)."""
    # Construct the absolute path for the link. The link is relative to the file it's in.
    base_dir = os.path.dirname(file_path)
    linked_file_path = os.path.normpath(os.path.join(base_dir, link))

    if not os.path.exists(linked_file_path):
        return "File not found"
    return None # No error

def scan_file_for_links(file_path, exclude_dirs):
    """Scans a single file for links and returns a list of broken links found."""
    broken_links = []

    # Simple regex to find URLs
    url_regex = re.compile(r'https?://[^\s"\'`<>]+')

    # Regex to find relative paths in common attributes like href, src
    # This is not exhaustive but covers many cases.
    relative_path_regex = re.compile(r'(?:href|src)=["\'](?!\s*https?:)([^"\']+)["\']')
    markdown_link_regex = re.compile(r'\[[^\]]+\]\((?!\s*https?:)([^)\s]+)\)')

    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

            # Find and check all external URLs
            for url in url_regex.findall(content):
                error = check_external_link(url)
                if error:
                    broken_links.append({'file': file_path, 'link': url, 'error': error})

            # Find and check all relative paths
            for path in relative_path_regex.findall(content):
                # Ignore anchor links
                if path.startswith('#') or path == '?!\s*https?:':
                    continue
                error = check_internal_link(path, file_path)
                if error:
                    broken_links.append({'file': file_path, 'link': path, 'error': error})

            for path in markdown_link_regex.findall(content):
                if path.startswith('#') or path == '?!\s*https?:':
                    continue
                error = check_internal_link(path, file_path)
                if error:
                    broken_links.append({'file': file_path, 'link': path, 'error': error})

    except (IOError, UnicodeDecodeError) as e:
        # This could be a binary file or have encoding issues. We'll just skip it.
        pass

    return broken_links

def main():
    parser = argparse.ArgumentParser(
        description="A script to check for broken links (both internal and external) in a repository."
    )
    parser.add_argument(
        "directory",
        nargs='?',
        default='.',
        help="The root directory to scan. Defaults to the current directory."
    )
    parser.add_argument(
        "--exclude",
        nargs='*',
        default=['.git', 'node_modules'],
        help="A list of directory names to exclude from the scan."
    )
    args = parser.parse_args()

    if not os.path.isdir(args.directory):
        print(f"Error: The directory '{args.directory}' does not exist.")
        return

    all_broken_links = []
    print(f"Starting link scan in '{os.path.abspath(args.directory)}'...")
    print(f"Excluding directories: {', '.join(args.exclude)}")

    for root, dirs, files in os.walk(args.directory):
        # Modify dirs in-place to prune the search
        dirs[:] = [d for d in dirs if d not in args.exclude]

        for name in files:
            file_path = os.path.join(root, name)
            broken_links_in_file = scan_file_for_links(file_path, args.exclude)
            all_broken_links.extend(broken_links_in_file)

    if not all_broken_links:
        print("\nScan complete. No broken links found! 🎉")
    else:
        print(f"\nScan complete. Found {len(all_broken_links)} broken links:")
        print("-" * 30)
        for item in all_broken_links:
            print(f"File:  {item['file']}")
            print(f"Link:  {item['link']}")
            print(f"Error: {item['error']}")
            print("-" * 30)

if __name__ == "__main__":
    main()
