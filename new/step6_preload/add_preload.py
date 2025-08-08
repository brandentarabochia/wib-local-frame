#!/usr/bin/env python3

def add_preload_to_inp():
    # Read the amount.txt file to get all three numbers
    with open('amount.txt', 'r') as f:
        lines = f.readlines()
        first_number = int(lines[0].strip())
        second_number = int(lines[1].strip())
        third_number = int(lines[2].strip())
    
    # Calculate total nodes to add: 4 + third_number
    nodes_to_add = 4 + third_number
    print(f"Adding {nodes_to_add} nodes with coordinates (0, 0, 0)")
    
    # Process the inp file
    with open('screw_assembly.inp', 'r') as f:
        lines = f.readlines()
    
    # Find the *NODE section
    node_section_start = None
    for i, line in enumerate(lines):
        if line.strip() == '*NODE':
            node_section_start = i
            break
    
    if node_section_start is None:
        print("Error: *NODE section not found in the file")
        return
    
    # Find the end of the node section and the last node number
    last_node_num = 0
    node_section_end = None
    
    for i in range(node_section_start + 1, len(lines)):
        line = lines[i].strip()
        
        # Skip empty lines
        if not line:
            continue
            
        # If we hit another section marker (starts with *), we've reached the end
        if line.startswith('*') and line != '*NODE':
            node_section_end = i
            break
            
        # Parse node number from the line
        try:
            node_num = int(line.split(',')[0])
            if node_num > last_node_num:
                last_node_num = node_num
        except (ValueError, IndexError):
            # Skip lines that don't contain valid node definitions
            pass
    
    if node_section_end is None:
        print("Warning: Could not find the end of the *NODE section, assuming it's the end of the file")
        node_section_end = len(lines)
    
    print(f"Last node number found: {last_node_num}")
    
    # Create new nodes
    new_nodes = []
    for i in range(1, nodes_to_add + 1):
        new_node_num = last_node_num + i
        new_nodes.append(f"{new_node_num},  0.0,  0.0,  0.0")
    
    # Insert the new nodes at the end of the node section
    updated_lines = lines[:node_section_end]
    updated_lines.extend([node + '\n' for node in new_nodes])
    updated_lines.extend(lines[node_section_end:])
    
    # Find the "** Element sets" section to add the *Nset sections before it
    element_sets_start = None
    for i, line in enumerate(updated_lines):
        if "** Element sets" in line:
            element_sets_start = i
            break
    
    if element_sets_start is None:
        print("Warning: Could not find the '** Element sets' section, adding *Nset sections at the end of the file")
        element_sets_start = len(updated_lines)
    
    # Create the *Nset sections using the first 4 new node numbers
    nset_lines = [
        "\n",
        "*Nset, Nset=Ref_Bottom_ref\n",
        f"{last_node_num + 1}\n",
        "*Nset, Nset=Ref_Bottom_rot\n",
        f"{last_node_num + 2}\n",
        "*Nset, Nset=Ref_Top_ref\n",
        f"{last_node_num + 3}\n",
        "*Nset, Nset=Ref_Top_rot\n",
        f"{last_node_num + 4}\n",
        "\n"
    ]
    
    # Insert the *Nset sections before the "** Element sets" section
    final_lines = updated_lines[:element_sets_start]
    final_lines.extend(nset_lines)
    final_lines.extend(updated_lines[element_sets_start:])
    
    # Find the "** Surfaces" section to add the *Elset sections before it
    surfaces_start = None
    for i, line in enumerate(final_lines):
        if "** Surfaces" in line:
            surfaces_start = i
            break
    
    if surfaces_start is None:
        print("Warning: Could not find the '** Surfaces' section, adding *Elset sections at the end of the file")
        surfaces_start = len(final_lines)
    
    # Create the *Elset sections
    elset_lines = ["\n"]
    
    # Add the prosthetic Elset
    elset_lines.append("*Elset, Elset=prosthetic\n")
    elset_lines.append("lower_prosthesis, \n")
    elset_lines.append("upper_prosthesis\n")
    elset_lines.append("\n")
    
    # Add the ti Elset with X indices from 0 to (third_number - 1)
    elset_lines.append("*Elset, Elset=ti\n")
    
    # Add screwheadX, screwshaftX, upperanalogX for each index
    for i in range(third_number):
        if i == third_number - 1:  # Last item doesn't need a comma
            elset_lines.append(f"screwhead{i}, \n")
            elset_lines.append(f"screwshaft{i}, \n")
            elset_lines.append(f"upperanalog{i}\n")
        else:
            elset_lines.append(f"screwhead{i}, \n")
            elset_lines.append(f"screwshaft{i}, \n")
            elset_lines.append(f"upperanalog{i}, \n")
    
    elset_lines.append("\n")
    
    # Insert the *Elset sections before the "** Surfaces" section
    final_updated_lines = final_lines[:surfaces_start]
    final_updated_lines.extend(elset_lines)
    final_updated_lines.extend(final_lines[surfaces_start:])
    
    # Find the "** Pre-tension sections" section to add the *Pre-tension section entries
    pretension_start = None
    for i, line in enumerate(final_updated_lines):
        if "** Pre-tension sections" in line:
            pretension_start = i
            break
    
    if pretension_start is None:
        print("Warning: Could not find the '** Pre-tension sections' section, adding *Pre-tension section entries at the end of the file")
        pretension_start = len(final_updated_lines)
    
    # Create the *Pre-tension section entries
    pretension_lines = ["\n"]
    
    # Add *Pre-tension section entries for each index, skipping the first 4 nodes
    # The first 4 nodes are used for the *Nset sections
    # We'll use the remaining nodes for the *Pre-tension section entries
    for i in range(third_number):
        # Calculate the node number: last_node_num + 4 (skip first 4) + 1 (1-based) + i
        node_num = last_node_num + 4 + 1 + i
        pretension_lines.append(f"*Pre-tension section, Surface=headcontact{i}, Node={node_num}\n")
    
    pretension_lines.append("\n")
    
    # Insert the *Pre-tension section entries after the "** Pre-tension sections" section
    final_pretension_lines = final_updated_lines[:pretension_start + 1]  # Include the section header
    final_pretension_lines.extend(pretension_lines)
    final_pretension_lines.extend(final_updated_lines[pretension_start + 1:])
    
    # Find the "** Contact pairs" section to add the *Contact pair entries
    contact_pairs_start = None
    for i, line in enumerate(final_pretension_lines):
        if "** Contact pairs" in line:
            contact_pairs_start = i
            break
    
    if contact_pairs_start is None:
        print("Warning: Could not find the '** Contact pairs' section, adding *Contact pair entries at the end of the file")
        contact_pairs_start = len(final_pretension_lines)
    
    # Create the *Contact pair entries
    contact_pair_lines = ["\n"]
    
    # Add the fixed entry first
    contact_pair_lines.append("*Contact pair, Interaction=Surface_Interaction-1, Type=Surface to surface\n")
    contact_pair_lines.append("lower_prosthesis_to_upper_prosthesis_Slave, lower_prosthesis_to_upper_prosthesis_Master\n")
    contact_pair_lines.append("\n")
    
    # Add headinterface entries for the upper prosthesis
    for y in range(first_number):
        contact_pair_lines.append("*Contact pair, Interaction=Surface_Interaction-1, Type=Surface to surface\n")
        contact_pair_lines.append(f"headinterface{y}, upper_prosthesis_to_screwhead{y}\n")
        contact_pair_lines.append("\n")
    
    # Add headinterface entries for the lower prosthesis
    for y in range(second_number):
        x = first_number + y  # X starts after the last upper prosthesis index
        contact_pair_lines.append("*Contact pair, Interaction=Surface_Interaction-1, Type=Surface to surface\n")
        contact_pair_lines.append(f"headinterface{x}, lower_prosthesis_to_screwhead{y}\n")
        contact_pair_lines.append("\n")
    
    # Add analogmount entries for the upper prosthesis
    for y in range(first_number):
        contact_pair_lines.append("*Contact pair, Interaction=Surface_Interaction-1, Type=Surface to surface\n")
        contact_pair_lines.append(f"analogmount{y}, upper_prosthesis_to_analog{y}\n")
        contact_pair_lines.append("\n")
    
    # Add analogmount entries for the lower prosthesis
    for y in range(second_number):
        x = first_number + y  # X starts after the last upper prosthesis index
        contact_pair_lines.append("*Contact pair, Interaction=Surface_Interaction-1, Type=Surface to surface\n")
        contact_pair_lines.append(f"analogmount{x}, lower_prosthesis_to_analog{y}\n")
        contact_pair_lines.append("\n")
    
    # Insert the *Contact pair entries after the "** Contact pairs" section
    final_contact_pair_lines = final_pretension_lines[:contact_pairs_start + 1]  # Include the section header
    final_contact_pair_lines.extend(contact_pair_lines)
    final_contact_pair_lines.extend(final_pretension_lines[contact_pairs_start + 1:])
    
    # Find the "*Boundary, op=New" and "** Name: Bottom_Fix" sections
    boundary_start = None
    bottom_fix_start = None
    
    for i in range(len(final_contact_pair_lines) - 1):  # -1 to avoid index out of range
        line = final_contact_pair_lines[i].strip()
        next_line = final_contact_pair_lines[i + 1].strip() if i + 1 < len(final_contact_pair_lines) else ""
        
        if line == "*Boundary, op=New" and next_line == "** Name: Bottom_Fix":
            boundary_start = i
            bottom_fix_start = i + 1
            break
    
    if boundary_start is None or bottom_fix_start is None:
        print("Warning: Could not find '*Boundary, op=New' and '** Name: Bottom_Fix' sections, adding boundary conditions at the end of the file")
        # Add the boundary conditions at the end of the file
        boundary_lines = [
            "\n",
            "*Boundary, op=New\n",
            "** Name: Bottom_Fix\n",
            f"{last_node_num + 1}, 1, 3, 0\n",
            f"{last_node_num + 2}, 1, 3, 0\n",
            "** Name: Top_Fix\n",
            "*Boundary\n",
            f"{last_node_num + 3}, 1, 3, 0\n",
            f"{last_node_num + 4}, 1, 3, 0\n",
            "\n"
        ]
        final_boundary_lines = final_contact_pair_lines
        final_boundary_lines.extend(boundary_lines)
    else:
        # Insert the boundary conditions after "** Name: Bottom_Fix"
        boundary_lines = [
            f"{last_node_num + 1}, 1, 3, 0\n",
            f"{last_node_num + 2}, 1, 3, 0\n",
            "** Name: Top_Fix\n",
            "*Boundary\n",
            f"{last_node_num + 3}, 1, 3, 0\n",
            f"{last_node_num + 4}, 1, 3, 0\n",
            "\n"
        ]
        
        # Find the next section after "** Name: Bottom_Fix"
        next_section_start = None
        for i in range(bottom_fix_start + 1, len(final_contact_pair_lines)):
            line = final_contact_pair_lines[i].strip()
            if line.startswith("**") and not line == "** Name: Bottom_Fix":
                next_section_start = i
                break
            if line.startswith("*") and not line == "*Boundary, op=New" and not line == "*Boundary":
                next_section_start = i
                break
        
        if next_section_start is None:
            # If no next section is found, add at the end
            final_boundary_lines = final_contact_pair_lines[:bottom_fix_start + 1]  # Include "** Name: Bottom_Fix"
            final_boundary_lines.extend(boundary_lines)
            final_boundary_lines.extend(final_contact_pair_lines[bottom_fix_start + 1:])
        else:
            # Insert before the next section
            final_boundary_lines = final_contact_pair_lines[:bottom_fix_start + 1]  # Include "** Name: Bottom_Fix"
            final_boundary_lines.extend(boundary_lines)
            final_boundary_lines.extend(final_contact_pair_lines[next_section_start:])
    
    # Find the "** Loads" section to add the load entries
    loads_start = None
    for i, line in enumerate(final_boundary_lines):
        if "** Loads" in line:
            loads_start = i
            break
    
    if loads_start is None:
        print("Warning: Could not find the '** Loads' section, adding load entries at the end of the file")
        loads_start = len(final_boundary_lines)
        # Add the loads header if it doesn't exist
        final_boundary_lines.append("\n**\n")
        final_boundary_lines.append("** Loads +++++++++++++++++++++++++++++++++++++++++++++++++++\n")
        final_boundary_lines.append("**\n")
        loads_start = len(final_boundary_lines)
    
    # Create the load entries
    load_lines = [
        "\n",
        "*Cload, op=New\n",
        "*Dload, op=New\n",
        "\n"
    ]
    
    # Add load entries for each node (skipping the first 4)
    for i in range(third_number):
        # Calculate the node number: last_node_num + 4 (skip first 4) + 1 (1-based) + i
        node_num = last_node_num + 4 + 1 + i
        # Index starts at 1
        index = i + 1
        load_lines.append(f"* Name: Pre-tension-{index}\n")
        load_lines.append("*Cload\n")
        load_lines.append(f"{node_num}, 1, 303\n")
        load_lines.append("\n")
    
    # Insert the load entries after the "** Loads" section
    final_load_lines = final_boundary_lines[:loads_start + 1]  # Include the section header
    final_load_lines.extend(load_lines)
    final_load_lines.extend(final_boundary_lines[loads_start + 1:])
    
    # Find the "** Constraints" section to add the tie constraints
    constraints_start = None
    for i, line in enumerate(final_load_lines):
        if "** Constraints" in line:
            constraints_start = i
            break
    
    if constraints_start is None:
        print("Warning: Could not find the '** Constraints' section, adding tie constraints at the end of the file")
        constraints_start = len(final_load_lines)
        # Add the constraints header if it doesn't exist
        final_load_lines.append("\n**\n")
        final_load_lines.append("** Constraints +++++++++++++++++++++++++++++++++++++++++++++\n")
        final_load_lines.append("**\n")
        constraints_start = len(final_load_lines)
    
    # Create the tie constraint entries
    tie_lines = ["\n"]
    
    # Add tie constraint entries for each index from 0 to (third_number - 1)
    for i in range(third_number):
        tie_lines.append(f"*Tie, Name=analog{i}_to_screwshaft{i}, Position tolerance=0.22, Adjust=No\n")
        tie_lines.append(f"threads{i}, analogthread{i}\n")
        tie_lines.append("\n")
    
    # Insert the tie constraint entries after the "** Constraints" section
    final_constraint_lines = final_load_lines[:constraints_start + 1]  # Include the section header
    final_constraint_lines.extend(tie_lines)
    final_constraint_lines.extend(final_load_lines[constraints_start + 1:])
    
    # Write the updated content back to the file
    with open('screw_assembly.inp', 'w') as f:
        f.writelines(final_constraint_lines)
    
    print(f"Successfully added {nodes_to_add} new nodes (numbers {last_node_num+1} to {last_node_num+nodes_to_add})")
    print(f"Added *Nset sections for nodes {last_node_num+1} to {last_node_num+4}")
    print(f"Added *Elset sections for prosthetic and ti (with {third_number} indices)")
    print(f"Added *Pre-tension section entries for nodes {last_node_num+5} to {last_node_num+4+third_number}")
    print(f"Added *Contact pair entries for upper prosthesis (indices 0-{first_number-1}) and lower prosthesis (indices {first_number}-{first_number+second_number-1})")
    print(f"Added boundary conditions for Bottom_Fix (nodes {last_node_num+1}, {last_node_num+2}) and Top_Fix (nodes {last_node_num+3}, {last_node_num+4})")
    print(f"Added load entries for nodes {last_node_num+5} to {last_node_num+4+third_number}")
    print(f"Added tie constraints for indices 0 to {third_number-1}")

if __name__ == "__main__":
    add_preload_to_inp()