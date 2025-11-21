import os
from pathlib import Path

EXCLUDE_DIRS = {'.git', '.venv', 'venv', '__pycache__', 'node_modules', 'data', '.pytest_cache', '.idea', '.vscode'}
EXCLUDE_FILES = {'.pyc', '.pyo', '.pyd', '.so', '.dll', '.dylib'}
CODE_EXTENSIONS = {'.py', '.txt', '.md', '.json', '.sql', '.csv', '.ipynb', '.env', '.gitignore'}

def consolidate_code(root_dir, output_file):
    root_path = Path(root_dir)
    
    with open(output_file, 'w', encoding='utf-8') as out:
        for file_path in sorted(root_path.rglob('*')):
            if file_path.is_file():
                rel_path = file_path.relative_to(root_path)
                
                if any(part in EXCLUDE_DIRS for part in rel_path.parts):
                    continue
                if file_path.suffix in EXCLUDE_FILES:
                    continue
                if file_path.suffix not in CODE_EXTENSIONS:
                    continue
                if file_path.name == output_file.split('/')[-1]:
                    continue
                
                out.write(f"\n{'='*80}\n")
                out.write(f"FILE: {rel_path}\n")
                out.write(f"{'='*80}\n\n")
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        out.write(f.read())
                    out.write("\n")
                except Exception as e:
                    out.write(f"[Error reading file: {e}]\n")

if __name__ == "__main__":
    consolidate_code(".", "consolidated_code.txt")
    print("Code consolidated to consolidated_code.txt")
