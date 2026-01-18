import json
import os
from datetime import datetime
from collections import defaultdict


def save_solution(schedule, hosts, output_dir=os.path.join('data', 'solutions')):
    """
    Save the solution as JSON files for each host.
    Each host gets a file with their scheduled parties and notification details.
    
    Args:
        schedule: Dictionary mapping dates to party_ids
        hosts: List of Host objects
        output_dir: Directory to save the solution files
    """
    if not schedule:
        print("No schedule to save.")
        return
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Create a mapping of party_id to party details
    party_details = {}
    for host in hosts:
        for party in host.party_requests:
            party_details[party.party_id] = {
                'party_id': party.party_id,
                'host': host.name,
                'guests': [g.name for g in party.participants if g.name != host.name],
                'all_participants': [g.name for g in party.participants]
            }
    
    # Group scheduled parties by host
    host_schedule = defaultdict(list)
    for date, party_ids in schedule.items():
        # Handle both single party_id and list of party_ids
        if isinstance(party_ids, list):
            for party_id in party_ids:
                if party_id in party_details:
                    party = party_details[party_id]
                    host_schedule[party['host']].append({
                        'date': date,
                        'party_id': party_id,
                        'guests': party['guests'],
                        'all_participants': party['all_participants']
                    })
        else:
            if party_ids in party_details:
                party = party_details[party_ids]
                host_schedule[party['host']].append({
                    'date': date,
                    'party_id': party_ids,
                    'guests': party['guests'],
                    'all_participants': party['all_participants']
                })
    
    # Save solution for each host
    total_scheduled_parties = sum(len(party_ids) if isinstance(party_ids, list) else 1 for party_ids in schedule.values())
    solution_data = {
        'generated_at': datetime.now().isoformat(),
        'total_parties_scheduled': total_scheduled_parties,
        'hosts': {}
    }
    
    for host_name, parties in host_schedule.items():
        host_data = {
            'name': host_name,
            'scheduled_parties': sorted(parties, key=lambda x: x['date']),
            'total_parties': len(parties)
        }
        solution_data['hosts'][host_name] = host_data
        
        # Save individual host solution file
        host_file = os.path.join(output_dir, f"{host_name}_schedule_solution.json")
        with open(host_file, 'w', encoding='utf-8') as f:
            json.dump(host_data, f, indent=2, ensure_ascii=False)
        print(f"✅ Saved schedule for {host_name}: {host_file}")
    
    # Save overall solution file
    solution_file = os.path.join(output_dir, 'complete_schedule_solution.json')
    with open(solution_file, 'w', encoding='utf-8') as f:
        json.dump(solution_data, f, indent=2, ensure_ascii=False)
    print(f"\n✅ Saved complete solution: {solution_file}")
    
    return solution_data


def generate_host_notification(host_name, schedule_data):
    """
    Generate a notification message for a host about their scheduled parties.
    
    Args:
        host_name: Name of the host
        schedule_data: Host schedule data from the solution
    
    Returns:
        Formatted notification message
    """
    notification = f"""
{'='*70}
📧 PARTY SCHEDULE NOTIFICATION
{'='*70}

Dear {host_name},

We're excited to inform you that your parties have been scheduled!

{'='*70}
YOUR SCHEDULED PARTIES:
{'='*70}

"""
    
    for idx, party in enumerate(schedule_data['scheduled_parties'], 1):
        notification += f"""
Party #{idx}
  📅 Date: {party['date']}
  👥 Guests: {', '.join(party['guests']) if party['guests'] else 'Just you'}
"""
    
    notification += f"""

{'='*70}
SUMMARY
{'='*70}
Total parties scheduled: {schedule_data['total_parties']}

Thank you for using Party Scheduler!
{'='*70}
"""
    
    return notification


def send_notifications_to_console(solution_data):
    """
    Print notifications for all hosts to console.
    
    Args:
        solution_data: Complete solution data
    """
    print("\n\n")
    print("🔔 SENDING NOTIFICATIONS TO ALL HOSTS...")
    print("="*70 + "\n")
    
    for host_name, host_schedule in solution_data['hosts'].items():
        notification = generate_host_notification(host_name, host_schedule)
        print(notification)


def save_notifications_to_file(solution_data, output_dir=os.path.join('data', 'solutions')):
    """
    Save notification messages to separate text files for each host.
    
    Args:
        solution_data: Complete solution data
        output_dir: Directory to save notification files
    """
    # Save notifications inside a subfolder so they don't mix with input host JSONs
    notifications_dir = os.path.join(output_dir, 'notifications')
    os.makedirs(notifications_dir, exist_ok=True)

    for host_name, host_schedule in solution_data['hosts'].items():
        notification = generate_host_notification(host_name, host_schedule)
        notification_file = os.path.join(notifications_dir, f"{host_name}_notification.txt")

        with open(notification_file, 'w', encoding='utf-8') as f:
            f.write(notification)

        print(f"✅ Saved notification for {host_name}: {notification_file}")


if __name__ == "__main__":
    print("Import this module and use save_solution() to save the schedule.")
    print("Use send_notifications_to_console() to display host notifications.")
    print("Use save_notifications_to_file() to save notification files.")
