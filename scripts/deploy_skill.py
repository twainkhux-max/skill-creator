"""
deploy_skill.py — Triển khai skill vào Antigravity Customization Roots.

Thay thế package_skill.py (Claude .skill ZIP format) bằng cơ chế
directory-based deployment phù hợp với Antigravity auto-discovery.

Usage:
    python -m scripts.deploy_skill <path/to/skill-folder> --target <target_type> [--workspace <path>]

Target types:
    shared      → J:\\.shared\\skills\\<skill-name>\\
    global      → ~/.gemini/config/skills/<skill-name>/
    workspace   → <workspace>/.agent/skills/<skill-name>/
    workspace2  → <workspace>/.agents/skills/<skill-name>/ (Antigravity 2.0 convention)
"""

import argparse
import os
import shutil
import sys
import json
import re
from pathlib import Path

# Import validation from sibling module
try:
    from scripts.quick_validate import validate_skill
except ImportError:
    validate_skill = None


def parse_frontmatter(skill_md_path: str) -> dict:
    """Extract YAML frontmatter from SKILL.md."""
    with open(skill_md_path, "r", encoding="utf-8") as f:
        content = f.read()

    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return {}

    frontmatter = {}
    for line in match.group(1).split("\n"):
        if ":" in line and not line.startswith(" "):
            key, _, value = line.partition(":")
            frontmatter[key.strip()] = value.strip()
    return frontmatter


def validate_skill_structure(skill_path: str) -> tuple[bool, list[str]]:
    """Validate that skill directory has required structure.

    Returns:
        (is_valid, list_of_errors)
    """
    errors = []
    skill_dir = Path(skill_path)

    if not skill_dir.is_dir():
        errors.append(f"Path is not a directory: {skill_path}")
        return False, errors

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        errors.append("Missing required file: SKILL.md")
        return False, errors

    # Parse and validate frontmatter
    frontmatter = parse_frontmatter(str(skill_md))
    if not frontmatter.get("description"):
        errors.append("SKILL.md frontmatter missing required field: 'description'")

    # Run extended validation if available
    if validate_skill:
        try:
            validate_skill(skill_path)
        except Exception as e:
            errors.append(f"Validation error: {e}")

    return len(errors) == 0, errors


def resolve_target(target_type: str, workspace: str = None, skill_name: str = None) -> Path:
    """Resolve deployment target path."""
    if target_type == "shared":
        # Shared across all departments
        base = Path("J:/.shared/skills")
    elif target_type == "global":
        # User-level global
        home = Path.home()
        base = home / ".gemini" / "config" / "skills"
    elif target_type == "workspace":
        if not workspace:
            raise ValueError("--workspace is required for target type 'workspace'")
        base = Path(workspace) / ".agent" / "skills"
    elif target_type == "workspace2":
        if not workspace:
            raise ValueError("--workspace is required for target type 'workspace2'")
        base = Path(workspace) / ".agents" / "skills"
    else:
        raise ValueError(f"Unknown target type: {target_type}")

    return base / skill_name


def deploy(skill_path: str, target: Path, dry_run: bool = False) -> None:
    """Copy skill directory to target location."""
    if dry_run:
        print(f"[DRY RUN] Would copy: {skill_path} → {target}")
        return

    # Create parent directories if needed
    target.parent.mkdir(parents=True, exist_ok=True)

    # Copy skill directory
    if target.exists():
        print(f"⚠️  Target exists, overwriting: {target}")
        shutil.rmtree(target)

    shutil.copytree(
        skill_path,
        target,
        ignore=shutil.ignore_patterns(
            "__pycache__", "*.pyc", ".DS_Store", "node_modules",
            "evals"  # Don't deploy eval data
        ),
    )
    print(f"✅ Skill deployed to: {target}")


def print_next_steps(target: Path, skill_name: str) -> None:
    """Print post-deployment instructions."""
    print("\n" + "=" * 60)
    print("📋 POST-DEPLOYMENT CHECKLIST")
    print("=" * 60)
    print(f"  Skill: {skill_name}")
    print(f"  Location: {target}")
    print()
    print("  Antigravity sẽ tự động phát hiện skill mới.")
    print("  Không cần restart hay cài đặt thêm.")
    print()
    print("  📌 Nhớ chạy component-integrator (Skill Mode) để cập nhật:")
    print("     S1: SKILLS_REGISTRY.md")
    print("     S2: ARCHITECTURE.md (Skills Table + Stats)")
    print("     S3: Agent Frontmatter (nếu skill thuộc agent cụ thể)")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Deploy a skill to Antigravity Customization Roots"
    )
    parser.add_argument(
        "skill_path",
        help="Path to the skill directory containing SKILL.md"
    )
    parser.add_argument(
        "--target",
        choices=["shared", "global", "workspace", "workspace2"],
        default="workspace",
        help="Deployment target type (default: workspace)"
    )
    parser.add_argument(
        "--workspace",
        help="Workspace path (required for 'workspace' and 'workspace2' targets)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be done without making changes"
    )
    parser.add_argument(
        "--skip-validation",
        action="store_true",
        help="Skip skill structure validation"
    )

    args = parser.parse_args()

    skill_path = os.path.abspath(args.skill_path)
    skill_name = os.path.basename(skill_path)

    print(f"🚀 Deploying skill: {skill_name}")
    print(f"   Source: {skill_path}")
    print(f"   Target type: {args.target}")
    print()

    # Step 1: Validate
    if not args.skip_validation:
        print("🔍 Validating skill structure...")
        is_valid, errors = validate_skill_structure(skill_path)
        if not is_valid:
            print("❌ Validation failed:")
            for err in errors:
                print(f"   - {err}")
            sys.exit(1)
        print("✅ Validation passed")
        print()

    # Step 2: Resolve target
    try:
        target = resolve_target(args.target, args.workspace, skill_name)
    except ValueError as e:
        print(f"❌ {e}")
        sys.exit(1)

    # Step 3: Deploy
    deploy(skill_path, target, dry_run=args.dry_run)

    # Step 4: Post-deployment instructions
    if not args.dry_run:
        print_next_steps(target, skill_name)


if __name__ == "__main__":
    main()
