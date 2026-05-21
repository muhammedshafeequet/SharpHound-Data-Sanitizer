# BloodHound CE Converter

Convert BloodHound **v3/v4** ZIP exports to **BloodHound CE (v6)** format, ready for import into BloodHound Community Edition.

---

## Why This Tool Exists

BloodHound CE (Community Edition) uses a different JSON schema than the legacy SharpHound v3/v4 collectors. Attempting to import old ZIPs directly causes errors like:

```
cannot unmarshal array into Go struct
```

This tool fixes those schema mismatches automatically — including the `Sessions` field bug for Computer objects — and repackages everything into a clean v6-compatible ZIP.

---

## Requirements

- **Python 3.10 or higher**
- No third-party packages required (standard library only)

---

## Installation

```bash
git clone https://github.com/muhammedshafeequet/SharpHound-Data-Sanitizer.git
cd SharpHound-Data-Sanitizer
```

That's it. No `pip install` needed.

---

## Usage

### Basic (overwrites original file)
```bash
python convert.py bloodhound_export.zip
```
You'll be prompted to confirm before the original is overwritten.

### Save to a new output file
```bash
python convert.py bloodhound_export.zip -o converted_output.zip
```

### Skip confirmation prompt (for scripting/automation)
```bash
python convert.py bloodhound_export.zip --yes
```

### Full help
```bash
python convert.py --help
```

---

## What It Does

| Step | Description |
|------|-------------|
| **Extract** | Unpacks all JSON files from the input ZIP |
| **Convert schema** | Wraps payload under `"data"` key, sets `"version": 6` in `"meta"` |
| **Fix Sessions bug** | Converts `Sessions` arrays on Computer objects to `{"Results": [], "Collected": false}` |
| **Clean filenames** | Strips timestamp prefixes (e.g. `20260416091407_computers.json` → `computers.json`) |
| **Repackage** | Writes all converted files into a new ZIP |

---

## Supported BloodHound Object Types

- `computers`
- `users`
- `groups`
- `domains`
- `gpos`
- `ous`
- `containers`
- `sessions`
- *(any other key-based BloodHound JSON structure)*

---

## Example Output

```
[*] Extracting 'bloodhound_export.zip'...
[*] Converting JSON files to BloodHound CE v6 schema...
    [+] Converted: 20260416091407_computers.json → computers.json
    [+] Converted: 20260416091407_users.json → users.json
    [+] Converted: 20260416091407_groups.json → groups.json

[DONE] Conversion complete.
       Files converted : 3
       Errors          : 0
       Output          : bloodhound_export.zip
```

---

## Project Structure

```
bloodhound-ce-converter/
├── convert.py          # Main conversion script
├── requirements.txt    # Dependency notes (stdlib only)
├── .gitignore          # Ignores ZIPs, temp folders, etc.
└── README.md           # This file
```

---

## Contributing

Pull requests are welcome. For major changes, please open an issue first.

---

## Disclaimer

This tool is intended for use in **authorized security assessments only**. Always obtain proper written permission before running BloodHound or related tooling against any environment.

---

## License

MIT License. See [LICENSE](LICENSE) for details.
