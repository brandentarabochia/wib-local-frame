""" 
for development, I was giving different screws then what was being used in the gold standard, so I created this script to 
extract the screws from the "Gold Standard Model to have identical parts.
" """

def read_definitions(filename):

    definitions = {
        'elements': [],
        'nsets': [],
        'elsets': []
    }
    
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith('*Element'):
                definitions['elements'].append(line)
            elif line.startswith('*Nset'):
                definitions['nsets'].append(line)
            elif line.startswith('*Elset'):
                definitions['elsets'].append(line)
    
    return definitions

## function to extract all nodes

def extract_required_nodes_and_sections(input_file, definitions):

    required_nodes = set()
    required_elements = set()
    sections_to_extract = []
    element_to_nodes = {}
    
    current_section = None
    section_start_line = None
    section_lines = []
    in_any_element_section = False
    
    with open(input_file, 'r') as infile:
        for line_num, line in enumerate(infile, 1):
            line_stripped = line.strip()
            

            if line_stripped.startswith('*'):

                if current_section:
                    sections_to_extract.append({
                        'type': current_section,
                        'header': section_header,
                        'lines': section_lines
                    })
                
                current_section = None
                section_lines = []
                
                # check to extract element
                for elem_def in definitions['elements']:
                    if line_stripped.startswith(elem_def):
                        current_section = 'element'
                        section_header = line_stripped
                        section_start_line = line_num
                        break
                
                # check to extract nset
                if not current_section:
                    for nset_def in definitions['nsets']:
                        if line_stripped.startswith(nset_def):
                            current_section = 'nset'
                            section_header = line_stripped
                            section_start_line = line_num
                            break
                
                # check to extract elset
                if not current_section:
                    for elset_def in definitions['elsets']:
                        if line_stripped.startswith(elset_def):
                            current_section = 'elset'
                            section_header = line_stripped
                            section_start_line = line_num
                            break
                
                # track elements to map to nodes
                if line_stripped.startswith('*Element'):
                    in_any_element_section = True
                elif line_stripped.startswith('*') and not line_stripped.startswith('*Element'):
                    in_any_element_section = False
            
            elif current_section:
                section_lines.append(line)
                
                if current_section == 'element':

                    parts = line_stripped.replace(',', ' ').split()
                    if parts and parts[0].isdigit():
                        elem_num = parts[0]
                        required_elements.add(elem_num)
                        

                        node_nums = []
                        for part in parts[1:]:
                            if part.isdigit():
                                required_nodes.add(part)
                                node_nums.append(part)
                        
                        element_to_nodes[elem_num] = node_nums
                
                elif current_section == 'nset':

                    parts = line_stripped.replace(',', ' ').split()
                    for part in parts:
                        if part.isdigit():
                            required_nodes.add(part)
                
                elif current_section == 'elset':

                    parts = line_stripped.replace(',', ' ').split()
                    for part in parts:
                        if part.isdigit():
                            required_elements.add(part)
            
            elif in_any_element_section:
                parts = line_stripped.replace(',', ' ').split()
                if parts and parts[0].isdigit():
                    elem_num = parts[0]
                    node_nums = [part for part in parts[1:] if part.isdigit()]
                    element_to_nodes[elem_num] = node_nums
    
    if current_section:
        sections_to_extract.append({
            'type': current_section,
            'header': section_header,
            'lines': section_lines
        })
    
    for elem_num in required_elements:
        if elem_num in element_to_nodes:
            for node_num in element_to_nodes[elem_num]:
                required_nodes.add(node_num)
    
    return required_nodes, sections_to_extract

def extract_nodes(input_file, required_nodes):
    nodes_section = []
    in_node_section = False
    
    with open(input_file, 'r') as infile:
        for line in infile:
            line_stripped = line.strip()
            
            if line_stripped.startswith('*Node'):
                in_node_section = True
                nodes_section.append(line)
                continue
            
            if in_node_section and line_stripped.startswith('*'):
                in_node_section = False
                continue
            
            if in_node_section:
                parts = line_stripped.split(',')
                if parts and parts[0].strip().isdigit():
                    node_num = parts[0].strip()
                    if node_num in required_nodes:
                        nodes_section.append(line)
    
    return nodes_section

def write_output(output_file, nodes_section, sections_to_extract):

    with open(output_file, 'w') as outfile:

        for line in nodes_section:
            outfile.write(line)
        outfile.write('\n')
        for section in sections_to_extract:
            outfile.write(f"{section['header']}\n")
            for line in section['lines']:
                outfile.write(line)
            outfile.write('\n')

def main():
    definitions = read_definitions('all.txt')
    
    required_nodes, sections_to_extract = extract_required_nodes_and_sections('preloadandbitempctesting.inp', definitions)
    nodes_section = extract_nodes('preloadandbitempctesting.inp', required_nodes)
    write_output('newscrewanalog.inp', nodes_section, sections_to_extract)
    
    print("extraction done")

if __name__ == "__main__":
    main()