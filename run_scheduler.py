import sys
import os

# Add the src directory to the path so we can import from it
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from engine.scheduler import SchedulerEngine, load_hosts_from_directory
from scripts.visualize_solution import visualize_schedule, create_visual_html
from scripts.save_and_notify import save_solution, send_notifications_to_console, save_notifications_to_file


def run_full_pipeline(dir_path):
    """
    Run the complete party scheduling pipeline:
    1. Load hosts from JSON
    2. Solve the scheduling problem
    3. Visualize the solution
    4. Save the solution
    5. Notify hosts
    
    Args:
        json_file_path: Path to the JSON file with host and party data
    """
    print("🎉 Starting Party Scheduler Pipeline...\n")
    
    # Step 1: Load hosts from JSON
    hosts = load_hosts_from_directory(dir_path)
    # Step 2: Solve the scheduling problem
    print("INFO: Solving party scheduling problem...")
    scheduler = SchedulerEngine(hosts=hosts)
    schedule, stats = scheduler.solve()
    
    if not schedule:
        print("ERROR: No valid schedule found!")
        return
        
    # Step 3: Visualize the solution
    print("📊 Creating visualizations...")
    visualize_schedule(schedule, hosts)
    # Ensure output directory exists and pass a full file path to the HTML creator
    os.makedirs('data', exist_ok=True)
    html_path = os.path.join('data', 'schedule_visualization.html')
    create_visual_html(schedule, hosts, output_file=html_path)
    
    # Step 4: Save the solution
    print("\nINFO: Saving solution files...")
    solutions_dir = os.path.join('data', 'solutions')
    solution_data = save_solution(schedule, hosts, output_dir=solutions_dir)
    
    # Step 5: Notify hosts
    print("\nINFO: Generating notifications...")
    save_notifications_to_file(solution_data, output_dir=solutions_dir)
    
    print("\n✨ Pipeline completed successfully!")

    print(f"\n✅ Solution Summary:"
          f"\n  - Total Parties: {stats.get('total_parties', 0)}"
          f"\n  - Total Parties Scheduled: {stats.get('scheduled_parties', 0)}"
          f"\n  - Total Parties Unscheduled: {stats.get('unscheduled_parties', 0)}"
            )

if __name__ == "__main__":
    # Example usage - modify the path to your JSON file
    json_dir = 'data'  # Update this path
    
    if not os.path.exists(json_dir):
        print(f"Error: Directory {json_dir} not found!")
        print("Please provide the correct path to your JSON directory.")
    else:
        run_full_pipeline(json_dir)