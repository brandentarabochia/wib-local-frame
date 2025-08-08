#!/usr/bin/env python3

import re
import os

def main():
    # Read the first number from amount.txt
    with open('amount.txt', 'r') as f:
        top_count = int(f.readline().strip())
    
    print(f"Reading {top_count} analogbase sets for mpc_top")
    
    # Initialize dictionaries to store node numbers for each Nset
    analogbase_nodes = {}
    
    # Read screw_assembly.inp line by line to avoid loading the entire file
    analogbase_pattern = re.compile(r'\*Nset, Nset=analogbase(\d+)')
    current_nset = None
    
    with open('screw_assembly.inp', 'r') as f:
        for line in f:
            # Check if this line starts a new Nset
            match = analogbase_pattern.match(line)
            if match:
                # Start collecting for this new Nset
                current_nset = int(match.group(1))
                analogbase_nodes[current_nset] = []
                continue
            
            # If we're currently collecting nodes for an analogbase Nset
            if current_nset is not None:
                # Check if this line starts a new section (indicating end of current Nset)
                if line.startswith('*'):
                    current_nset = None
                else:
                    # Add these nodes to our collection
                    nodes = line.strip().rstrip(',').split(',')
                    analogbase_nodes[current_nset].extend([n.strip() for n in nodes if n.strip()])
    
    # Sort the found Nsets to ensure they're in order
    found_nsets = sorted(analogbase_nodes.keys())
    
    if not found_nsets:
        print("No analogbaseX Nsets found in the file!")
        return
    
    print(f"Found {len(found_nsets)} analogbaseX Nsets")
    
    # Separate into top and bottom sets
    top_nodes = []
    bottom_nodes = []
    
    for i in found_nsets:
        if i < top_count:
            top_nodes.extend(analogbase_nodes[i])
        else:
            bottom_nodes.extend(analogbase_nodes[i])
    
    print(f"Top Nsets: analogbase0-analogbase{top_count-1} ({len(top_nodes)} nodes)")
    print(f"Bottom Nsets: analogbase{top_count}-analogbase{found_nsets[-1]} ({len(bottom_nodes)} nodes)")
    
    # Create the new content to insert
    new_content = "*Nset, Nset=mpc_top\n"
    # Format nodes in groups of 16 per line
    for i in range(0, len(top_nodes), 16):
        new_content += ", ".join(top_nodes[i:i+16])
        if i + 16 < len(top_nodes):
            new_content += ",\n"
        else:
            new_content += "\n"
    
    new_content += "*Nset, Nset=mpc_bottom\n"
    for i in range(0, len(bottom_nodes), 16):
        new_content += ", ".join(bottom_nodes[i:i+16])
        if i + 16 < len(bottom_nodes):
            new_content += ",\n"
        else:
            new_content += "\n"
    
    # Create a new file with our changes
    element_sets_pattern = re.compile(r'^\*\*\s*Element sets \+{5,}$')
    found_marker = False
    buffer = []
    
    with open('screw_assembly.inp', 'r') as infile, open('screw_assembly_with_mpc.inp', 'w') as outfile:
        for line in infile:
            # Check if this line contains the marker pattern
            if not found_marker and "Element sets" in line and "+" in line:
                # We found the marker section, now look for the right place to insert
                if buffer and buffer[-1].strip() == "**":
                    # Insert before the marker line
                    outfile.write(buffer[-1])  # Write the previous "**" line
                    outfile.write(new_content)
                    found_marker = True
                
            # Keep a small buffer of recent lines
            buffer.append(line)
            if len(buffer) > 3:
                outfile.write(buffer.pop(0))
        
        # Write any remaining lines in the buffer
        for line in buffer:
            outfile.write(line)
    
    if not found_marker:
        print("Warning: Could not find the Element sets marker section in the file!")
        print("The new Nsets were not added.")
        return
    
    # Replace the original file
    os.rename('screw_assembly_with_mpc.inp', 'screw_assembly.inp')
    
    print(f"Added mpc_top ({len(top_nodes)} nodes) and mpc_bottom ({len(bottom_nodes)} nodes) to screw_assembly.inp")

if __name__ == "__main__":
    main()