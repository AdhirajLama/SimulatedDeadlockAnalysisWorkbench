from .core import DeadlockSystem
from .menu import display_menu


def main():
    """Main program execution"""
    system = DeadlockSystem()
    scenario_loaded = False
    deadlock_detected = False
    
    print("\n" + "*"*60)
    print("WELCOME TO ADAPTIVE DEADLOCK DETECTION & RECOVERY SYSTEM")
    print("Developed by: BTech CSE 3rd Year Students")
    print("Course: Operating Systems (CS301)")
    print("*"*60)
    
    while True:
        display_menu()
        
        try:
            choice = input("\nEnter your choice (0-10): ").strip()
            
            if choice == '0':
                print("\n" + "="*60)
                print("Thank you for using Deadlock Detection System!")
                print("Project by: BTech CSE 3rd Year")
                print("="*60)
                break
            
            elif choice == '1':
                print("\n--- PREDEFINED SCENARIOS ---")
                print("1. Simple Circular Wait (3 Processes, 3 Resources)")
                print("2. Complex Deadlock (4 Processes, 4 Resources)")
                print("3. Banker's Algorithm Test (5 Processes, 3 Resources)")
                
                scenario_num = int(input("\nSelect scenario (1-3): "))
                if system.create_predefined_scenario(scenario_num):
                    scenario_loaded = True
                    deadlock_detected = False
                    print("\n✓ Scenario loaded successfully!")
                else:
                    print("\n✗ Failed to load scenario!")
            
            elif choice == '2':
                if system.create_custom_scenario():
                    scenario_loaded = True
                    deadlock_detected = False
                    print("\n✓ Custom scenario created successfully!")
                else:
                    print("\n✗ Failed to create custom scenario!")
            
            elif choice in ['3', '4', '5']:
                if not scenario_loaded:
                    print("\n⚠️  Please load a scenario first (Option 1 or 2)!")
                    continue
                
                if choice == '3':
                    deadlock_detected = system.detect_deadlock_rag()
                elif choice == '4':
                    deadlock_detected = system.detect_deadlock_bankers()
                elif choice == '5':
                    deadlock_detected = system.detect_deadlock_waitfor()
                
                if not deadlock_detected:
                    print("\n✓ System is safe. No recovery needed!")
            
            elif choice in ['6', '7', '8']:
                if not scenario_loaded:
                    print("\n⚠️  Please load a scenario first (Option 1 or 2)!")
                    continue
                
                if not deadlock_detected:
                    print("\n⚠️  Please detect deadlock first (Option 3, 4, or 5)!")
                    continue
                
                if choice == '6':
                    system.recover_process_termination()
                elif choice == '7':
                    system.recover_resource_preemption()
                elif choice == '8':
                    system.recover_aging_based()
                
                deadlock_detected = False  # After recovery, deadlock is resolved
            
            elif choice == '9':
                if not scenario_loaded:
                    print("\n⚠️  Please load a scenario first (Option 1 or 2)!")
                    continue
                
                system.analyze_parameters()
            
            elif choice == '10':
                if not scenario_loaded:
                    print("\n⚠️  Please load a scenario first (Option 1 or 2)!")
                    continue
                
                if not system.metrics['recovery_method']:
                    print("\n⚠️  Please complete deadlock detection and recovery first!")
                    continue
                
                system.visualize_results()
            
            else:
                print("\n✗ Invalid choice! Please enter a number between 0-10.")
        
        except ValueError:
            print("\n✗ Invalid input! Please enter a valid number.")
        except KeyboardInterrupt:
            print("\n\nProgram interrupted by user.")
            break
        except Exception as e:
            print(f"\n✗ An error occurred: {e}")
            print("Please try again.")
    
    print("\nProgram terminated.")
