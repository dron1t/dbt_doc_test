#!/usr/bin/env python3
"""
Generate documentation stubs for undocumented dbt models and columns.

This script parses the dbt manifest and YAML files, then adds placeholder
descriptions for any undocumented items.
"""

import json
import re
import sys
from pathlib import Path

import yaml


def load_manifest(manifest_path: str = "target/manifest.json") -> dict:
    """Load dbt manifest."""
    with open(manifest_path) as f:
        return json.load(f)


def load_yaml(path: Path) -> dict:
    """Load a YAML file."""
    with open(path) as f:
        return yaml.safe_load(f) or {}


def save_yaml(path: Path, data: dict):
    """Save a YAML file with proper formatting."""
    with open(path, "w") as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)


def generate_description_from_name(name: str, context: str = "column") -> str:
    """
    Generate a placeholder description from a name.
    Converts snake_case to readable text.
    """
    # Handle common prefixes
    prefixes = {
        "is_": "Flag indicating whether ",
        "has_": "Flag indicating whether the record has ",
        "total_": "Total ",
        "avg_": "Average ",
        "sum_": "Sum of ",
        "count_": "Count of ",
        "num_": "Number of ",
        "pct_": "Percentage of ",
        "min_": "Minimum ",
        "max_": "Maximum ",
    }
    
    # Handle common suffixes
    suffixes = {
        "_id": " identifier",
        "_sk": " surrogate key",
        "_pk": " primary key",
        "_fk": " foreign key",
        "_at": " timestamp",
        "_date": " date",
        "_ts": " timestamp",
        "_amt": " amount",
        "_qty": " quantity",
        "_pct": " percentage",
        "_flag": " flag",
        "_ind": " indicator",
    }
    
    description = name
    
    # Check for prefixes
    for prefix, replacement in prefixes.items():
        if name.startswith(prefix):
            description = replacement + name[len(prefix):].replace("_", " ")
            break
    else:
        # Convert snake_case to words
        description = name.replace("_", " ").capitalize()
    
    # Check for suffixes
    for suffix, replacement in suffixes.items():
        if name.endswith(suffix) and replacement not in description:
            description = description.replace(suffix.replace("_", " "), "") + replacement
    
    # Add context-specific text
    if context == "model":
        if name.startswith("stg_"):
            return f"Staged {description.replace('stg ', '')} data from source"
        elif name.startswith("dim_"):
            return f"Dimension table for {description.replace('dim ', '')}"
        elif name.startswith("fct_"):
            return f"Fact table capturing {description.replace('fct ', '')} events"
        elif name.startswith("int_"):
            return f"Intermediate transformation for {description.replace('int ', '')}"
    
    return f"TODO: {description}"


def update_model_yaml(yaml_path: Path, manifest: dict):
    """Update a models YAML file with missing documentation."""
    if not yaml_path.exists():
        print(f"  ⚠️ File not found: {yaml_path}")
        return False
    
    data = load_yaml(yaml_path)
    modified = False
    
    if "models" not in data:
        return False
    
    for model in data.get("models", []):
        model_name = model.get("name", "")
        
        # Add model description if missing
        if not model.get("description"):
            model["description"] = generate_description_from_name(model_name, "model")
            print(f"  + Added description for model: {model_name}")
            modified = True
        
        # Find model in manifest to get actual columns
        manifest_key = None
        for key in manifest.get("nodes", {}):
            if manifest["nodes"][key].get("name") == model_name:
                manifest_key = key
                break
        
        if not manifest_key:
            continue
        
        manifest_node = manifest["nodes"][manifest_key]
        actual_columns = set(manifest_node.get("columns", {}).keys())
        
        # Ensure columns dict exists
        if "columns" not in model:
            model["columns"] = []
        
        existing_columns = {c.get("name") for c in model.get("columns", [])}
        
        # Add missing columns
        for col_name in actual_columns - existing_columns:
            model["columns"].append({
                "name": col_name,
                "description": generate_description_from_name(col_name, "column")
            })
            print(f"  + Added column: {model_name}.{col_name}")
            modified = True
        
        # Add descriptions to existing columns without descriptions
        for col in model.get("columns", []):
            if not col.get("description"):
                col["description"] = generate_description_from_name(col.get("name", ""), "column")
                print(f"  + Added description for: {model_name}.{col['name']}")
                modified = True
    
    if modified:
        save_yaml(yaml_path, data)
        print(f"  ✅ Updated: {yaml_path}")
    
    return modified


def main():
    print("=" * 50)
    print("📚 Generating Documentation Stubs")
    print("=" * 50)
    
    # Load manifest
    manifest_path = Path("target/manifest.json")
    if not manifest_path.exists():
        print("❌ Manifest not found. Run 'dbt compile' first.")
        sys.exit(1)
    
    manifest = load_manifest(str(manifest_path))
    
    # Find all model YAML files
    yaml_files = [
        Path("models/staging/_stg_models.yml"),
        Path("models/marts/_marts_models.yml"),
    ]
    
    any_modified = False
    for yaml_path in yaml_files:
        print(f"\nProcessing: {yaml_path}")
        if update_model_yaml(yaml_path, manifest):
            any_modified = True
    
    if any_modified:
        print("\n✅ Documentation stubs added. Please review and improve them.")
    else:
        print("\n✅ All models are already documented.")


if __name__ == "__main__":
    main()
