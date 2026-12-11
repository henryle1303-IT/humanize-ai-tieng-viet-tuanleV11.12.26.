"""Đồng bộ skill/scripts/humanize_viet với gói gốc và sinh lại tu-khoa.md.
Dùng: python tools/sync_skill.py"""
import shutil, subprocess, sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
dst = R / "skill/scripts/humanize_viet"
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(R / "humanize_viet", dst, ignore=shutil.ignore_patterns("__pycache__", "learned.json"))
subprocess.run([sys.executable, "-m", "humanize_viet", "--export-md", str(R / "skill/tu-khoa.md"), "--min-level", "3"], cwd=R, check=True)
