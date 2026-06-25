import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime


def analyze_parameters(system):
    print("\n" + "="*60)
    print("PARAMETER ANALYSIS")
    print("="*60)
    
    total_resources = sum(system.available) + sum(sum(system.allocation))
    allocated_resources = sum(sum(system.allocation))
    utilization = (allocated_resources / total_resources * 100) if total_resources > 0 else 0
    
    print(f"\n1. Resource Utilization:")
    print(f"   Total Resources: {total_resources}")
    print(f"   Allocated: {allocated_resources}")
    print(f"   Available: {sum(system.available)}")
    print(f"   Utilization: {utilization:.2f}%")
    
    print(f"\n2. Deadlock Detection Metrics:")
    print(f"   Detection Time: {system.metrics['detection_time']:.4f} seconds")
    print(f"   Deadlocked Processes: {len(system.metrics['deadlocked_processes'])}")
    print(f"   Percentage Deadlocked: {len(system.metrics['deadlocked_processes'])/system.num_processes*100:.2f}%")
    
    if system.metrics['recovery_method']:
        print(f"\n3. Recovery Metrics:")
        print(f"   Method Used: {system.metrics['recovery_method']}")
        print(f"   Recovery Time: {system.metrics['recovery_time']:.4f} seconds")
        print(f"   Processes Terminated: {system.metrics['processes_terminated']}")
        print(f"   Resources Preempted: {system.metrics['resources_preempted']}")
        
        total_time = system.metrics['detection_time'] + system.metrics['recovery_time']
        print(f"   Total Resolution Time: {total_time:.4f} seconds")
        system.metrics['total_time'] = total_time
    
    print(f"\n4. Resource Distribution Analysis:")
    for r in range(system.num_resources):
        total_r = system.available[r] + sum(system.allocation[:, r])
        alloc_r = sum(system.allocation[:, r])
        print(f"   R{r}: Total={total_r}, Allocated={alloc_r}, Available={system.available[r]}")
    
    return utilization


def visualize_results(system):
    print("\n" + "="*60)
    print("GENERATING GRAPHICAL ANALYSIS...")
    print("="*60)
    
    fig = plt.figure(figsize=(16, 10))
    fig.suptitle('Deadlock Detection & Recovery System - Analysis Report', 
                 fontsize=16, fontweight='bold')
    
    ax1 = plt.subplot(2, 3, 1)
    im1 = ax1.imshow(system.allocation, cmap='YlOrRd', aspect='auto')
    ax1.set_xlabel('Resources')
    ax1.set_ylabel('Processes')
    ax1.set_title('Resource Allocation Matrix')
    ax1.set_xticks(range(system.num_resources))
    ax1.set_yticks(range(system.num_processes))
    ax1.set_xticklabels([f'R{i}' for i in range(system.num_resources)])
    ax1.set_yticklabels([f'P{i}' for i in range(system.num_processes)])
    plt.colorbar(im1, ax=ax1, label='Units')
    
    for i in range(system.num_processes):
        for j in range(system.num_resources):
            ax1.text(j, i, system.allocation[i, j],
                      ha="center", va="center", color="black", fontsize=8)
    
    ax2 = plt.subplot(2, 3, 2)
    allocated = sum(sum(system.allocation))
    available = sum(system.available)
    sizes = [allocated, available]
    labels = ['Allocated', 'Available']
    colors = ['#ff6b6b', '#51cf66']
    explode = (0.1, 0)
    ax2.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%',
            shadow=True, startangle=90)
    ax2.set_title('Resource Utilization')
    
    ax3 = plt.subplot(2, 3, 3)
    processes = [f'P{i}' for i in range(system.num_processes)]
    status = ['Deadlocked' if i in system.metrics['deadlocked_processes'] else 'Safe' 
              for i in range(system.num_processes)]
    colors_status = ['#ff6b6b' if s == 'Deadlocked' else '#51cf66' for s in status]
    ax3.bar(processes, [1]*system.num_processes, color=colors_status)
    ax3.set_ylabel('Status')
    ax3.set_title('Process Deadlock Status')
    ax3.set_ylim(0, 1.5)
    ax3.set_yticks([])
    
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor='#ff6b6b', label='Deadlocked'),
                      Patch(facecolor='#51cf66', label='Safe')]
    ax3.legend(handles=legend_elements, loc='upper right')
    
    ax4 = plt.subplot(2, 3, 4)
    times = [system.metrics['detection_time'], system.metrics['recovery_time']]
    labels_time = ['Detection Time', 'Recovery Time']
    colors_time = ['#4dabf7', '#f783ac']
    bars = ax4.bar(labels_time, times, color=colors_time)
    ax4.set_ylabel('Time (seconds)')
    ax4.set_title('Detection & Recovery Time Analysis')
    
    for bar in bars:
        height = bar.get_height()
        ax4.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.4f}s', ha='center', va='bottom')
    
    ax5 = plt.subplot(2, 3, 5)
    resources_allocated = [sum(system.allocation[:, r]) for r in range(system.num_resources)]
    resources_available = [system.available[r] for r in range(system.num_resources)]
    resource_labels = [f'R{i}' for i in range(system.num_resources)]
    
    x_pos = np.arange(len(resource_labels))
    ax5.bar(x_pos, resources_allocated, label='Allocated', color='#ff6b6b')
    ax5.bar(x_pos, resources_available, bottom=resources_allocated, 
            label='Available', color='#51cf66')
    ax5.set_xlabel('Resources')
    ax5.set_ylabel('Units')
    ax5.set_title('Resource Distribution')
    ax5.set_xticks(x_pos)
    ax5.set_xticklabels(resource_labels)
    ax5.legend()
    
    ax6 = plt.subplot(2, 3, 6)
    ax6.axis('off')
    
    summary_text = f"""
        SUMMARY METRICS
        {'='*40}
        
        Detection Method: RAG / Banker's / Wait-For
        Recovery Method: {system.metrics['recovery_method']}
        
        Deadlocked Processes: {len(system.metrics['deadlocked_processes'])}
        Processes Terminated: {system.metrics['processes_terminated']}
        Resources Preempted: {system.metrics['resources_preempted']}
        
        Detection Time: {system.metrics['detection_time']:.4f}s
        Recovery Time: {system.metrics['recovery_time']:.4f}s
        Total Time: {system.metrics['total_time']:.4f}s
        
        System Status: {'RECOVERED' if system.metrics['recovery_method'] else 'DETECTED'}
        """
    
    ax6.text(0.1, 0.5, summary_text, fontsize=10, family='monospace',
            verticalalignment='center')
    ax6.set_title('Recovery Summary', fontweight='bold')
    
    plt.tight_layout()
    filename = f"deadlock_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"✓ Graph saved as: {filename}")
    
    plt.show()
    print("✓ Graphical analysis displayed successfully!")
