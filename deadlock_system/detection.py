import time
from collections import defaultdict


def detect_deadlock_rag(system):
    print("\n" + "="*60)
    print("DEADLOCK DETECTION: Resource Allocation Graph (RAG)")
    print("="*60)
    
    start_time = time.time()
    
    graph = defaultdict(list)
    in_degree = defaultdict(int)
    
    for i in range(system.num_processes):
        for j in range(system.num_resources):
            if system.request[i][j] > 0:
                process_node = f"P{i}"
                resource_node = f"R{j}"
                graph[process_node].append(resource_node)
                in_degree[resource_node] += 1
    
    for i in range(system.num_processes):
        for j in range(system.num_resources):
            if system.allocation[i][j] > 0:
                resource_node = f"R{j}"
                process_node = f"P{i}"
                graph[resource_node].append(process_node)
                in_degree[process_node] += 1
    
    visited = set()
    rec_stack = set()
    deadlocked = []
    
    def dfs(node, path):
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in graph[node]:
            if neighbor not in visited:
                if dfs(neighbor, path):
                    return True
            elif neighbor in rec_stack:
                # Neighbor is in the recursion stack. It might not belong to the
                # current path list if this is a cross-edge to another active branch.
                if neighbor in path:
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:]
                    for n in cycle:
                        if n.startswith('P'):
                            p_num = int(n[1:])
                            if p_num not in deadlocked:
                                deadlocked.append(p_num)
                # Regardless, a back-edge implies a cycle exists in the RAG
                return True
        
        rec_stack.remove(node)
        return False
    
    all_nodes = list(set(list(graph.keys()) + [n for neighbors in graph.values() for n in neighbors]))
    for node in all_nodes:
        if node not in visited:
            dfs(node, [])
    
    system.metrics['detection_time'] = time.time() - start_time
    system.metrics['deadlocked_processes'] = sorted(deadlocked)
    
    print(f"\nDetection Time: {system.metrics['detection_time']:.4f} seconds")
    
    if deadlocked:
        print(f"⚠️  DEADLOCK DETECTED!")
        print(f"Deadlocked Processes: {['P' + str(p) for p in deadlocked]}")
        return True
    else:
        print("✓ No Deadlock Detected - System is Safe!")
        return False


def detect_deadlock_bankers(system):
    print("\n" + "="*60)
    print("DEADLOCK DETECTION: Banker's Algorithm")
    print("="*60)
    
    start_time = time.time()
    
    need = system.max_need - system.allocation
    
    print("\nNeed Matrix (Max - Allocation):")
    print("Process  ", end="")
    for j in range(system.num_resources):
        print(f"R{j}  ", end="")
    print()
    for i in range(system.num_processes):
        print(f"P{i}       ", end="")
        for j in range(system.num_resources):
            print(f"{need[i][j]}   ", end="")
        print()
    
    work = system.available.copy()
    finish = [False] * system.num_processes
    safe_sequence = []
    
    while True:
        found = False
        for i in range(system.num_processes):
            if not finish[i] and all(need[i] <= work):
                work += system.allocation[i]
                finish[i] = True
                safe_sequence.append(i)
                found = True
                print(f"\nP{i} can finish. Work = {work}")
                break
        if not found:
            break
    
    system.metrics['detection_time'] = time.time() - start_time
    deadlocked = [i for i in range(system.num_processes) if not finish[i]]
    system.metrics['deadlocked_processes'] = deadlocked
    
    print(f"\nDetection Time: {system.metrics['detection_time']:.4f} seconds")
    
    if deadlocked:
        print(f"⚠️  DEADLOCK DETECTED!")
        print(f"Deadlocked Processes: {['P' + str(p) for p in deadlocked]}")
        print(f"Safe Sequence (Partial): {['P' + str(p) for p in safe_sequence]}")
        return True
    else:
        print(f"✓ No Deadlock - Safe Sequence Found: {['P' + str(p) for p in safe_sequence]}")
        return False


def detect_deadlock_waitfor(system):
    print("\n" + "="*60)
    print("DEADLOCK DETECTION: Wait-For Graph")
    print("="*60)
    
    start_time = time.time()
    
    wait_for = defaultdict(list)
    
    for i in range(system.num_processes):
        for j in range(system.num_resources):
            if system.request[i][j] > 0:
                for k in range(system.num_processes):
                    if k != i and system.allocation[k][j] > 0:
                        wait_for[i].append(k)
    
    print("\nWait-For Graph:")
    for process, waiting in wait_for.items():
        if waiting:
            print(f"P{process} waits for: {['P' + str(p) for p in waiting]}")
    
    visited = set()
    rec_stack = set()
    deadlocked = []
    
    def dfs_cycle(node, path):
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in wait_for[node]:
            if neighbor not in visited:
                if dfs_cycle(neighbor, path):
                    return True
            elif neighbor in rec_stack:
                # Neighbor might not be in the current path if it's a cross-edge
                if neighbor in path:
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:]
                    for p in cycle:
                        if p not in deadlocked:
                            deadlocked.append(p)
                return True
        
        rec_stack.remove(node)
        return False
    
    for node in range(system.num_processes):
        if node not in visited:
            dfs_cycle(node, [])
    
    system.metrics['detection_time'] = time.time() - start_time
    system.metrics['deadlocked_processes'] = sorted(deadlocked)
    
    print(f"\nDetection Time: {system.metrics['detection_time']:.4f} seconds")
    
    if deadlocked:
        print(f"⚠️  DEADLOCK DETECTED!")
        print(f"Deadlocked Processes: {['P' + str(p) for p in deadlocked]}")
        return True
    else:
        print("✓ No Deadlock Detected!")
        return False
