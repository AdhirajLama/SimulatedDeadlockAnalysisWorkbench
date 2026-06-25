import time
import numpy as np


def recover_process_termination(system):
    print("\n" + "="*60)
    print("DEADLOCK RECOVERY: Process Termination")
    print("="*60)
    
    start_time = time.time()
    system.metrics['recovery_method'] = 'Process Termination'
    
    if not system.metrics['deadlocked_processes']:
        print("No deadlocked processes to terminate!")
        return
    
    deadlocked = system.metrics['deadlocked_processes']
    priorities = [(p, system.process_priority[p]) for p in deadlocked]
    victim = min(priorities, key=lambda x: x[1])
    
    print(f"\nTerminating P{victim[0]} (Priority: {victim[1]})")
    print(f"Before: Available = {system.available}")
    
    system.available += system.allocation[victim[0]]
    system.allocation[victim[0]] = np.zeros(system.num_resources, dtype=int)
    system.request[victim[0]] = np.zeros(system.num_resources, dtype=int)
    
    print(f"After: Available = {system.available}")
    
    system.metrics['recovery_time'] = time.time() - start_time
    system.metrics['processes_terminated'] = 1
    
    print(f"\n✓ Recovery Complete!")
    print(f"Recovery Time: {system.metrics['recovery_time']:.4f} seconds")
    print(f"Processes Terminated: {system.metrics['processes_terminated']}")


def recover_resource_preemption(system):
    print("\n" + "="*60)
    print("DEADLOCK RECOVERY: Resource Preemption")
    print("="*60)
    
    start_time = time.time()
    system.metrics['recovery_method'] = 'Resource Preemption'
    
    if not system.metrics['deadlocked_processes']:
        print("No deadlocked processes!")
        return
    
    deadlocked = system.metrics['deadlocked_processes']
    resources_preempted = 0
    
    print(f"\nPreempting resources from deadlocked processes...")
    
    for p in deadlocked:
        for r in range(system.num_resources):
            if system.allocation[p][r] > 0:
                preempt_amount = min(1, system.allocation[p][r])
                system.allocation[p][r] -= preempt_amount
                system.available[r] += preempt_amount
                resources_preempted += 1
                print(f"Preempted {preempt_amount} unit(s) of R{r} from P{p}")
                
                if all(system.available >= system.request[p]):
                    break
        if resources_preempted > 0:
            break
    
    system.metrics['recovery_time'] = time.time() - start_time
    system.metrics['resources_preempted'] = resources_preempted
    
    print(f"\n✓ Recovery Complete!")
    print(f"Recovery Time: {system.metrics['recovery_time']:.4f} seconds")
    print(f"Resources Preempted: {resources_preempted}")
    print(f"New Available: {system.available}")


def recover_aging_based(system):
    print("\n" + "="*60)
    print("DEADLOCK RECOVERY: Aging-Based Priority (Modern Method)")
    print("="*60)
    
    start_time = time.time()
    system.metrics['recovery_method'] = 'Aging-Based Recovery'
    
    if not system.metrics['deadlocked_processes']:
        print("No deadlocked processes!")
        return
    
    deadlocked = system.metrics['deadlocked_processes']
    scores = []
    
    print("\nProcess Aging Scores:")
    for p in deadlocked:
        score = system.process_age[p] * system.process_priority[p]
        scores.append((p, score, system.process_age[p], system.process_priority[p]))
        print(f"P{p}: Age={system.process_age[p]}, Priority={system.process_priority[p]}, Score={score}")
    
    scores.sort(key=lambda x: x[1], reverse=True)
    keep_process = scores[0][0]
    
    print(f"\nKeeping P{keep_process} (Highest Score: {scores[0][1]})")
    print(f"Terminating other deadlocked processes...")
    
    terminated = 0
    for p, _, _, _ in scores[1:]:
        print(f"  Terminating P{p}")
        system.available += system.allocation[p]
        system.allocation[p] = np.zeros(system.num_resources, dtype=int)
        system.request[p] = np.zeros(system.num_resources, dtype=int)
        terminated += 1
    
    system.metrics['recovery_time'] = time.time() - start_time
    system.metrics['processes_terminated'] = terminated
    
    print(f"\n✓ Recovery Complete!")
    print(f"Recovery Time: {system.metrics['recovery_time']:.4f} seconds")
    print(f"Processes Terminated: {terminated}")
    print(f"New Available: {system.available}")
