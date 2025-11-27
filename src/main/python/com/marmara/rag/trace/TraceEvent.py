import time

class TraceEvent:
    def __init__(self, stage, inputs):
        self.stage = stage
        self.inputs = inputs
        self.timestamp = int(time.time() * 1000)
        self.outputs = None
        self.duration_ms = 0
        self.error = None

    def set_outputs(self, outputs):
        self.outputs = outputs

    def set_duration_ms(self, duration_ms):
        self.duration_ms = duration_ms

    def set_error(self, error):
        self.error = error

    # Getters
    def get_stage(self): return self.stage
    def get_timestamp(self): return self.timestamp
    def get_inputs(self): return self.inputs
    def get_outputs(self): return self.outputs
    def get_duration_ms(self): return self.duration_ms
    def get_error(self): return self.error

    # JSON serileştirme için yardımcı metot (Jackson yerine kullanılır)
    def to_dict(self):
        return {
            "stage": self.stage,
            "timestamp": self.timestamp,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "durationMs": self.duration_ms,
            "error": self.error
        }