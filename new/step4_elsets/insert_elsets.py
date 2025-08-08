#!/usr/bin/env python3
"""
Script to:
1. Read the element sets from upper_surface_sets.inp and lower_surface_sets.inp
2. Create multiple copies with different names and indices
3. Insert these element sets into screw_assembly.inp above the "Surfaces" section
"""

import os
import re

def read_elsets_from_file(file_path):
    """Read the element sets content from the input file."""
    elsets = {}
    current_elset = None
    current_content = []
    
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('**'):
                continue
                
            # Check for Elset definition
            if line.startswith('*Elset, Elset='):
                # If we were reading a previous elset, save it
                if current_elset and current_content:
                    elsets[current_elset] = current_content
                
                # Extract the elset name (e.g., "uppersurface_S1")
                elset_name = line.split('=')[1].strip()
                current_elset = elset_name
                current_content = [line]  # Include the header line
                continue
                
            # Check for other keywords
            if line.startswith('*') and not line.startswith('*Elset'):
                # If we were reading an elset, save it
                if current_elset and current_content:
                    elsets[current_elset] = current_content
                current_elset = None
                current_content = []
                continue
                
            # Add content line to current elset
            if current_elset:
                current_content.append(line)
    
    # Save the last elset if there is one
    if current_elset and current_content:
        elsets[current_elset] = current_content
    
    return elsets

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

def create_indexed_elsets(elsets, template_prefixes, count, fixed_prefixes, surface_type_prefix):
    """Create indexed copies of element sets."""
    all_elsets_content = []
    
    # For each surface type (S1, S2, S3, S4)
    for surface_type in ['S1', 'S2', 'S3', 'S4']:
        elset_key = f"{surface_type_prefix}{surface_type}"
        
        if elset_key not in elsets:
            print(f"Warning: Could not find {elset_key} in the input file")
            continue
            
        elset_content = elsets[elset_key][1:]  # Skip the header line
        
        # Create indexed copies for template prefixes
        for prefix in template_prefixes:
            for i in range(count):
                # Replace X with the index
                name = prefix.replace('X', str(i))
                
                # Create the new elset header
                header = f"*Elset, Elset={name}_{surface_type}"
                
                # Add the header and content
                all_elsets_content.append(header)
                all_elsets_content.extend(elset_content)
                all_elsets_content.append("")  # Add a blank line
        
        # Create copies for fixed prefixes
        for prefix in fixed_prefixes:
            # Create the new elset header
            header = f"*Elset, Elset={prefix}_{surface_type}"
            
            # Add the header and content
            all_elsets_content.append(header)
            all_elsets_content.extend(elset_content)
            all_elsets_content.append("")  # Add a blank line
    
    return all_elsets_content

def insert_elsets_into_assembly(assembly_file, elsets_content):
    """Insert the element sets into the assembly file above the Surfaces section."""
    with open(assembly_file, 'r') as f:
        assembly_lines = f.readlines()
    
    # Find the Surfaces section
    surfaces_index = -1
    for i, line in enumerate(assembly_lines):
        if "Surfaces" in line and "+++" in line:
            surfaces_index = i - 1  # Insert before this line
            break
    
    if surfaces_index == -1:
        print("Error: Could not find 'Surfaces' section in the assembly file.")
        return False
    
    # Insert the element sets at the found position
    elsets_lines = [line + "\n" for line in elsets_content]
    assembly_lines[surfaces_index:surfaces_index] = elsets_lines
    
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
    print(f"Will create {upper_count} copies of each upper indexed element set (0 to {upper_count-1})")
    print(f"Will create {lower_count} copies of each lower indexed element set (0 to {lower_count-1})")
    
    # Process upper surface element sets
    print(f"\nProcessing upper surface element sets...")
    
    # Template prefixes for upper (with X to be replaced by index)
    upper_template_prefixes = [
        "upper_prosthesis_to_analogX",
        "upper_prosthesis_to_headinterfaceX",
        "upper_prosthesis_to_screwheadX"
    ]
    
    # Fixed prefixes for upper (without indices)
    upper_fixed_prefixes = [
        "upper_prosthesis_to_lower_prosthesis_Master",
        "lower_prosthesis_to_upper_prosthesis_Slave"
    ]
    
    print(f"Reading element sets from {upper_surface_file}...")
    upper_elsets = read_elsets_from_file(upper_surface_file)
    
    if not upper_elsets:
        print("Error: Could not find element sets in the upper surface file.")
        return
    
    print(f"Creating indexed upper element sets...")
    upper_elsets_content = create_indexed_elsets(
        upper_elsets, 
        upper_template_prefixes, 
        upper_count, 
        upper_fixed_prefixes,
        "uppersurface_"
    )
    
    # Process lower surface element sets
    print(f"\nProcessing lower surface element sets...")
    
    # Template prefixes for lower (with X to be replaced by index)
    lower_template_prefixes = [
        "lower_prosthesis_to_analogX",
        "lower_prosthesis_to_headinterfaceX",
        "lower_prosthesis_to_screwheadX"
    ]
    
    # Fixed prefixes for lower (without indices)
    lower_fixed_prefixes = [
        "upper_prosthesis_to_lower_prosthesis_Slave",
        "lower_prosthesis_to_upper_prosthesis_Master"
    ]
    
    print(f"Reading element sets from {lower_surface_file}...")
    lower_elsets = read_elsets_from_file(lower_surface_file)
    
    if not lower_elsets:
        print("Error: Could not find element sets in the lower surface file.")
        return
    
    print(f"Creating indexed lower element sets...")
    lower_elsets_content = create_indexed_elsets(
        lower_elsets, 
        lower_template_prefixes, 
        lower_count, 
        lower_fixed_prefixes,
        "lowersurface_"
    )
    
    # Combine all element sets
    all_elsets_content = upper_elsets_content + lower_elsets_content
    
    # Insert all element sets into the assembly file
    print(f"\nInserting all element sets into {assembly_file}...")
    success = insert_elsets_into_assembly(assembly_file, all_elsets_content)
    
    if success:
        print("Successfully inserted element sets into the assembly file.")
        print(f"\nAdded element sets for upper surface (S1-S4):")
        for prefix in upper_template_prefixes:
            for i in range(upper_count):
                name = prefix.replace('X', str(i))
                print(f"  - {name}_S1, {name}_S2, {name}_S3, {name}_S4")
        for prefix in upper_fixed_prefixes:
            print(f"  - {prefix}_S1, {prefix}_S2, {prefix}_S3, {prefix}_S4")
            
        print(f"\nAdded element sets for lower surface (S1-S4):")
        for prefix in lower_template_prefixes:
            for i in range(lower_count):
                name = prefix.replace('X', str(i))
                print(f"  - {name}_S1, {name}_S2, {name}_S3, {name}_S4")
        for prefix in lower_fixed_prefixes:
            print(f"  - {prefix}_S1, {prefix}_S2, {prefix}_S3, {prefix}_S4")
    else:
        print("Failed to insert element sets into the assembly file.")

if __name__ == "__main__":
    main()