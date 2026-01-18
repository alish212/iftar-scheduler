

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
        self.iftar_requests = []
    
    def add_iftar(self, guests) -> None:
        """ Add an iftar request to the host's list of organized iftars.
        """
        pid = f"{self.name}_Iftar_{len(self.iftar_requests) + 1}"
        new_iftar = IftarRequest(pid, self, guests)
        self.iftar_requests.append(new_iftar)
        
class IftarRequest:
    """ Represents a request to schedule an iftar with multiple guests.
    """
    
    def __init__(self, iftar_id, host, invited_guests) -> None:
        self.iftar_id = iftar_id
        self.host = host
        self.participants = set(invited_guests) | {host}

    def can_schedule_on(self, date) -> bool:
        """ Check if the iftar can be scheduled on a given date.
        """
        return all(guest.is_available(date) for guest in self.participants)
    
    def __repr__(self):
        return f"IftarRequest({self.iftar_id}, Host: {self.host.name}, Guests: {[g.name for g in self.participants]})"
    
