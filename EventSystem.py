
class EventSystem:
    def __init__(self):
        self.refresh()

    def refresh(self):
        self.events = list()
        self.event_handlers = dict()
        
    def register_event_handler(self, event_type, handler_func):
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = list()
        self.event_handlers[event_type].append(handler_func)

    def cancel_event_handler(self, event_type):
        if event_type in self.event_handlers:
            del self.event_handlers[event_type]
    
    def trigger_event(self, event_type, **kwargs):
        self.events.append([event_type, kwargs])
        
    def handle_events(self):
        for event in self.events:
            event_type, parms = event
            for handler_func in self.event_handlers[event_type]:
                handler_func(parms)
        self.events = [] # release events
