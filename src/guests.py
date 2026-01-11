

class Guest:
    """ Represents a human being with constraints.
    """
    
    def __init__(self, name, busy_dates=None) -> None:
        self.name = name
        self.busy_dates = set(busy_dates) if busy_dates else None
    
    def is_available(self, date) -> bool:
        """ Check if the guest is available on a given date.
        """
        if self.busy_dates is None:
            return True
        return date not in self.busy_dates
    
class Host(Guest):
    """ Represents a host who can organize parties.
    """

    def __init__(self, name, available_dates, busy_dates=None) -> None:
        super().__init__(name, busy_dates)
        self.available_dates = set(available_dates)
        self.party_requests = []
    
    def add_party(self, guests) -> None:
        """ Add a party request to the host's list of organized parties.
        """
        pid = f"{self.name}_Party_{len(self.party_requests) + 1}"
        new_part = PartyRequest(pid, self, guests)
        self.party_requests.append(new_part)
        
class PartyRequest:
    """ Represents a request to schedule a party with multiple guests.
    """
    
    def __init__(self, party_id, host, invited_guests) -> None:
        self.party_id = party_id
        self.host = host
        self.participants = set(invited_guests) | {host}

    def can_schedule_on(self, date) -> bool:
        """ Check if the party can be scheduled on a given date.
        """
        return all(guest.is_available(date) for guest in self.participants)
    
    def __repr__(self):
        return f"PartyRequest({self.party_id}, Host: {self.host.name}, Guests: {[g.name for g in self.participants]})"
    
