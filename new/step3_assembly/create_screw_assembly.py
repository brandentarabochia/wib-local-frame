"""
This file takes the outputUpper.inp, outputLower.inp, and screwanalog_centered_modified.inp and combines them to one screw_assembly.inp. 
The screwanalog_centered_modified.inp is just screwanalog_centered.inp from the step2 but with a Nset defined using prepo max to calc normals
"""

import os
import numpy as np
import glob
import re

def read_template(filename):
    with open(filename, 'r') as f:
        return f.read()

def read_nodes_section(filename):
    nodes_section = []
    in_nodes_section = False
    
    with open(filename, 'r') as f:
        for line in f:
            if line.strip().upper() == '*NODE':
                in_nodes_section = True
                nodes_section.append(line)
            elif in_nodes_section and line.strip().startswith('*'):
                in_nodes_section = False
            elif in_nodes_section:
                nodes_section.append(line)
    
    return nodes_section

def read_elements_section(filename):
    elements_section = []
    in_elements_section = False
    
    with open(filename, 'r') as f:
        for line in f:
            if line.strip().upper().startswith('*ELEMENT'):
                in_elements_section = True
                elements_section.append(line)
            elif in_elements_section and line.strip().startswith('*') and not line.strip().upper().startswith('*ELEMENT'):
                in_elements_section = False
            elif in_elements_section:
                elements_section.append(line)
    
    return elements_section

def read_node_sets_section(filename):
    node_sets_section = []
    in_node_sets_section = False
    
    with open(filename, 'r') as f:
        for line in f:
            if line.strip().upper().startswith('*NSET'):
                in_node_sets_section = True
                node_sets_section.append(line)
            elif in_node_sets_section and line.strip().startswith('*') and not line.strip().upper().startswith('*NSET'):
                in_node_sets_section = False
            elif in_node_sets_section:
                node_sets_section.append(line)
    
    return node_sets_section

def read_element_sets_section(filename):
    element_sets_section = []
    in_element_sets_section = False
    
    with open(filename, 'r') as f:
        for line in f:
            if line.strip().upper().startswith('*ELSET'):
                in_element_sets_section = True
                element_sets_section.append(line)
            elif in_element_sets_section and line.strip().startswith('*') and not line.strip().upper().startswith('*ELSET'):
                in_element_sets_section = False
            elif in_element_sets_section:
                element_sets_section.append(line)
    
    return element_sets_section

def renumber_nodes(nodes_section, start_id):
    new_nodes_section = []
    node_id_map = {}
    next_id = start_id
    
    for line in nodes_section:
        if line.strip().startswith('*'):
            new_nodes_section.append(line)
            continue
        
        parts = line.strip().split(',')
        if len(parts) >= 4:
            try:
                old_id = int(parts[0])
                node_id_map[old_id] = next_id
                new_line = f"{next_id}, {parts[1]}, {parts[2]}, {parts[3]}\n"
                new_nodes_section.append(new_line)
                next_id += 1
            except ValueError:
                new_nodes_section.append(line)
        else:
            new_nodes_section.append(line)
    
    return new_nodes_section, node_id_map, next_id

def renumber_elements(elements_section, node_id_map, start_id, filename=""):
    new_elements_section = []
    element_id_map = {}
    next_id = start_id
    
    for line in elements_section:
        if line.strip().startswith('*'):
            if "ELSET=Volume0" in line.upper() or "ELSET=VOLUME0" in line.upper():
                if "upper" in filename.lower():
                    line = line.replace("Volume0", "upper_prosthesis").replace("VOLUME0", "upper_prosthesis")
                    line = line.replace("Elset=Volume0", "Elset=upper_prosthesis").replace("ELSET=VOLUME0", "ELSET=upper_prosthesis")
                else:
                    line = line.replace("Volume0", "lower_prosthesis").replace("VOLUME0", "lower_prosthesis")
                    line = line.replace("Elset=Volume0", "Elset=lower_prosthesis").replace("ELSET=VOLUME0", "ELSET=lower_prosthesis")
            new_elements_section.append(line)
            continue
        
        parts = line.strip().split(',')
        if len(parts) >= 2:
            try:
                old_id = int(parts[0])
                element_id_map[old_id] = next_id
                
                # Update node references
                new_parts = [str(next_id)]
                for i in range(1, len(parts)):
                    node_id = int(parts[i])
                    if node_id in node_id_map:
                        new_parts.append(str(node_id_map[node_id]))
                    else:
                        new_parts.append(str(node_id))
                
                new_line = ", ".join(new_parts) + "\n"
                new_elements_section.append(new_line)
                next_id += 1
            except ValueError:
                new_elements_section.append(line)
        else:
            new_elements_section.append(line)
    
    return new_elements_section, element_id_map, next_id

