import xml.etree.ElementTree as ET
import zipfile
import sys
import os
import csv

def extract_drug_usage(file_path):
    output_csv = "database/drug_usage.csv" if os.path.exists("database") else "drug_usage.csv"
    print(f"Loading DrugBank data... (streaming from '{file_path}')")
    print(f"Extracting to '{output_csv}'...")
    
    ns_prefix = 'http://www.drugbank.ca'
    ns = {'db': ns_prefix}

    # Cleverly handle zip files by extracting/streaming on-the-fly!
    if file_path.endswith('.zip'):
        print("Zip archive detected! Reading entirely in memory (no disk extraction needed)...")
        zf = zipfile.ZipFile(file_path)
        
        # Find the first .xml file hiding inside the zip
        xml_filename = [name for name in zf.namelist() if name.endswith('.xml')][0]
        file_stream = zf.open(xml_filename)
        
        # Iterparse accepts file streams!
        context = ET.iterparse(file_stream, events=("start", "end"))
    else:
        # It's just a normal XML file on disk
        context = ET.iterparse(file_path, events=("start", "end"))

    context = iter(context)
    event, root = next(context)

    count = 0
    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["drug_name", "description", "indication", "pharmacodynamics", "mechanism_of_action"])
        
        try:
            for event, elem in context:
                if event == "end" and elem.tag == f"{{{ns_prefix}}}drug":
                    name = elem.find('db:name', ns)
                    desc = elem.find('db:description', ns)
                    indi = elem.find('db:indication', ns)
                    pharma = elem.find('db:pharmacodynamics', ns)
                    mech = elem.find('db:mechanism-of-action', ns)
                    
                    drug_name = name.text if name is not None and name.text else ""
                    drug_desc = desc.text if desc is not None and desc.text else ""
                    drug_indi = indi.text if indi is not None and indi.text else ""
                    drug_pharma = pharma.text if pharma is not None and pharma.text else ""
                    drug_mech = mech.text if mech is not None and mech.text else ""
                    
                    # Remove all newlines to make CSV clean
                    drug_desc = drug_desc.replace('\n', ' ').replace('\r', ' ')
                    drug_indi = drug_indi.replace('\n', ' ').replace('\r', ' ')
                    drug_pharma = drug_pharma.replace('\n', ' ').replace('\r', ' ')
                    drug_mech = drug_mech.replace('\n', ' ').replace('\r', ' ')

                    if drug_name:
                        writer.writerow([drug_name, drug_desc, drug_indi, drug_pharma, drug_mech])
                        count += 1
                        
                        if count % 1000 == 0:
                            print(f"Processed {count} drugs...")

                    # Free memory and speed up parsing by clearing parsed elements
                    elem.clear()
                    root.clear()
        except ET.ParseError as e:
            print(f"\n⚠️ WARNING: XML Parsing stopped early: {e}")
            print("We will still save the drugs we managed to find up to this point.")

    print(f"Total drugs processed: {count} ✅")

if __name__ == "__main__":
    possible_paths = [
        "A.xml.zip",
        "A.xml",
        "full_database.zip",
        "database/full_database.zip",
        "full_database.xml",
        "database/full_database.xml"
    ]
    
    data_path = None
    for path in possible_paths:
        if os.path.exists(path):
            data_path = path
            break
            
    if data_path is None:
        print("❌ Error: Cannot find the database (.xml or .zip). Please make sure you uploaded it!")
        sys.exit(1)

    extract_drug_usage(data_path)
    print("Extraction complete! You can now use the resulting CSV for your deep learning analysis.")
