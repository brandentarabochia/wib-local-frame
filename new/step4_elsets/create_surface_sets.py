#!/usr/bin/env python3
"""
Script to process upper_renumbered.inp and create:
1. A *Nset containing all nodes of the upper part
2. Four *Elset definitions for the outer surfaces of tetrahedral elements:
   - uppersurface_S1: the 1-2-3 face
   - uppersurface_S2: the 1-4-2 face
   - uppersurface_S3: the 2-4-3 face
   - uppersurface_S4: the 3-4-1 face

For CalculiX/ABAQUS, the faces of a C3D4 tetrahedral element are defined as:
- S1: nodes 1-2-3
- S2: nodes 1-4-2
- S3: nodes 2-4-3
- S4: nodes 3-4-1
"""

import os
from collections import defaultdict

def read_inp_file(file_path):
    """Read the input file and extract nodes and elements."""
    nodes = set()
    elements = []
    
    reading_nodes = False
    reading_elements = False
    
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('**'):
                continue
                
            # Check for node section
            if line.startswith('*NODE'):
                reading_nodes = True
                reading_elements = False
                continue
                
            # Check for element section
            if line.startswith('*ELEMENT'):
                reading_nodes = False
                reading_elements = True
                continue
                
            # Check for other keywords
            if line.startswith('*'):
                reading_nodes = False
                reading_elements = False
                continue
                
            # Process nodes
            if reading_nodes:
                parts = line.split(',')
                node_id = int(parts[0])
                nodes.add(node_id)
                
            # Process elements
            if reading_elements:
                parts = line.split(',')
                element_id = int(parts[0])
                # For C3D4 elements, we have 4 nodes
                node_ids = [int(parts[i].strip()) for i in range(1, 5)]
                elements.append((element_id, node_ids))
    
    return nodes, elements

def identify_external_faces(elements):
    """Identify external faces of the tetrahedral elements."""
    # A face is defined by its sorted node IDs
    face_count = defaultdict(int)
    face_elements = defaultdict(list)
    
    # For each element, generate its 4 faces
    for element_id, nodes in elements:
        # C3D4 element has 4 nodes and 4 faces
        n1, n2, n3, n4 = nodes
        
        # Define the 4 faces according to CalculiX/ABAQUS convention
        # S1: nodes 1-2-3
        face1 = tuple(sorted([n1, n2, n3]))
        # S2: nodes 1-4-2
        face2 = tuple(sorted([n1, n4, n2]))
        # S3: nodes 2-4-3
        face3 = tuple(sorted([n2, n4, n3]))
        # S4: nodes 3-4-1
        face4 = tuple(sorted([n3, n4, n1]))
        
        # Count occurrences of each face
        for face_type, face in [('S1', face1), ('S2', face2), ('S3', face3), ('S4', face4)]:
            face_count[face] += 1
            face_elements[face].append((element_id, face_type))
    
    # External faces appear only once in the model
    external_faces = {face: elements for face, count in face_count.items() if count == 1}
    
    # Group external faces by face type (S1, S2, S3, S4)
    face_sets = defaultdict(list)
    for face, elements_info in external_faces.items():
        for element_id, face_type in face_elements[face]:
            face_sets[face_type].append(element_id)
    
    return face_sets

def process_file(input_file, output_file, prefix):
    """Process an input file and create the corresponding output file."""
    # Ensure we're in the right directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(script_dir, input_file)
    output_path = os.path.join(script_dir, output_file)
    
    print(f"Processing {input_path}...")
    
    # Read nodes and elements from the input file
    nodes, elements = read_inp_file(input_path)
    print(f"Found {len(nodes)} nodes and {len(elements)} elements")
    
    # Identify external faces
    face_sets = identify_external_faces(elements)
    print(f"Identified external faces: S1={len(face_sets.get('S1', []))}, "
          f"S2={len(face_sets.get('S2', []))}, "
          f"S3={len(face_sets.get('S3', []))}, "
          f"S4={len(face_sets.get('S4', []))}")
    
    # Modify the write_sets_to_file function to use the correct prefix
    with open(output_path, 'w') as f:
        # Write node set
        f.write(f"*Nset, Nset={prefix}_nodes\n")
        
        # Write nodes in groups of 16 per line with trailing comma
        node_list = sorted(list(nodes))
        for i in range(0, len(node_list), 16):
            line_nodes = node_list[i:i+16]
            f.write(', '.join(str(node) for node in line_nodes) + ', \n')
        
        # Write element sets for each face type
        for face_type in ['S1', 'S2', 'S3', 'S4']:
            if face_type in face_sets and face_sets[face_type]:
                f.write(f"\n*Elset, Elset={prefix}surface_{face_type}\n")
                
                # Write elements in groups of 16 per line with trailing comma
                elements = sorted(face_sets[face_type])
                for i in range(0, len(elements), 16):
                    line_elements = elements[i:i+16]
                    f.write(', '.join(str(elem) for elem in line_elements) + ', \n')
    
    print(f"Wrote sets to {output_path}")
    return len(nodes), len(elements), {k: len(v) for k, v in face_sets.items()}

def main():
    # Process upper part
    upper_input = "upper_renumbered.inp"
    upper_output = "upper_surface_sets.inp"
    upper_stats = process_file(upper_input, upper_output, "upper")
    
    # Process lower part
    lower_input = "lower_renumbered.inp"
    lower_output = "lower_surface_sets.inp"
    lower_stats = process_file(lower_input, lower_output, "lower")
    
    print("\nThe script has created:")
    print(f"1. Node sets containing all nodes of the parts:")
    print(f"   - *Nset, Nset=upper_nodes ({upper_stats[0]} nodes)")
    print(f"   - *Nset, Nset=lower_nodes ({lower_stats[0]} nodes)")
    print(f"2. Element sets for the external faces of the tetrahedral elements:")
    print(f"   - *Elset, Elset=uppersurface_S1 (face 1-2-3): {upper_stats[2].get('S1', 0)} elements")
    print(f"   - *Elset, Elset=uppersurface_S2 (face 1-4-2): {upper_stats[2].get('S2', 0)} elements")
    print(f"   - *Elset, Elset=uppersurface_S3 (face 2-4-3): {upper_stats[2].get('S3', 0)} elements")
    print(f"   - *Elset, Elset=uppersurface_S4 (face 3-4-1): {upper_stats[2].get('S4', 0)} elements")
    print(f"   - *Elset, Elset=lowersurface_S1 (face 1-2-3): {lower_stats[2].get('S1', 0)} elements")
    print(f"   - *Elset, Elset=lowersurface_S2 (face 1-4-2): {lower_stats[2].get('S2', 0)} elements")
    print(f"   - *Elset, Elset=lowersurface_S3 (face 2-4-3): {lower_stats[2].get('S3', 0)} elements")
    print(f"   - *Elset, Elset=lowersurface_S4 (face 3-4-1): {lower_stats[2].get('S4', 0)} elements")

if __name__ == "__main__":
    main()