def renumber_node_sets(node_sets_section, node_id_map):
    new_node_sets_section = []
    
    for line in node_sets_section:
        if line.strip().startswith('*'):
            new_node_sets_section.append(line)
            continue
        
        parts = line.strip().split(',')
        new_parts = []
        
        for part in parts:
            try:
                node_id = int(part.strip())
                if node_id in node_id_map:
                    new_parts.append(str(node_id_map[node_id]))
                else:
                    new_parts.append(part.strip())
            except ValueError:
                new_parts.append(part.strip())
        
        new_line = ", ".join(new_parts) + "\n"
        new_node_sets_section.append(new_line)
    
    return new_node_sets_section

def renumber_element_sets(element_sets_section, element_id_map, filename=""):
    new_element_sets_section = []
    
    for line in element_sets_section:
        if line.strip().startswith('*'):
            if "ELSET=Volume0" in line.upper() or "ELSET=VOLUME0" in line.upper():
                if "upper" in filename.lower():
                    line = line.replace("Volume0", "upper_prosthesis").replace("VOLUME0", "upper_prosthesis")
                    line = line.replace("Elset=Volume0", "Elset=upper_prosthesis").replace("ELSET=VOLUME0", "ELSET=upper_prosthesis")
                else:
                    line = line.replace("Volume0", "lower_prosthesis").replace("VOLUME0", "lower_prosthesis")
                    line = line.replace("Elset=Volume0", "Elset=lower_prosthesis").replace("ELSET=VOLUME0", "ELSET=lower_prosthesis")
            new_element_sets_section.append(line)
            continue
        
        parts = line.strip().split(',')
        new_parts = []
        
        for part in parts:
            try:
                elem_id = int(part.strip())
                if elem_id in element_id_map:
                    new_parts.append(str(element_id_map[elem_id]))
                else:
                    new_parts.append(part.strip())
            except ValueError:
                new_parts.append(part.strip())
        
        new_line = ", ".join(new_parts) + "\n"
        new_element_sets_section.append(new_line)
    
    return new_element_sets_section

def read_center_files(folder_path):
    centers = []
    
    # Get all CENTER*.csv files in the folder
    center_files = sorted(glob.glob(os.path.join(folder_path, "CENTER*.csv")))
    
    for file_path in center_files:
        with open(file_path, 'r') as f:
            lines = f.readlines()
            
            if len(lines) >= 3:
                x = float(lines[0].strip())
                y = float(lines[1].strip())
                z = float(lines[2].strip())
                centers.append((x, y, z))

    
    return centers

def read_mua_files(folder_path):
    mua_points_list = []
    
    # Get all MUA*.csv files in the folder
    mua_files = sorted(glob.glob(os.path.join(folder_path, "MUA*.csv")))
    
    for file_path in mua_files:
        mua_points = []
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if ',' in line:
                    parts = line.split(',')
                    if len(parts) >= 3:
                        try:
                            x = float(parts[0])
                            y = float(parts[1])
                            z = float(parts[2])
                            mua_points.append((x, y, z))
                        except ValueError:
                            pass
        
        if mua_points:
            mua_points_list.append(mua_points)
    
    return mua_points_list

def calculate_mua_normal(mua_points):
    return fit_plane_to_points(mua_points)

def fit_plane_to_points(points):

    points = np.array(points)
    centroid = np.mean(points, axis=0)
    centered_points = points - centroid
    
    cov = np.dot(centered_points.T, centered_points)
    u, s, vh = np.linalg.svd(cov)
    
    normal = u[:, -1]
    
    if normal[2] < 0:
        normal = -normal

    plane_normal = normal / np.linalg.norm(normal)
    
    return plane_normal

