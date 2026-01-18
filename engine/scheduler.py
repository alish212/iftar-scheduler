import json
import pulp
import os
import random

from engine.guests import Guest, Host

# context for copilot: This problem solves party scheduling using constrained integer programming.

class SchedulerEngine:
    """Solves Constrained Integer Programming for Maximizing the total number of organized parties
    """
    
    def __init__(self, hosts) -> None:
        self.hosts = hosts
        self.problem = pulp.LpProblem("Party_Scheduler", pulp.LpMaximize)
        self.party_vars = {} # Maps(party_id, day) -> binary variable indicating if party is scheduled on that day
        self.valid_options = [] # Flattened lis of valid slots
        
    def _pre_process(self) -> None:
        """ Pruning Phase: Generate only valid decision variables and shuffle for better solver performance.
        """
        for host in self.hosts:
            for party in host.party_requests:
                for date in host.available_dates:
                    if party.can_schedule_on(date):
                        self.valid_options.append((party, date))
        
        # Shuffle valid options to randomize variable ordering
        # This can help solver escape poor branch-and-bound paths
        random.shuffle(self.valid_options)
        print(f"✓ Shuffled {len(self.valid_options)} valid party-date options")
                        
    def _build_constrains(self) -> None:
        # 1. Create Binary Varaibles 
        for party, date in self.valid_options:
            self.party_vars[(party, date)] = pulp.LpVariable(f"x_{party.party_id}_{date}", cat='Binary')
            
        # 2. Constraint: Each party can be scheduled at most once
        all_parties = {p for p, d in self.valid_options}
        for party in all_parties:
            relevant_vars = [self.party_vars[(p,d)] for p, d in self.valid_options if p == party]
            self.problem += pulp.lpSum(relevant_vars) <= 1
            
        # 3. Constraint: A guest can attend at most one party per day
        guest_date_map = {}
        for party, date in self.valid_options:
            for guest in party.participants:
                if (guest.name, date) not in guest_date_map:
                    guest_date_map[(guest.name, date)] = []
                guest_date_map[(guest.name, date)].append(self.party_vars[(party, date)])
        for (guest_name, date), vars_list in guest_date_map.items():
            self.problem += pulp.lpSum(vars_list) <= 1  
            
    def solve(self) -> dict:
        """ Solve the scheduling problem.
        """
        self._pre_process()
        self._build_constrains()
        
        # Objective: Maximize the number of scheduled parties
        self.problem += pulp.lpSum(self.party_vars.values())
        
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
            all_parties = {p.party_id for host in self.hosts for p in host.party_requests}
            scheduled_parties = set()
            for parties_list in schedule.values():
                scheduled_parties.update(parties_list)
            
            unscheduled_parties = all_parties - scheduled_parties
            
            print(f"\n📊 Scheduling Summary:")
            print(f"  Total parties: {len(all_parties)}")
            print(f"  Scheduled parties: {len(scheduled_parties)}")
            print(f"  Unscheduled parties: {len(unscheduled_parties)}")
            stats["total_parties"] = len(all_parties)
            stats["scheduled_parties"] = len(scheduled_parties)
            stats["unscheduled_parties"] = len(unscheduled_parties)
            
            if unscheduled_parties:
                print(f"\n❌ Unscheduled parties ({len(unscheduled_parties)}):")
                for party_id in sorted(unscheduled_parties):
                    print(f"    - {party_id}")
        
        return schedule, stats
    
    def _format_results(self, status) -> dict:
        """ Format the results into a readable dictionary.
        """
        if pulp.LpStatus[status] != 'Optimal':
            return None
        
        schedule = {}
        for (party, date), var in self.party_vars.items():
            if pulp.value(var) == 1:
                if date not in schedule:
                    schedule[date] = []
                schedule[date].append(party.party_id)
        return schedule

def load_host_from_json(file_path):
    with open(file_path, 'r') as file:
        # TODO: check for load errors
        host_data = json.load(file)['host']
        host = Host(host_data['name'], available_dates=host_data['available_dates'])
        for party in host_data['parties']:
            guests = [Guest(guest_name) for guest_name in party['guests']]
            host.add_party(guests)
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
    host = load_host_from_json('data/Alice_parties.json')
    
    hosts = [host]
    # Initialize the scheduler
    scheduler = SchedulerEngine(hosts=hosts)
    result = scheduler.solve()
    print("Scheduled Parties:", result)
