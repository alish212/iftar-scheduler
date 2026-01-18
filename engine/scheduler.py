import json
import pulp
import os
import random

from engine.guests import Guest, Host

# context for copilot: This problem solves iftar scheduling using constrained integer programming.

class SchedulerEngine:
    """Solves Constrained Integer Programming for Maximizing the total number of organized iftars
    """
    
    def __init__(self, hosts) -> None:
        self.hosts = hosts
        self.problem = pulp.LpProblem("Iftar_Scheduler", pulp.LpMaximize)
        self.iftar_vars = {} # Maps(iftar_id, day) -> binary variable indicating if iftar is scheduled on that day
        self.valid_options = [] # Flattened lis of valid slots
        
    def _pre_process(self) -> None:
        """ Pruning Phase: Generate only valid decision variables and shuffle for better solver performance.
        """
        for host in self.hosts:
            for iftar in host.iftar_requests:
                for date in host.available_dates:
                    if iftar.can_schedule_on(date):
                        self.valid_options.append((iftar, date))
        
        # Shuffle valid options to randomize variable ordering
        # This can help solver escape poor branch-and-bound paths
        random.shuffle(self.valid_options)
        print(f"✓ Shuffled {len(self.valid_options)} valid iftar-date options")
                        
    def _build_constrains(self) -> None:
        # 1. Create Binary Varaibles 
        for iftar, date in self.valid_options:
            self.iftar_vars[(iftar, date)] = pulp.LpVariable(f"x_{iftar.iftar_id}_{date}", cat='Binary')
            
        # 2. Constraint: Each iftar can be scheduled at most once
        all_iftars = {p for p, d in self.valid_options}
        for iftar in all_iftars:
            relevant_vars = [self.iftar_vars[(p,d)] for p, d in self.valid_options if p == iftar]
            self.problem += pulp.lpSum(relevant_vars) <= 1
            
        # 3. Constraint: A guest can attend at most one iftar per day
        guest_date_map = {}
        for iftar, date in self.valid_options:
            for guest in iftar.participants:
                if (guest.name, date) not in guest_date_map:
                    guest_date_map[(guest.name, date)] = []
                guest_date_map[(guest.name, date)].append(self.iftar_vars[(iftar, date)])
        for (guest_name, date), vars_list in guest_date_map.items():
            self.problem += pulp.lpSum(vars_list) <= 1  
            
    def solve(self) -> dict:
        """ Solve the scheduling problem.
        """
        self._pre_process()
        self._build_constrains()
        
        # Objective: Maximize the number of scheduled iftars
        self.problem += pulp.lpSum(self.iftar_vars.values())
        
        # Solve the problem
        status = self.problem.solve(
                pulp.PULP_CBC_CMD(
                msg=1,
                timeLimit=30,  # Set max time (seconds)
                gapRel=0.05,   # Accept 5% gap from optimum
                threads=4     # Use parallel threads
            )
        )
        print(f"Solver Status: {pulp.LpStatus[status]}")

        schedule = self._format_results(status)
        
        # Print scheduling summary
        stats = {}
        if schedule:
            all_iftars = {p.iftar_id for host in self.hosts for p in host.iftar_requests}
            scheduled_iftars = set()
            for iftars_list in schedule.values():
                scheduled_iftars.update(iftars_list)
            
            unscheduled_iftars = all_iftars - scheduled_iftars
            
            print(f"\n📊 Scheduling Summary:")
            print(f"  Total iftars: {len(all_iftars)}")
            print(f"  Scheduled iftars: {len(scheduled_iftars)}")
            print(f"  Unscheduled iftars: {len(unscheduled_iftars)}")
            stats["total_parties"] = len(all_iftars)
            stats["scheduled_parties"] = len(scheduled_iftars)
            stats["unscheduled_parties"] = len(unscheduled_iftars)
            
            if unscheduled_iftars:
                print(f"\n❌ Unscheduled iftars ({len(unscheduled_iftars)}):")
                for iftar_id in sorted(unscheduled_iftars):
                    print(f"    - {iftar_id}")
        
        return schedule, stats
    
    def _format_results(self, status) -> dict:
        """ Format the results into a readable dictionary.
        """
        if pulp.LpStatus[status] != 'Optimal':
            return None
        
        schedule = {}
        for (iftar, date), var in self.iftar_vars.items():
            if pulp.value(var) == 1:
                if date not in schedule:
                    schedule[date] = []
                schedule[date].append(iftar.iftar_id)
        return schedule

def load_host_from_json(file_path):
    with open(file_path, 'r') as file:
        # TODO: check for load errors
        host_data = json.load(file)['host']
        host = Host(host_data['name'], available_dates=host_data['available_dates'])
        for iftar in host_data['iftars']:
            guests = [Guest(guest_name) for guest_name in iftar['guests']]
            host.add_iftar(guests)
    return host


def load_hosts_from_directory(dir_path):
    """Load all host JSON files from a directory and return a list of Host objects.

    Assumes each JSON file contains a single host object under the top-level key "host".
    This function simply calls `load_host_from_json` for each `.json` file in `dir_path`.
    """
    hosts = []
    if not os.path.isdir(dir_path):
        raise ValueError(f"Directory not found: {dir_path}")

    for entry in sorted(os.listdir(dir_path)):
        if not entry.lower().endswith('.json'):
            continue
        path = os.path.join(dir_path, entry)
        try:
            print(f'path = {path}')
            host = load_host_from_json(path)
            hosts.append(host)
        except Exception as e:
            print(f"Error! {path}: failed to load host ({e})")
            raise RuntimeError(e)

    return hosts

if __name__ == "__main__":
    # Load hosts from JSON file
    host = load_host_from_json('data/Alice_iftars.json')
    
    hosts = [host]
    # Initialize the scheduler
    scheduler = SchedulerEngine(hosts=hosts)
    result = scheduler.solve()
    print("Scheduled Parties:", result)
