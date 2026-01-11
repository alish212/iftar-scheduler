import json


def parse_party_data(text):
    lines = text.strip().split('\n')
    hosts = []
    current_host = None

    for line in lines:
        line = line.strip()
        if line.startswith('Host:'):
            if current_host:
                hosts.append(current_host)
            current_host = {'name': line.split(': ')[1], 'available_dates': [], 'parties': []}
        elif line.startswith('Available Dates:'):
            current_host['available_dates'] = line.split(': ')[1].split(', ')
        elif line.startswith('- Guests:'):
            guests = line.split(': ')[1].split(', ')
            current_host['parties'].append({'guests': guests})

    if current_host:
        hosts.append(current_host)

    return hosts


def write_hosts_to_json(hosts):
    import os
    data_folder = 'data'
    os.makedirs(data_folder, exist_ok=True)
    
    for host in hosts:
        host_name = host['name']
        data = {'host': host}
        file_path = os.path.join(data_folder, f"{host_name}_parties.json")
        with open(file_path, 'w') as json_file:
            json.dump(data, json_file, indent=4)


if __name__ == '__main__':
    # Example text input
    text_input = '''
    Host: Alice
    Available Dates: 2024-12-20, 2024-12-21, 2024-12-22
    Parties:
    - Guests: Bob, Carol
    - Guests: Carol, Dave
    '''
    
    # Parse the text input
    parsed_hosts = parse_party_data(text_input)
    
    # Write each host to individual JSON files
    write_hosts_to_json(parsed_hosts)
    
    print('Data has been parsed and written to individual JSON files')
