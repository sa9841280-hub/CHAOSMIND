"""Workflow. Defect: skips a step on retry."""

def run_workflow(steps, retries):
    # DEFECT: on retry, skips first step (index starts at 1)
    results = []
    attempt = 0
    i = 0
    if retries > 0:
        i = 1
    while i < len(steps):
        results.append(steps[i]())
        i += 1
    return results

def rollback(history, n):
    return history[:-n] if n > 0 else list(history)
