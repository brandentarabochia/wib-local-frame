#!/usr/bin/env python3
"""
Script to compare two .inp files and identify sections that are in one file but missing from another.
Specifically looks for sections that start with '*' followed by a letter (like *Elset, *Nset, etc.)
"""

import re
import os
import sys
from collections import defaultdict

def extract_sections(file_path):
    """
    Extract all sections that start with '*' from an .inp file.
    Returns a dictionary with section headers as keys.
    """
    sections = defaultdict(list)
    current_section = None
    
    with open(file_path, 'r', errors='ignore') as f:
        for line in f:
            line = line.strip()
            
            # Check if line starts with '*' followed by a letter (a-z or A-Z)
            if line.startswith('*') and len(line) > 1 and line[1].isalpha():
                # This is a new section header
                current_section = line
                sections[current_section] = []
            elif current_section is not None:
                # This is content for the current section
                sections[current_section].append(line)
    
    return sections

def compare_sections(gold_sections, badger_sections):
    """
    Compare sections between gold standard and badger files.
    Returns sections that are in gold but missing from badger.
    """
    missing_sections = {}
    
    for header in gold_sections:
        # If the header doesn't exist in badger, it's missing
        if header not in badger_sections:
            missing_sections[header] = gold_sections[header]
    
    return missing_sections

def write_results(missing_sections, output_file):
    """
    Write the missing sections to an output file.
    """
    with open(output_file, 'w') as f:
        f.write("SECTIONS IN GOLD STANDARD MISSING FROM BADGERV9\n")
        f.write("==============================================\n\n")
        
        if not missing_sections:
            f.write("No missing sections found.\n")
            return
        
        for header, content in missing_sections.items():
            f.write(f"{header}\n")
            # We don't write the content (numbers) as the user mentioned they don't care about them
            f.write("\n")

def main():
    # Check if the correct number of arguments is provided
    if len(sys.argv) != 4:
        print("Usage: python compare_inp_files.py <gold_standard_file> <badger_file> <output_file>")
        sys.exit(1)
    
    gold_file = sys.argv[1]
    badger_file = sys.argv[2]
    output_file = sys.argv[3]
    
    # Check if input files exist
    if not os.path.exists(gold_file):
        print(f"Error: Gold standard file '{gold_file}' does not exist.")
        sys.exit(1)
    
    if not os.path.exists(badger_file):
        print(f"Error: Badger file '{badger_file}' does not exist.")
        sys.exit(1)
    
    print(f"Extracting sections from {gold_file}...")
    gold_sections = extract_sections(gold_file)
    print(f"Found {len(gold_sections)} sections in gold standard file.")
    
    print(f"Extracting sections from {badger_file}...")
    badger_sections = extract_sections(badger_file)
    print(f"Found {len(badger_sections)} sections in badger file.")
    
    print("Comparing sections...")
    missing_sections = compare_sections(gold_sections, badger_sections)
    print(f"Found {len(missing_sections)} sections in gold standard that are missing from badger.")
    
    print(f"Writing results to {output_file}...")
    write_results(missing_sections, output_file)
    print("Done!")

if __name__ == "__main__":
    main()