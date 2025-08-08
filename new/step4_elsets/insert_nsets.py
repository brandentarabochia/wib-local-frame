#!/usr/bin/env python3
"""
Script to:
1. Read the node set from upper_surface_sets.inp
2. Create multiple copies with different names and indices
3. Insert these node sets into screw_assembly.inp above the "Element sets" section
"""

import os
import re

def read_nset_from_file(file_path):
    """Read the node set content from the input file."""
    nset_content = []
    reading_nset = False
    
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            
            # Start reading when we find the Nset line
            if line.startswith('*Nset, Nset='):
                reading_nset = True
                # Store the header line
                nset_content.append(line)
                continue
            
            # Stop reading when we hit another keyword or section
            if reading_nset and line.startswith('*'):
                break
            
            # Store the node list lines
            if reading_nset:
                nset_content.append(line)
    
    return nset_content

def read_numbers_from_file(file_path):
    """Read the first and second numbers from the amount.txt file."""
    with open(file_path, 'r') as f:
        lines = f.readlines()
        
    numbers = []
    for i, line in enumerate(lines[:2]):  # Only process first two lines
        try:
            number = int(line.strip())
            numbers.append(number)
        except ValueError:
            print(f"Error: Could not parse number from line {i+1} in {file_path}")
            numbers.append(0)
    
    # If we only have one number, duplicate it
    if len(numbers) == 1:
        numbers.append(numbers[0])
    # If we have no numbers, return zeros
    elif len(numbers) == 0:
        numbers = [0, 0]
        
    return numbers

def create_indexed_nsets(nset_content, template_names, count, fixed_names):
    """Create indexed copies of node sets and add fixed name node sets."""
    all_nsets = []
    
    # Create indexed copies for template names
    for template in template_names:
        for i in range(count):
            # Replace X with the index
            name = template.replace('X', str(i))
            
            # Copy the content but replace the name in the header
            current_nset = []
            for j, line in enumerate(nset_content):
                if j == 0:  # This is the header line
                    current_nset.append(f"*Nset, Nset={name}")
                else:
                    current_nset.append(line)
            
            all_nsets.extend(current_nset)
            # Add a blank line between sets
            all_nsets.append("")
    
    # Add fixed name node sets
    for name in fixed_names:
        current_nset = []
        for j, line in enumerate(nset_content):
            if j == 0:  # This is the header line
                current_nset.append(f"*Nset, Nset={name}")
            else:
                current_nset.append(line)
        
        all_nsets.extend(current_nset)
        # Add a blank line between sets
        all_nsets.append("")
    
    return all_nsets

def insert_nsets_into_assembly(assembly_file, nsets_content):
    """Insert the node sets into the assembly file above the Element sets section."""
    with open(assembly_file, 'r') as f:
        assembly_lines = f.readlines()
    
    # Find the Element sets section
    element_sets_index = -1
    for i, line in enumerate(assembly_lines):
        if "Element sets" in line and "+++" in line:
            element_sets_index = i - 1  # Insert before this line
            break
    
    if element_sets_index == -1:
        print("Error: Could not find 'Element sets' section in the assembly file.")
        return False
    
    # Insert the node sets at the found position
    nsets_lines = [line + "\n" for line in nsets_content]
    assembly_lines[element_sets_index:element_sets_index] = nsets_lines
    
    # Write the modified content back to the file
    with open(assembly_file, 'w') as f:
        f.writelines(assembly_lines)
    
    return True

def main():
    # File paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    upper_surface_file = os.path.join(script_dir, "upper_surface_sets.inp")
    lower_surface_file = os.path.join(script_dir, "lower_surface_sets.inp")
    assembly_file = os.path.join(script_dir, "screw_assembly.inp")
    amount_file = os.path.join(script_dir, "amount.txt")
    
    # Read the numbers of copies from amount.txt
    print(f"Reading amounts from {amount_file}...")
    upper_count, lower_count = read_numbers_from_file(amount_file)
    if upper_count <= 0 or lower_count <= 0:
        print("Error: Invalid counts in amount.txt")
        return
    print(f"Will create {upper_count} copies of each upper indexed node set (0 to {upper_count-1})")
    print(f"Will create {lower_count} copies of each lower indexed node set (0 to {lower_count-1})")
    
    # Process upper surface sets
    print(f"\nProcessing upper surface sets...")
    
    # Template node set names for upper (with X to be replaced by index)
    upper_template_names = [
        "upper_prosthesis_to_analogX",
        "upper_prosthesis_to_headinterfaceX",
        "upper_prosthesis_to_screwheadX"
    ]
    
    # Fixed node set names for upper (without indices)
    upper_fixed_names = [
        "upper_prosthesis_to_lower_prosthesis_Master",
        "lower_prosthesis_to_upper_prosthesis_Slave"
    ]
    
    print(f"Reading node set from {upper_surface_file}...")
    upper_nset_content = read_nset_from_file(upper_surface_file)
    
    if not upper_nset_content:
        print("Error: Could not find node set in the upper surface file.")
        return
    
    print(f"Creating indexed upper node sets...")
    upper_nsets = create_indexed_nsets(upper_nset_content, upper_template_names, upper_count, upper_fixed_names)
    
    # Process lower surface sets
    print(f"\nProcessing lower surface sets...")
    
    # Template node set names for lower (with X to be replaced by index)
    lower_template_names = [
        "lower_prosthesis_to_analogX",
        "lower_prosthesis_to_headinterfaceX",
        "lower_prosthesis_to_screwheadX"
    ]
    
    # Fixed node set names for lower (without indices)
    lower_fixed_names = [
        "upper_prosthesis_to_lower_prosthesis_Slave",
        "lower_prosthesis_to_upper_prosthesis_Master"
    ]
    
    print(f"Reading node set from {lower_surface_file}...")
    lower_nset_content = read_nset_from_file(lower_surface_file)
    
    if not lower_nset_content:
        print("Error: Could not find node set in the lower surface file.")
        return
    
    print(f"Creating indexed lower node sets...")
    lower_nsets = create_indexed_nsets(lower_nset_content, lower_template_names, lower_count, lower_fixed_names)
    
    # Combine all node sets
    all_nsets = upper_nsets + lower_nsets
    
    # Insert all node sets into the assembly file
    print(f"\nInserting all node sets into {assembly_file}...")
    success = insert_nsets_into_assembly(assembly_file, all_nsets)
    
    if success:
        print("Successfully inserted node sets into the assembly file.")
        print(f"\nAdded {upper_count} copies of each of these upper node sets (indexed 0 to {upper_count-1}):")
        for name in upper_template_names:
            print(f"  - {name.replace('X', '0-{}'.format(upper_count-1))}")
        print("Added these fixed upper node sets:")
        for name in upper_fixed_names:
            print(f"  - {name}")
            
        print(f"\nAdded {lower_count} copies of each of these lower node sets (indexed 0 to {lower_count-1}):")
        for name in lower_template_names:
            print(f"  - {name.replace('X', '0-{}'.format(lower_count-1))}")
        print("Added these fixed lower node sets:")
        for name in lower_fixed_names:
            print(f"  - {name}")
    else:
        print("Failed to insert node sets into the assembly file.")

if __name__ == "__main__":
    main()