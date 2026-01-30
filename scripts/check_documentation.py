#!/usr/bin/env python3
"""
dbt Documentation Coverage Checker

Parses dbt manifest.json and checks for missing documentation
on models and columns, especially in the marts layer.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def load_manifest(manifest_path: str) -> dict[str, Any]:
    """Load and parse the dbt manifest.json file."""
    with open(manifest_path) as f:
        return json.load(f)


def check_model_documentation(
    manifest: dict[str, Any],
    require_column_docs_for: list[str] | None = None
) -> list[dict[str, str]]:
    """
    Check all models for documentation coverage.
    
    Args:
        manifest: Parsed dbt manifest
        require_column_docs_for: List of schema patterns requiring column docs (e.g., ['marts'])
    
    Returns:
        List of documentation issues found
    """
    if require_column_docs_for is None:
        require_column_docs_for = ["marts"]
    
    issues = []
    nodes = manifest.get("nodes", {})
    
    for node_id, node in nodes.items():
        if node.get("resource_type") != "model":
            continue
        
        model_name = node.get("name", "unknown")
        schema = node.get("schema", "")
        fqn = node.get("fqn", [])
        
        # Check model description
        description = node.get("description", "").strip()
        if not description:
            issues.append({
                "model": model_name,
                "column": None,
                "type": "model_description",
                "message": "Model is missing a description in YAML schema file"
            })
        
        # Check column documentation for mart-layer models
        is_mart_layer = any(layer in fqn for layer in require_column_docs_for)
        
        if is_mart_layer:
            columns = node.get("columns", {})
            
            # If no columns defined at all, that's an issue
            if not columns:
                issues.append({
                    "model": model_name,
                    "column": None,
                    "type": "no_columns",
                    "message": "Mart model has no column definitions in YAML"
                })
            else:
                for col_name, col_info in columns.items():
                    col_description = col_info.get("description", "").strip()
                    if not col_description:
                        issues.append({
                            "model": model_name,
                            "column": col_name,
                            "type": "column_description",
                            "message": f"Column is missing a description"
                        })
        
        # Check for primary key tests (unique + not_null)
        columns = node.get("columns", {})
        has_pk_test = False
        for col_name, col_info in columns.items():
            tests = col_info.get("tests", [])
            test_names = []
            for t in tests:
                if isinstance(t, str):
                    test_names.append(t)
                elif isinstance(t, dict):
                    test_names.extend(t.keys())
            
            if "unique" in test_names and "not_null" in test_names:
                has_pk_test = True
                break
        
        if not has_pk_test and columns:
            issues.append({
                "model": model_name,
                "column": None,
                "type": "missing_pk_test",
                "message": "No column has both unique + not_null tests (primary key)"
            })
    
    return issues


def main():
    parser = argparse.ArgumentParser(description="Check dbt documentation coverage")
    parser.add_argument(
        "--manifest",
        type=str,
        default="target/manifest.json",
        help="Path to dbt manifest.json"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output JSON report path"
    )
    parser.add_argument(
        "--require-column-docs",
        type=str,
        nargs="+",
        default=["marts"],
        help="Schema/folder names requiring column documentation"
    )
    parser.add_argument(
        "--fail-on-missing",
        action="store_true",
        default=True,
        help="Exit with error code if documentation is missing"
    )
    
    args = parser.parse_args()
    
    # Check manifest exists
    if not Path(args.manifest).exists():
        print(f"❌ Manifest not found: {args.manifest}")
        print("   Run 'dbt compile' first to generate the manifest.")
        sys.exit(1)
    
    # Load and check
    manifest = load_manifest(args.manifest)
    issues = check_model_documentation(manifest, args.require_column_docs)
    
    # Build report
    report = {
        "total_issues": len(issues),
        "issues": issues,
        "summary": {
            "missing_model_descriptions": len([i for i in issues if i["type"] == "model_description"]),
            "missing_column_descriptions": len([i for i in issues if i["type"] == "column_description"]),
            "missing_pk_tests": len([i for i in issues if i["type"] == "missing_pk_test"]),
        }
    }
    
    # Output report
    if args.output:
        with open(args.output, "w") as f:
            json.dump(report, f, indent=2)
        print(f"📄 Report written to {args.output}")
    
    # Print summary
    print("\n" + "=" * 50)
    print("📚 dbt Documentation Coverage Report")
    print("=" * 50)
    
    if issues:
        print(f"\n❌ Found {len(issues)} documentation issues:\n")
        for issue in issues:
            location = issue["model"]
            if issue["column"]:
                location += f".{issue['column']}"
            print(f"  • {location}: {issue['message']}")
        
        print(f"\nSummary:")
        print(f"  - Missing model descriptions: {report['summary']['missing_model_descriptions']}")
        print(f"  - Missing column descriptions: {report['summary']['missing_column_descriptions']}")
        print(f"  - Missing PK tests: {report['summary']['missing_pk_tests']}")
        
        if args.fail_on_missing:
            sys.exit(1)
    else:
        print("\n✅ All models and columns are properly documented!")
    
    sys.exit(0)


if __name__ == "__main__":
    main()
