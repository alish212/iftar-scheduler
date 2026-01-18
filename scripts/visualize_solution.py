import json
from datetime import datetime
from collections import defaultdict


def visualize_schedule(schedule, hosts):
    """
    Visualize the party schedule in a human-readable format.
    
    Args:
        schedule: Dictionary mapping dates to party_ids
        hosts: List of Host objects
    """
    if not schedule:
        print("No schedule found.")
        return
    
    # Create a mapping of party_id to party details
    party_details = {}
    for host in hosts:
        for party in host.party_requests:
            party_details[party.party_id] = {
                'party_id': party.party_id,
                'host': host.name,
                'guests': [g.name for g in party.participants if g.name != host.name]
            }
    
    # Group by date
    schedule_by_date = defaultdict(list)
    for date, party_ids in schedule.items():
        # Handle both single party_id and list of party_ids
        if isinstance(party_ids, list):
            for party_id in party_ids:
                if party_id in party_details:
                    schedule_by_date[date].append(party_details[party_id])
        else:
            if party_ids in party_details:
                schedule_by_date[date].append(party_details[party_ids])
    
    # Print visualization
    # print("\n" + "="*80)
    # print("PARTY SCHEDULE VISUALIZATION".center(80))
    # print("="*80 + "\n")
    
    # for date in sorted(schedule_by_date.keys()):
    #     print(f"\n📅 {date}")
    #     print("-" * 80)
    #     for party in schedule_by_date[date]:
    #         print(f"  🎉 {party['party_id']}")
    #         print(f"     Host: {party['host']}")
    #         print(f"     Guests: {', '.join(party['guests']) if party['guests'] else 'No additional guests'}")
    
    # print("\n" + "="*80)
    total_scheduled = sum(len(parties) for parties in schedule_by_date.values())
    print(f"Total Parties Scheduled: {total_scheduled}")
    print("="*80 + "\n")


def create_visual_html(schedule, hosts, output_file='schedule_visualization.html'):
    """
    Create an HTML visualization of the schedule.
    
    Args:
        schedule: Dictionary mapping dates to party_ids
        hosts: List of Host objects
        output_file: Path to save the HTML file
    """
    if not schedule:
        print("No schedule to visualize.")
        return
    
    # Create a mapping of party_id to party details
    party_details = {}
    for host in hosts:
        for party in host.party_requests:
            party_details[party.party_id] = {
                'party_id': party.party_id,
                'host': host.name,
                'guests': [g.name for g in party.participants if g.name != host.name]
            }
    
    # Group by date
    schedule_by_date = defaultdict(list)
    for date, party_ids in schedule.items():
        # Handle both single party_id and list of party_ids
        if isinstance(party_ids, list):
            for party_id in party_ids:
                if party_id in party_details:
                    schedule_by_date[date].append(party_details[party_id])
        else:
            if party_ids in party_details:
                schedule_by_date[date].append(party_details[party_ids])
    
    # Create HTML
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Party Schedule Visualization</title>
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
            .party-card {
                background-color: #f9f9f9;
                border-left: 5px solid #e74c3c;
                padding: 12px;
                margin: 10px 0;
                border-radius: 4px;
            }
            .party-id {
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
        <h1>🎉 Party Schedule Visualization</h1>
        <div class="schedule-container">
    """
    
    # Add each date section
    for date in sorted(schedule_by_date.keys()):
        html_content += f"""
            <div class="date-section">
                <div class="date-header">📅 {date}</div>
        """
        for party in schedule_by_date[date]:
            guests_text = ', '.join(party['guests']) if party['guests'] else 'No additional guests'
            html_content += f"""
                <div class="party-card">
                    <div class="party-id">{party['party_id']}</div>
                    <div class="host-name">Host: {party['host']}</div>
                    <div class="guests-list">Guests: {guests_text}</div>
                </div>
            """
        html_content += "</div>"
    
    html_content += f"""
        </div>
        <div class="summary">
            <strong>Total Parties Scheduled: {sum(len(parties) for parties in schedule_by_date.values())}</strong>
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
