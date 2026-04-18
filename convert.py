#!/usr/bin/env python3
"""
BloodHound CE Converter
Converts BloodHound v3/v4 ZIP exports to BloodHound CE (v6) format.
"""

import json
import os
import zipfile
import shutil
import argparse
import sys


def convert_json_data(old_data: dict) -> dict | None:
    """Converts v3/v4 object keys to v6 and fixes Go unmarshal errors."""
    data_keys = [k for k in old_data.keys() if k.lower() not in ['meta', 'metadata']]
    if not data_keys:
        return None

    target_key = data_keys[0]
    payload = old_data[target_key]
    old_meta = old_data.get('meta', {})

    # Fix: 'cannot unmarshal array into Go struct' error for Computers
    if target_key.lower() == "computers":
        for computer in payload:
            if "Sessions" in computer and isinstance(computer["Sessions"], list):
                computer["Sessions"] = {"Results": [], "Collected": False}

    return {
        "data": payload,
        "meta": {
            "methods": 0,
            "type": old_meta.get('type', target_key),
            "count": len(payload),
            "version": 6
        }
    }


def process_zip(zip_path: str, output_path: str | None = None, overwrite: bool = False) -> None:
    """
    Converts a BloodHound v3/v4 ZIP to BloodHound CE (v6) format.

    Args:
        zip_path:    Path to the input ZIP file.
        output_path: Path to save the converted ZIP (defaults to overwrite input).
        overwrite:   If True, skips the overwrite confirmation prompt.
    """
    if not os.path.exists(zip_path):
        print(f"[!] File not found: {zip_path}")
        sys.exit(1)

    # Determine output path
    final_output = output_path if output_path else zip_path

    if final_output == zip_path and not overwrite:
        confirm = input(f"[?] This will overwrite '{zip_path}'. Proceed? (y/n): ")
        if confirm.strip().lower() != 'y':
            print("[*] Operation cancelled.")
            sys.exit(0)

    temp_extract = "_temp_extract"
    temp_converted = "_temp_converted"

    for folder in [temp_extract, temp_converted]:
        if os.path.exists(folder):
            shutil.rmtree(folder)
    os.makedirs(temp_extract)
    os.makedirs(temp_converted)

    try:
        print(f"[*] Extracting '{zip_path}'...")
        with zipfile.ZipFile(zip_path, 'r') as z:
            z.extractall(temp_extract)

        print("[*] Converting JSON files to BloodHound CE v6 schema...")
        converted_count = 0
        error_count = 0

        for root, _, files in os.walk(temp_extract):
            for file in files:
                if not file.endswith(".json"):
                    continue

                input_path = os.path.join(root, file)
                with open(input_path, 'r', encoding='utf-8-sig') as f:
                    try:
                        old_json = json.load(f)
                        new_json = convert_json_data(old_json)

                        if new_json:
                            # Strip timestamp prefix (e.g. '20260416091407_computers.json')
                            clean_name = file.split('_', 1)[-1] if '_' in file else file
                            out_path = os.path.join(temp_converted, clean_name)

                            with open(out_path, 'w', encoding='utf-8') as out_f:
                                json.dump(new_json, out_f, indent=2)

                            print(f"    [+] Converted: {file} → {clean_name}")
                            converted_count += 1
                        else:
                            print(f"    [-] Skipped (no data keys): {file}")

                    except Exception as e:
                        print(f"    [!] Error processing '{file}': {e}")
                        error_count += 1

        print(f"\n[*] Writing output ZIP to '{final_output}'...")
        temp_zip = "_final_output.zip"
        with zipfile.ZipFile(temp_zip, 'w', zipfile.ZIP_DEFLATED) as z:
            for file in os.listdir(temp_converted):
                z.write(os.path.join(temp_converted, file), file)

        shutil.move(temp_zip, final_output)

        print(f"\n[DONE] Conversion complete.")
        print(f"       Files converted : {converted_count}")
        print(f"       Errors          : {error_count}")
        print(f"       Output          : {final_output}")

    except Exception as e:
        print(f"[!] Critical error: {e}")
        sys.exit(1)

    finally:
        for folder in [temp_extract, temp_converted]:
            if os.path.exists(folder):
                shutil.rmtree(folder)


def main():
    parser = argparse.ArgumentParser(
        description="Convert BloodHound v3/v4 ZIP exports to BloodHound CE (v6) format.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Overwrite original file (will prompt for confirmation):
  python convert.py bloodhound_export.zip

  # Save to a new file (no overwrite prompt):
  python convert.py bloodhound_export.zip -o converted_output.zip

  # Skip confirmation prompt (useful for scripting):
  python convert.py bloodhound_export.zip --yes
        """
    )
    parser.add_argument("zip_file", help="Path to the BloodHound v3/v4 ZIP file")
    parser.add_argument("-o", "--output", help="Output ZIP path (default: overwrite input)", default=None)
    parser.add_argument("-y", "--yes", action="store_true", help="Skip overwrite confirmation")

    args = parser.parse_args()
    process_zip(args.zip_file, output_path=args.output, overwrite=args.yes)


if __name__ == "__main__":
    main()
