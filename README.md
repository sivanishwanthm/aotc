The repo will be baked into the docker image helping users to reproduce the model performance benchmark.

## Link Checker

This repository includes a script to check for broken links (both internal and external).

### Prerequisites

Before running the script, you need to install the `requests` library:

```bash
pip install requests
```

### Usage

To run the script, execute the following command from the root of the repository:

```bash
python3 link_checker.py [directory] [--exclude dir1 dir2 ...]
```

- `[directory]` (optional): The directory to scan. Defaults to the current directory.
- `[--exclude]` (optional): A list of directories to exclude from the scan. Defaults to `.git` and `node_modules`.

### Example

To scan the entire repository:

```bash
python3 link_checker.py
```

To scan only the `src` directory:

```bash
python3 link_checker.py src
```