def calculate_rotation_matrix(source_normal, target_normal):

    source_normal = np.array(source_normal)
    target_normal = np.array(target_normal)
    
    # normalize
    source_normal = source_normal / np.linalg.norm(source_normal)
    target_normal = target_normal / np.linalg.norm(target_normal)
    
    cross_product = np.cross(source_normal, target_normal)
    dot_product = np.dot(source_normal, target_normal)
    
    # rotation
    cross_norm = np.linalg.norm(cross_product)
    if cross_norm < 1e-10:
        return np.eye(3)
    
    axis = cross_product / cross_norm
    angle = np.arccos(np.clip(dot_product, -1.0, 1.0))
    
    K = np.array([[0, -axis[2], axis[1]],[axis[2], 0, -axis[0]],[-axis[1], axis[0], 0]])
    
    R = np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)
    return R

def transform_nodes_section(nodes_section, rotation_matrix, translation):

    new_nodes_section = []
    
    for line in nodes_section:
        if line.strip().startswith('*'):
            new_nodes_section.append(line)
            continue
        
        parts = line.strip().split(',')
        if len(parts) >= 4:
            try:
                node_id = int(parts[0])
                x = float(parts[1])
                y = float(parts[2])
                z = float(parts[3])
                
                # rotation
                rotated = rotation_matrix @ np.array([x, y, z])
                
                # translation
                new_x = rotated[0] + translation[0]
                new_y = rotated[1] + translation[1]
                new_z = rotated[2] + translation[2]
                
                new_line = f"{node_id}, {new_x}, {new_y}, {new_z}\n"
                new_nodes_section.append(new_line)
            except ValueError:
                new_nodes_section.append(line)
        else:
            new_nodes_section.append(line)
    
    return new_nodes_section

def get_node_set_center(nodes_section, node_set_name):

    node_ids = []
    in_node_set = False
    
    with open("finalscrewanalog_centered_modified.inp", 'r') as f:
        for line in f:
            if line.strip().startswith(f"*Nset, Nset={node_set_name}"):
                in_node_set = True
                continue
            elif in_node_set and line.strip().startswith('*'):
                in_node_set = False
            elif in_node_set:
                parts = line.strip().split(',')
                for part in parts:
                    if part.strip():
                        node_ids.append(int(part.strip()))

    x_sum = 0
    y_sum = 0
    z_sum = 0
    count = 0
    
    for line in nodes_section:
        if line.strip().startswith('*'):
            continue
        
        parts = line.strip().split(',')
        if len(parts) >= 4:
  
            node_id = int(parts[0])
            if node_id in node_ids:
                x = float(parts[1])
                y = float(parts[2])
                z = float(parts[3])
                x_sum += x
                y_sum += y
                z_sum += z
                count += 1
    
    center = (x_sum / count, y_sum / count, z_sum / count)

    return center

def get_node_set_normal(nodes_section, node_set_name):

    node_ids = []
    in_node_set = False
    
    with open("finalscrewanalog_centered_modified.inp", 'r') as f:
        for line in f:
            if line.strip().startswith(f"*Nset, Nset={node_set_name}"):
                in_node_set = True
                continue
            elif in_node_set and line.strip().startswith('*'):
                in_node_set = False
            elif in_node_set:
                parts = line.strip().split(',')
                for part in parts:
                    if part.strip():
                        node_ids.append(int(part.strip()))

    
    points = []
    for line in nodes_section:
        if line.strip().startswith('*'):
            continue
        
        parts = line.strip().split(',')

        if len(parts) >= 4:
            node_id = int(parts[0])
            if node_id in node_ids:
                x = float(parts[1])
                y = float(parts[2])
                z = float(parts[3])
                points.append((x, y, z))

    
    
    return fit_plane_to_points(points)

