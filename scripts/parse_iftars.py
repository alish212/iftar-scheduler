import json
import os
from pathlib import Path


def parse_iftar_data(text):
    lines = text.strip().split('\n')
    hosts = []
    current_host = None

    for line in lines:
        line = line.strip()
        if line.startswith('Host:'):
            if current_host:
                hosts.append(current_host)
            current_host = {'name': line.split(': ')[1], 'available_dates': [], 'iftars': []}
        elif line.startswith('Available Dates:'):
            current_host['available_dates'] = line.split(': ')[1].split(', ')
        elif line.startswith('- Guests:'):
            guests = line.split(': ')[1].split(', ')
            current_host['iftars'].append({'guests': guests})

    if current_host:
        hosts.append(current_host)

    return hosts


def write_hosts_to_json(hosts):
    data_folder = 'data'
    os.makedirs(data_folder, exist_ok=True)
    
    for host in hosts:
        host_name = host['name']
        data = {'host': host}
        file_path = os.path.join(data_folder, f"{host_name}_iftars.json")
        with open(file_path, 'w') as json_file:
            json.dump(data, json_file, indent=4)
        print(f"✅ Generated: {file_path}")


def process_source_files():
    """
    Automatically process all .txt files in data/source/ folder.
    Each txt file can contain one or more hosts.
    """
    source_folder = 'data/source'
    source_path = Path(source_folder)
    
    if not source_path.exists():
        print(f"ℹ️  No {source_folder} folder found.")
        print(f"   Creating {source_folder}/ - please add your .txt files there")
        source_path.mkdir(parents=True, exist_ok=True)
        return False
    
    txt_files = list(source_path.glob('*.txt'))
    
    if not txt_files:
        print(f"⚠️  No .txt files found in {source_folder}/")
        return False
    
    print(f"📂 Found {len(txt_files)} text file(s) in {source_folder}/\n")
    
    total_hosts = 0
    for txt_file in sorted(txt_files):
        print(f"📄 Processing: {txt_file.name}")
        try:
            with open(txt_file, 'r', encoding='utf-8') as f:
                text_content = f.read()
            
            parsed_hosts = parse_iftar_data(text_content)
            
            if not parsed_hosts:
                print(f"   ⚠️  No valid hosts found in {txt_file.name}\n")
                continue
            
            write_hosts_to_json(parsed_hosts)
            total_hosts += len(parsed_hosts)
            print(f"   ✓ Processed {len(parsed_hosts)} host(s)\n")
            
        except Exception as e:
            print(f"   ❌ Error processing {txt_file.name}: {e}\n")
    
    return total_hosts > 0


if __name__ == '__main__':
    print("🎯 Iftar Scheduler - Data Parser\n")
    print("=" * 50)
    
    # Try to process source files first
    if process_source_files():
        print("=" * 50)
        print("✨ All files processed successfully!")
    else:
        print("=" * 50)
        print("\n📝 How to use:")
        print("1. Create text files in data/source/ folder")
        print("2. Format:")
        print("""
   Host: Alice
   Available Dates: 2026-02-20, 2026-02-21, 2026-02-22
   Iftars:
   - Guests: Bob, Carol
   - Guests: Dave, Eve
        """)
        print("3. Run this script again: python scripts/parse_parties.py")
        print("4. JSON files will be generated in data/ folder")

