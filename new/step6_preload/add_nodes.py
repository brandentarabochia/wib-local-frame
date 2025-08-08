#!/usr/bin/env python3

def add_nodes_to_inp():
    # Read the amount.txt file to get the third number
    with open('amount.txt', 'r') as f:
        lines = f.readlines()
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
    
    # Write the updated content back to the file
    with open('screw_assembly.inp', 'w') as f:
        f.writelines(updated_lines)
    
    print(f"Successfully added {nodes_to_add} new nodes (numbers {last_node_num+1} to {last_node_num+nodes_to_add})")

if __name__ == "__main__":
    add_nodes_to_inp()