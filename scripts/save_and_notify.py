import json
import os
from datetime import datetime
from collections import defaultdict


def save_solution(schedule, hosts, output_dir=os.path.join('data', 'solutions')):
    """
    Save the solution as JSON files for each host.
    Each host gets a file with their scheduled iftars and notification details.
    
    Args:
        schedule: Dictionary mapping dates to iftar_ids
        hosts: List of Host objects
        output_dir: Directory to save the solution files
    """
    if not schedule:
        print("No schedule to save.")
        return
    
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Create a mapping of iftar_id to iftar details
    iftar_details = {}
    for host in hosts:
        for iftar in host.iftar_requests:
            iftar_details[iftar.iftar_id] = {
                'iftar_id': iftar.iftar_id,
                'host': host.name,
                'guests': [g.name for g in iftar.participants if g.name != host.name],
                'all_participants': [g.name for g in iftar.participants]
            }
    
    # Group scheduled iftars by host
    host_schedule = defaultdict(list)
    for date, iftar_ids in schedule.items():
        # Handle both single iftar_id and list of iftar_ids
        if isinstance(iftar_ids, list):
            for iftar_id in iftar_ids:
                if iftar_id in iftar_details:
                    iftar = iftar_details[iftar_id]
                    host_schedule[iftar['host']].append({
                        'date': date,
                        'iftar_id': iftar_id,
                        'guests': iftar['guests'],
                        'all_participants': iftar['all_participants']
                    })
        else:
            if iftar_ids in iftar_details:
                iftar = iftar_details[iftar_ids]
                host_schedule[iftar['host']].append({
                    'date': date,
                    'iftar_id': iftar_ids,
                    'guests': iftar['guests'],
                    'all_participants': iftar['all_participants']
                })
    
    # Save solution for each host
    total_scheduled_iftars = sum(len(iftar_ids) if isinstance(iftar_ids, list) else 1 for iftar_ids in schedule.values())
    solution_data = {
        'generated_at': datetime.now().isoformat(),
        'total_iftars_scheduled': total_scheduled_iftars,
        'hosts': {}
    }
    
    for host_name, iftars in host_schedule.items():
        host_data = {
            'name': host_name,
            'scheduled_iftars': sorted(iftars, key=lambda x: x['date']),
            'total_iftars': len(iftars)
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
    Generate a notification message for a host about their scheduled iftars.
    
    Args:
        host_name: Name of the host
        schedule_data: Host schedule data from the solution
    
    Returns:
        Formatted notification message
    """
    notification = f"""
{'='*70}
📧 IFTAR SCHEDULE NOTIFICATION
{'='*70}

Dear {host_name},

We're excited to inform you that your iftars have been scheduled!

{'='*70}
YOUR SCHEDULED IFTARS:
{'='*70}

"""
    
    for idx, iftar in enumerate(schedule_data['scheduled_iftars'], 1):
        notification += f"""
Iftar #{idx}
  📅 Date: {iftar['date']}
  👥 Guests: {', '.join(iftar['guests']) if iftar['guests'] else 'Just you'}
"""
    
    notification += f"""

{'='*70}
SUMMARY
{'='*70}
Total iftars scheduled: {schedule_data['total_iftars']}

Thank you for using Iftar Scheduler!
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
