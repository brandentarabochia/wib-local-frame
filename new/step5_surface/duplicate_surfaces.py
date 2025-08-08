#!/usr/bin/env python3

def duplicate_surfaces(input_file, output_file, screw_copies, upper_copies, lower_copies):
    """
    Duplicates the surface definitions in the input file.
    
    The function looks for the following surface definitions and duplicates them:
    - threads0, headinterface0, shankcontact0, headcontact0 (screw_copies times)
    - upper_prosthesis_to_analog0, upper_prosthesis_to_headinterface0, upper_prosthesis_to_screwhead0 (upper_copies times)
    - lower_prosthesis_to_analog0, lower_prosthesis_to_headinterface0, lower_prosthesis_to_screwhead0 (lower_copies times)
    
    And creates copies with indices 1 through (num_copies-1).
    """
    # Read the file line by line
    with open(input_file, 'r') as f:
        lines = f.readlines()
    
    # Find the section with surface definitions
    surface_section_start = -1
    for i, line in enumerate(lines):
        if "** Surfaces ++" in line:
            surface_section_start = i
            break
    
    if surface_section_start == -1:
        print("Error: Could not find the surface section in the file.")
        return
    
    # Define the surface patterns to look for
    screw_patterns = [
        "*Surface, Name=threads0",
        "*Surface, Name=headinterface0",
        "*Surface, Name=shankcontact0",
        "*Surface, Name=headcontact0"
    ]
    
    upper_patterns = [
        "*Surface, Name=upper_prosthesis_to_analog0",
        "*Surface, Name=upper_prosthesis_to_headinterface0",
        "*Surface, Name=upper_prosthesis_to_screwhead0"
    ]
    
    lower_patterns = [
        "*Surface, Name=lower_prosthesis_to_analog0",
        "*Surface, Name=lower_prosthesis_to_headinterface0",
        "*Surface, Name=lower_prosthesis_to_screwhead0"
    ]
    
    # Extract all surface sections
    screw_sections = []
    upper_sections = []
    lower_sections = []
    
    # Helper function to extract a section
    def extract_section(start_pattern, end_patterns):
        section = []
        start_idx = -1
        
        # Find the start of the section
        for i, line in enumerate(lines):
            if start_pattern in line:
                start_idx = i
                break
        
        if start_idx == -1:
            return []
        
        # Extract the section until we hit one of the end patterns
        i = start_idx
        while i < len(lines):
            section.append(lines[i])
            i += 1
            if i < len(lines) and any(pattern in lines[i] for pattern in end_patterns):
                break
        
        return section
    
    # Extract screw sections
    for i, pattern in enumerate(screw_patterns):
        end_patterns = screw_patterns[i+1:] + upper_patterns + lower_patterns if i < len(screw_patterns) - 1 else upper_patterns + lower_patterns
        section = extract_section(pattern, end_patterns)
        if section:
            screw_sections.append(section)
    
    # Extract upper prosthesis sections
    for i, pattern in enumerate(upper_patterns):
        end_patterns = upper_patterns[i+1:] + lower_patterns if i < len(upper_patterns) - 1 else lower_patterns
        section = extract_section(pattern, end_patterns)
        if section:
            upper_sections.append(section)
    
    # Extract lower prosthesis sections
    for i, pattern in enumerate(lower_patterns):
        end_patterns = lower_patterns[i+1:] if i < len(lower_patterns) - 1 else ["*"]  # Use "*" as a generic end marker
        section = extract_section(pattern, end_patterns)
        if section:
            lower_sections.append(section)
    
    # Find where to insert the duplicated surfaces
    # We'll insert after the last lower prosthesis section
    insert_idx = -1
    for i in range(len(lines) - 1, -1, -1):
        if any(pattern in lines[i] for pattern in lower_patterns):
            # Find the end of this section
            j = i + 1
            while j < len(lines) and not lines[j].startswith("*"):
                j += 1
            insert_idx = j
            break
    
    if insert_idx == -1:
        print("Error: Could not find where to insert the duplicated surfaces.")
        return
    
    # Generate the duplicated surfaces
    duplicated_content = []
    
    # Duplicate screw sections
    for i in range(1, screw_copies):
        duplicated_content.append("\n")
        for section in screw_sections:
            for line in section:
                # Replace the index in the line
                new_line = line.replace("threads0", f"threads{i}")
                new_line = new_line.replace("headinterface0", f"headinterface{i}")
                new_line = new_line.replace("shankcontact0", f"shankcontact{i}")
                new_line = new_line.replace("headcontact0", f"headcontact{i}")
                duplicated_content.append(new_line)
    
    # Duplicate upper prosthesis sections
    for i in range(1, upper_copies):
        duplicated_content.append("\n")
        for section in upper_sections:
            for line in section:
                # Replace the index in the line
                new_line = line.replace("upper_prosthesis_to_analog0", f"upper_prosthesis_to_analog{i}")
                new_line = new_line.replace("upper_prosthesis_to_headinterface0", f"upper_prosthesis_to_headinterface{i}")
                new_line = new_line.replace("upper_prosthesis_to_screwhead0", f"upper_prosthesis_to_screwhead{i}")
                duplicated_content.append(new_line)
    
    # Duplicate lower prosthesis sections
    for i in range(1, lower_copies):
        duplicated_content.append("\n")
        for section in lower_sections:
            for line in section:
                # Replace the index in the line
                new_line = line.replace("lower_prosthesis_to_analog0", f"lower_prosthesis_to_analog{i}")
                new_line = new_line.replace("lower_prosthesis_to_headinterface0", f"lower_prosthesis_to_headinterface{i}")
                new_line = new_line.replace("lower_prosthesis_to_screwhead0", f"lower_prosthesis_to_screwhead{i}")
                duplicated_content.append(new_line)
    
    # Insert the duplicated content
    new_lines = lines[:insert_idx] + duplicated_content + lines[insert_idx:]
    
    # Write the modified content back to the file
    with open(output_file, 'w') as f:
        f.writelines(new_lines)
    
    print(f"Successfully duplicated surfaces:")
    print(f"  - Screw surfaces: indices 1-{screw_copies-1}")
    print(f"  - Upper prosthesis surfaces: indices 1-{upper_copies-1}")
    print(f"  - Lower prosthesis surfaces: indices 1-{lower_copies-1}")
    print(f"All changes written to {output_file}")

if __name__ == "__main__":
    # Read the number of copies from amount.txt
    with open("amount.txt", 'r') as f:
        lines = f.readlines()
        upper_copies = int(lines[0].strip())
        lower_copies = int(lines[1].strip())
        screw_copies = int(lines[2].strip())
    
    input_file = "screw_assembly.inp"
    output_file = "screw_assembly.inp"  # Overwrite the original file
    
    print(f"Duplicating surfaces:")
    print(f"  - Screw surfaces: {screw_copies} copies (creating indices 1-{screw_copies-1})")
    print(f"  - Upper prosthesis surfaces: {upper_copies} copies (creating indices 1-{upper_copies-1})")
    print(f"  - Lower prosthesis surfaces: {lower_copies} copies (creating indices 1-{lower_copies-1})")
    
    duplicate_surfaces(input_file, output_file, screw_copies, upper_copies, lower_copies)