def update_node_set_names(node_sets_section, index):

    new_node_sets_section = []
    
    for line in node_sets_section:
        if line.strip().upper().startswith('*NSET'):

            match = re.search(r'NSET=([^,\s]+)', line, re.IGNORECASE)
            if match:
                nset_name = match.group(1)
                if nset_name == "threads0":
                    new_name = f"threads{index}"
                elif nset_name == "headinterface0":
                    new_name = f"headinterface{index}"
                elif nset_name == "shankcontact0":
                    new_name = f"shankcontact{index}"
                elif nset_name == "headcontact0":
                    new_name = f"headcontact{index}"
                elif nset_name == "analogmount0":
                    new_name = f"analogmount{index}"
                elif nset_name == "analogthread0":
                    new_name = f"analogthread{index}"
                elif nset_name == "analogbase0":
                    new_name = f"analogbase{index}"
                else:
                    new_name = f"{nset_name}{index}"
                
                line = line.replace(f"NSET={nset_name}", f"NSET={new_name}", 1)
                line = line.replace(f"Nset={nset_name}", f"Nset={new_name}", 1)
                line = line.replace(f"nset={nset_name}", f"nset={new_name}", 1)
            
            new_node_sets_section.append(line)
        else:
            new_node_sets_section.append(line)
    
    return new_node_sets_section

def update_element_set_names(element_sets_section, index):

    new_element_sets_section = []
    
    for line in element_sets_section:
        if line.strip().upper().startswith('*ELSET'):
            match = re.search(r'ELSET=([^,\s]+)', line, re.IGNORECASE)
            if match:
                elset_name = match.group(1)
                if elset_name == "screwhead0":
                    new_name = f"screwhead{index}"
                elif elset_name == "screwshaft0":
                    new_name = f"screwshaft{index}"
                elif elset_name == "analog0":
                    new_name = f"analog{index}"
                elif "_S" in elset_name:
                    parts = elset_name.split('_')
                    if len(parts) == 2 and parts[0].endswith("0"):
                        base_name = parts[0][:-1]
                        suffix = parts[1]
                        new_name = f"{base_name}{index}_{suffix}"
                    else:
                        base_name = parts[0]
                        suffix = parts[1]
                        new_name = f"{base_name}{index}_{suffix}"
                else:
                    new_name = f"{elset_name}{index}"
                
                line = line.replace(f"ELSET={elset_name}", f"ELSET={new_name}", 1)
                line = line.replace(f"Elset={elset_name}", f"Elset={new_name}", 1)
                line = line.replace(f"elset={elset_name}", f"elset={new_name}", 1)
            
            new_element_sets_section.append(line)
        else:
            new_element_sets_section.append(line)
    
    return new_element_sets_section

def update_element_names(elements_section, index):

    new_elements_section = []
    
    for line in elements_section:
        if line.strip().upper().startswith('*ELEMENT'):
            match = re.search(r'ELSET=([^,\s]+)', line, re.IGNORECASE)
            if match:
                elset_name = match.group(1)
                if elset_name == "screwhead0":
                    new_name = f"screwhead{index}"
                elif elset_name == "screwshaft0":
                    new_name = f"screwshaft{index}"
                elif elset_name == "analog0":
                    new_name = f"analog{index}"
                else:
                    new_name = f"{elset_name}{index}"
                
                line = line.replace(f"ELSET={elset_name}", f"ELSET={new_name}", 1)
                line = line.replace(f"Elset={elset_name}", f"Elset={new_name}", 1)
                line = line.replace(f"elset={elset_name}", f"elset={new_name}", 1)
            
            new_elements_section.append(line)
        else:
            new_elements_section.append(line)
    
    return new_elements_section

