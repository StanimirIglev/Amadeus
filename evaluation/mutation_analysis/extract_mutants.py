import os
import sys

from bs4 import BeautifulSoup


def extract_mutants(input_folder: str, output_folder: str) -> None:
    """Extract mutants from HTML reports and save them as Python files.

    For each HTML file in input_folder, extract the code of the mutant
    and save it as a Python file in output_folder.
    """
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    for filename in os.listdir(input_folder):
        if filename.lower().endswith(".html"):
            html_path = os.path.join(input_folder, filename)

            with open(html_path, encoding="utf-8") as f:
                soup = BeautifulSoup(f, "html.parser")

            mutant_heading = soup.find("h3", string="Mutant")
            if not mutant_heading:
                print(
                    f"Warning: Could not find the 'Mutant' heading in {filename}.",
                )
                continue

            mutant_code_block = mutant_heading.find_next_sibling("pre")
            if not mutant_code_block:
                print(
                    f"Warning: Could not find the mutant code block in {filename}.",
                )
                continue

            mutant_code = mutant_code_block.get_text()

            base_name = os.path.splitext(filename)[0]
            python_filename = base_name + ".py"
            output_path = os.path.join(output_folder, python_filename)

            with open(output_path, "w", encoding="utf-8") as py_file:
                py_file.write(mutant_code)

            print(f"Extracted mutant from {filename} -> {python_filename}")


def main() -> None:
    """Extract mutants from HTML reports and save them as Python files.

    Example Usage:
        python extract_mutants.py /path/to/reports /path/to/output
    """
    if len(sys.argv) < 3:
        print(
            "Usage: python extract_mutants.py <input_folder> <output_folder>",
        )
        sys.exit(1)

    input_folder = sys.argv[1]
    output_folder = sys.argv[2]

    extract_mutants(input_folder, output_folder)


if __name__ == "__main__":
    main()
