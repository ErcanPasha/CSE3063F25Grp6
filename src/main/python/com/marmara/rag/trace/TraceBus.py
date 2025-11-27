# from .ITraceSink import ITraceSink # Eğer ayrı dosyalardaysa

class TraceBus:
    def __init__(self):
        self.sinks = [] # List<ITraceSink>

    def add_sink(self, sink):
        self.sinks.append(sink)

    def publish(self, event):
        for sink in self.sinks:
            sink.publish(event)