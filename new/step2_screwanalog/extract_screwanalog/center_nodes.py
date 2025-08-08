import os

def center_nodes(input_file, output_file):

    sum_x, sum_y, sum_z = 0, 0, 0
    node_count = 0
    
    ## calc centers
    with open(input_file, 'r') as f:
        in_node_section = False
        for line in f:
            line = line.strip()
            
            if line == "*Node":
                in_node_section = True
                continue
            
            if in_node_section and line.startswith("*"):
                in_node_section = False
                continue
            
            if in_node_section and line and not line.startswith("**"):
                parts = line.split(',')
                if len(parts) >= 4:
                    x = float(parts[1])
                    y = float(parts[2])
                    z = float(parts[3])
                    
                    sum_x += x
                    sum_y += y
                    sum_z += z
                    node_count += 1

    
    # calc center point
    center_x = sum_x / node_count
    center_y = sum_y / node_count
    center_z = sum_z / node_count
    
    
    # adjust coords

    with open(input_file, 'r') as f_in, open(output_file, 'w') as f_out:
        in_node_section = False
        for line in f_in:
            line = line.strip()
            
            if line == "*Node":
                in_node_section = True
                f_out.write(line + '\n')
                continue
            
            if in_node_section and line.startswith("*"):
                in_node_section = False
                f_out.write(line + '\n')
                continue
            
            if in_node_section and line and not line.startswith("**"):
                parts = line.split(',')
                if len(parts) >= 4:
                    try:
                        node_id = parts[0]
                        x = float(parts[1])
                        y = float(parts[2])
                        z = float(parts[3])
                        
                        new_x = x - center_x
                        new_y = y - center_y
                        new_z = z - center_z

                        f_out.write(f"{node_id}, {new_x}, {new_y}, {new_z}\n")
                    except ValueError:
                        f_out.write(line + '\n')
                else:

                    f_out.write(line + '\n')
            else:
                f_out.write(line + '\n')
    
    print("Nodes Have Been Centered")

if __name__ == "__main__":

    input_file = "newscrewanalog.inp"
    output_file = "newscrewanalog_centered.inp"
    
    center_nodes(input_file, output_file)