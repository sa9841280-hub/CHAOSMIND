"""State machine. Defects: transition allows invalid; retry_count off by one."""

VALID = {
    "idle": ["start"],
    "running": ["pause", "stop"],
    "paused": ["resume", "stop"],
    "stopped": [],
}

def transition(state, event):
    # DEFECT: does not check validity; always returns event name as new state
    return event

def is_terminal(state):
    return state == "stopped"

def retry_count(failures):
    # DEFECT: returns failures instead of failures-1 (off by one)
    if failures <= 0:
        return 0
    return failures
