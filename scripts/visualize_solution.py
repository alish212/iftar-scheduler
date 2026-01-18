import json
from datetime import datetime
from collections import defaultdict


def visualize_schedule(schedule, hosts):
    """
    Visualize the iftar schedule in a human-readable format.
    
    Args:
        schedule: Dictionary mapping dates to iftar_ids
        hosts: List of Host objects
    """
    if not schedule:
        print("No schedule found.")
        return
    
    # Create a mapping of iftar_id to iftar details
    iftar_details = {}
    for host in hosts:
        for iftar in host.iftar_requests:
            iftar_details[iftar.iftar_id] = {
                'iftar_id': iftar.iftar_id,
                'host': host.name,
                'guests': [g.name for g in iftar.participants if g.name != host.name]
            }
    
    # Group by date
    schedule_by_date = defaultdict(list)
    for date, iftar_ids in schedule.items():
        # Handle both single iftar_id and list of iftar_ids
        if isinstance(iftar_ids, list):
            for iftar_id in iftar_ids:
                if iftar_id in iftar_details:
                    schedule_by_date[date].append(iftar_details[iftar_id])
        else:
            if iftar_ids in iftar_details:
                schedule_by_date[date].append(iftar_details[iftar_ids])
    
    # Print visualization
    # print("\n" + "="*80)
    # print("IFTAR SCHEDULE VISUALIZATION".center(80))
    # print("="*80 + "\n")
    
    # for date in sorted(schedule_by_date.keys()):
    #     print(f"\n📅 {date}")
    #     print("-" * 80)
    #     for iftar in schedule_by_date[date]:
    #         print(f"  🎉 {iftar['iftar_id']}")
    #         print(f"     Host: {iftar['host']}")
    #         print(f"     Guests: {', '.join(iftar['guests']) if iftar['guests'] else 'No additional guests'}")
    
    # print("\n" + "="*80)
    total_scheduled = sum(len(iftars) for iftars in schedule_by_date.values())
    print(f"Total Iftars Scheduled: {total_scheduled}")
    print("="*80 + "\n")


def create_visual_html(schedule, hosts, output_file='schedule_visualization.html'):
    """
    Create an HTML visualization of the schedule.
    
    Args:
        schedule: Dictionary mapping dates to iftar_ids
        hosts: List of Host objects
        output_file: Path to save the HTML file
    """
    if not schedule:
        print("No schedule to visualize.")
        return
    
    # Create a mapping of iftar_id to iftar details
    iftar_details = {}
    for host in hosts:
        for iftar in host.iftar_requests:
            iftar_details[iftar.iftar_id] = {
                'iftar_id': iftar.iftar_id,
                'host': host.name,
                'guests': [g.name for g in iftar.participants if g.name != host.name]
            }
    
    # Group by date
    schedule_by_date = defaultdict(list)
    for date, iftar_ids in schedule.items():
        # Handle both single iftar_id and list of iftar_ids
        if isinstance(iftar_ids, list):
            for iftar_id in iftar_ids:
                if iftar_id in iftar_details:
                    schedule_by_date[date].append(iftar_details[iftar_id])
        else:
            if iftar_ids in iftar_details:
                schedule_by_date[date].append(iftar_details[iftar_ids])
    
    # Create HTML
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Iftar Schedule Visualization</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
            }
            h1 {
                text-align: center;
                color: #333;
            }
            .schedule-container {
                max-width: 900px;
                margin: 0 auto;
            }
            .date-section {
                background-color: white;
                margin: 20px 0;
                padding: 15px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .date-header {
                font-size: 20px;
                font-weight: bold;
                color: #2c3e50;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
                margin-bottom: 15px;
            }
            .iftar-card {
                background-color: #f9f9f9;
                border-left: 5px solid #e74c3c;
                padding: 12px;
                margin: 10px 0;
                border-radius: 4px;
            }
            .iftar-id {
                font-weight: bold;
                color: #c0392b;
                font-size: 16px;
            }
            .host-name {
                color: #27ae60;
                font-weight: bold;
                margin-top: 5px;
            }
            .guests-list {
                color: #555;
                margin-top: 5px;
            }
            .summary {
                text-align: center;
                margin-top: 30px;
                padding: 15px;
                background-color: white;
                border-radius: 8px;
                font-size: 18px;
            }
        </style>
    </head>
    <body>
        <h1>🎉 Iftar Schedule Visualization</h1>
        <div class="schedule-container">
    """
    
    # Add each date section
    for date in sorted(schedule_by_date.keys()):
        html_content += f"""
            <div class="date-section">
                <div class="date-header">📅 {date}</div>
        """
        for iftar in schedule_by_date[date]:
            guests_text = ', '.join(iftar['guests']) if iftar['guests'] else 'No additional guests'
            html_content += f"""
                <div class="iftar-card">
                    <div class="iftar-id">{iftar['iftar_id']}</div>
                    <div class="host-name">Host: {iftar['host']}</div>
                    <div class="guests-list">Guests: {guests_text}</div>
                </div>
            """
        html_content += "</div>"
    
    html_content += f"""
        </div>
        <div class="summary">
            <strong>Total Iftars Scheduled: {sum(len(iftars) for iftars in schedule_by_date.values())}</strong>
        </div>
    </body>
    </html>
    """
    
    # Write using UTF-8 to support emoji and other unicode characters
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"\n✅ HTML visualization saved to {output_file}")


if __name__ == "__main__":
    # Example usage
    print("Import this module and use visualize_schedule() or create_visual_html() functions.")