def create_screw_assembly():

    template_file = "template.inp"
    screw_analog_file = "finalscrewanalog_centered_modified.inp"
    output_upper_file = "outputUpper.inp"
    output_lower_file = "outputLower.inp"
    centers_upper_folder = "CENTERSUPPER"
    centers_lower_folder = "CENTERSLOWER/CENTERS"
    muas_upper_folder = "MUASUPPER"
    muas_lower_folder = "MUASLOWER/MUAS"
    output_file = "screw_assembly.inp"
    
    template_content = read_template(template_file)
    
    # reading upper and lower
    upper_nodes_section = read_nodes_section(output_upper_file)
    upper_elements_section = read_elements_section(output_upper_file)
    upper_node_sets_section = read_node_sets_section(output_upper_file)
    upper_element_sets_section = read_element_sets_section(output_upper_file)
    lower_nodes_section = read_nodes_section(output_lower_file)
    lower_elements_section = read_elements_section(output_lower_file)
    lower_node_sets_section = read_node_sets_section(output_lower_file)
    lower_element_sets_section = read_element_sets_section(output_lower_file)
    
    # reading from screwanalog_centered_modified.inp
    screw_nodes_section = read_nodes_section(screw_analog_file)
    screw_elements_section = read_elements_section(screw_analog_file)
    screw_node_sets_section = read_node_sets_section(screw_analog_file)
    screw_element_sets_section = read_element_sets_section(screw_analog_file)
    
    # reading from centers and muas folders
    centers_upper = read_center_files(centers_upper_folder)
    mua_points_upper_list = read_mua_files(muas_upper_folder)
    centers_lower = read_center_files(centers_lower_folder)
    mua_points_lower_list = read_mua_files(muas_lower_folder)
    
    new_upper_nodes_section, upper_node_map, next_node_id = renumber_nodes(upper_nodes_section, 1)
    new_upper_elements_section, upper_element_map, next_element_id = renumber_elements(upper_elements_section, upper_node_map, 1, "upper")
    new_upper_node_sets_section = renumber_node_sets(upper_node_sets_section, upper_node_map)
    new_upper_element_sets_section = renumber_element_sets(upper_element_sets_section, upper_element_map, "upper")
    new_lower_nodes_section, lower_node_map, next_node_id = renumber_nodes(lower_nodes_section, next_node_id)
    new_lower_elements_section, lower_element_map, next_element_id = renumber_elements(lower_elements_section, lower_node_map, next_element_id, "lower")
    new_lower_node_sets_section = renumber_node_sets(lower_node_sets_section, lower_node_map)
    new_lower_element_sets_section = renumber_element_sets(lower_element_sets_section, lower_element_map, "lower")
    
    node_set_center = get_node_set_center(screw_nodes_section, "Node_Set-1")
    node_set_normal = get_node_set_normal(screw_nodes_section, "Node_Set-1")
    
    print(f"TEST Node_Set-1 center: {node_set_center}")
    print(f" TEST Node_Set-1 normal: {node_set_normal}")
    
    all_screw_nodes_sections = []
    all_screw_elements_sections = []
    all_screw_node_sets_sections = []
    all_screw_element_sets_sections = []
    
    if centers_upper and mua_points_upper_list:
        for i, (center, mua_points) in enumerate(zip(centers_upper, mua_points_upper_list)):
            
            # normal and reverse normal
            mua_normal = calculate_mua_normal(mua_points)
            reversed_mua_normal = -mua_normal
            
            rotation_matrix = calculate_rotation_matrix(node_set_normal, reversed_mua_normal)
            rotated_center = rotation_matrix @ np.array(node_set_center)
    
            translation = np.array(center) - rotated_center
            
            transformed_screw_nodes = transform_nodes_section(screw_nodes_section, rotation_matrix, translation)
            new_screw_nodes_section, screw_node_map, next_node_id = renumber_nodes(transformed_screw_nodes, next_node_id)
            new_screw_elements_section, screw_element_map, next_element_id = renumber_elements(screw_elements_section, screw_node_map, next_element_id, "screw")
            new_screw_node_sets_section = renumber_node_sets(screw_node_sets_section, screw_node_map)
            new_screw_element_sets_section = renumber_element_sets(screw_element_sets_section, screw_element_map, "screw")
            new_screw_node_sets_section = update_node_set_names(new_screw_node_sets_section, i)
            new_screw_element_sets_section = update_element_set_names(new_screw_element_sets_section, i)
            new_screw_elements_section = update_element_names(new_screw_elements_section, i)
            
            all_screw_nodes_sections.append(new_screw_nodes_section)
            all_screw_elements_sections.append(new_screw_elements_section)
            all_screw_node_sets_sections.append(new_screw_node_sets_section)
            all_screw_element_sets_sections.append(new_screw_element_sets_section)
    
    if centers_lower and mua_points_lower_list:
        for i, (center, mua_points) in enumerate(zip(centers_lower, mua_points_lower_list)):

            lower_index = i + len(centers_upper)
            mua_normal = calculate_mua_normal(mua_points)
            
            rotation_matrix = calculate_rotation_matrix(node_set_normal, mua_normal)
            rotated_center = rotation_matrix @ np.array(node_set_center)
            translation = np.array(center) - rotated_center

            transformed_screw_nodes = transform_nodes_section(screw_nodes_section, rotation_matrix, translation)
            new_screw_nodes_section, screw_node_map, next_node_id = renumber_nodes(transformed_screw_nodes, next_node_id)
            new_screw_elements_section, screw_element_map, next_element_id = renumber_elements(screw_elements_section, screw_node_map, next_element_id, "screw")
            new_screw_node_sets_section = renumber_node_sets(screw_node_sets_section, screw_node_map)
            new_screw_element_sets_section = renumber_element_sets(screw_element_sets_section, screw_element_map, "screw")
            new_screw_node_sets_section = update_node_set_names(new_screw_node_sets_section, lower_index)
            new_screw_element_sets_section = update_element_set_names(new_screw_element_sets_section, lower_index)
            new_screw_elements_section = update_element_names(new_screw_elements_section, lower_index)
            
            all_screw_nodes_sections.append(new_screw_nodes_section)
            all_screw_elements_sections.append(new_screw_elements_section)
            all_screw_node_sets_sections.append(new_screw_node_sets_section)
            all_screw_element_sets_sections.append(new_screw_element_sets_section)
    
    # Write upper_renumbered.inp file for next step
    with open("upper_renumbered.inp", 'w') as f:
        f.write("**\n** Upper renumbered nodes and elements\n**\n")
        f.write("*NODE\n")
        for line in new_upper_nodes_section[1:]:
            f.write(line)
        
        f.write("\n**\n** Elements\n**\n")
        for line in new_upper_elements_section:
            f.write(line)
        
        f.write("\n**\n** Node sets\n**\n")
        for line in new_upper_node_sets_section:
            f.write(line)

        f.write("\n**\n** Element sets\n**\n")
        for line in new_upper_element_sets_section:
            f.write(line)
    
    # Write lower_renumbered.inp file for next step
    with open("lower_renumbered.inp", 'w') as f:
        f.write("**\n** Lower renumbered nodes and elements\n**\n")
        f.write("*NODE\n")
        for line in new_lower_nodes_section[1:]:
            f.write(line)
        
        f.write("\n**\n** Elements\n**\n")
        for line in new_lower_elements_section:
            f.write(line)
        
        f.write("\n**\n** Node sets\n**\n")
        for line in new_lower_node_sets_section:
            f.write(line)

        f.write("\n**\n** Element sets\n**\n")
        for line in new_lower_element_sets_section:
            f.write(line)
    
    # Write main assembly file
    with open(output_file, 'w') as f:
        f.write(template_content.split('*NODE')[0])
        f.write("\n**\n** Nodes +++++++++++++++++++++++++++++++++++++++++++++++++++\n**\n")
        f.write("*NODE\n")
        for line in new_upper_nodes_section[1:]:
            f.write(line)
        for line in new_lower_nodes_section[1:]:
            f.write(line)
        for screw_nodes_section in all_screw_nodes_sections:
            for line in screw_nodes_section[1:]:
                f.write(line)
        
        f.write("\n**\n** Elements ++++++++++++++++++++++++++++++++++++++++++++++++\n**\n")
        for line in new_upper_elements_section:
            f.write(line)
        for line in new_lower_elements_section:
            f.write(line)
        for screw_elements_section in all_screw_elements_sections:
            for line in screw_elements_section:
                f.write(line)
        
        f.write("\n**\n** Node sets +++++++++++++++++++++++++++++++++++++++++++++++\n**\n")
        for line in new_upper_node_sets_section:
            f.write(line)
        for line in new_lower_node_sets_section:
            f.write(line)
        for screw_node_sets_section in all_screw_node_sets_sections:
            for line in screw_node_sets_section:
                f.write(line)

        f.write("\n**\n** Element sets ++++++++++++++++++++++++++++++++++++++++++++\n**\n")
        for line in new_upper_element_sets_section:
            f.write(line)
        for line in new_lower_element_sets_section:
            f.write(line)
        for screw_element_sets_section in all_screw_element_sets_sections:
            for line in screw_element_sets_section:
                f.write(line)
    
    print("Screw assembly done")
    print("Upper renumbered file created: upper_renumbered.inp")
    print("Lower renumbered file created: lower_renumbered.inp")

if __name__ == "__main__":
    create_screw_assembly()