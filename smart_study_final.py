import os

FILENAME = "tasks.txt"
WIDTH = 79  # width of the whole screen layout (fits a normal terminal)
MAX_DAILY_HOURS = 8  # used for the workload warning in the study plan


# ==============================================================================
# 1. OBJECT MODELING (EL Activity 6: Encapsulation, Inheritance & Composition)
# ==============================================================================
class Task:
    """Represents a single academic study task (Base Class)."""

    def __init__(self, name, subject, days_left, estimated_hours,
                 daily_hours=None, priority=None, completed=False):
        self.name = name
        self.subject = subject
        self.days_left = int(days_left)
        self.estimated_hours = round(float(estimated_hours), 2)
        self.completed = bool(completed)

        if daily_hours is None or priority is None:
            self.daily_hours, self.priority = self.calculate_priority()
        else:
            self.daily_hours = round(float(daily_hours), 2)
            self.priority = priority

    def calculate_priority(self):
        """EL Activity 5 (Decision Tree): Computes daily hours and priority."""
        if self.days_left <= 0:
            daily_hours = self.estimated_hours
        else:
            daily_hours = self.estimated_hours / self.days_left

        if self.days_left <= 1 or daily_hours >= 3.0:
            priority = "HIGH"
        elif daily_hours >= 1.5:
            priority = "MEDIUM"
        else:
            priority = "LOW"

        return round(daily_hours, 2), priority

    def mark_completed(self):
        """Marks this task as completed."""
        self.completed = True

    def to_line(self):
        """Formats the task as a comma-separated line for tasks.txt."""
        return (f"{self.name},{self.subject},{self.days_left},{self.estimated_hours},"
                f"{self.daily_hours},{self.priority},{self.completed}\n")


class UrgentTask(Task):
    """Subclass demonstrating inheritance for same-day/overdue tasks."""

    def __init__(self, name, subject, estimated_hours):
        super().__init__(name, subject, days_left=0, estimated_hours=estimated_hours)
        self.priority = "HIGH"


# ==============================================================================
# 2. FILE HANDLING (EL Activity 3: Sub-problem 1 - Persistence)
# ==============================================================================
def load_tasks():
    """
    Reads tasks from tasks.txt line-by-line.
    Format per line: name,subject,days_left,estimated_hours,daily_hours,priority,completed
    """
    tasks = []
    if not os.path.exists(FILENAME):
        return tasks

    try:
        with open(FILENAME, mode="r") as file:
            for line in file:
                cleaned_line = line.strip()
                if not cleaned_line:
                    continue

                parts = cleaned_line.split(",")
                if len(parts) == 7:
                    tasks.append(Task(
                        name=parts[0],
                        subject=parts[1],
                        days_left=int(parts[2]),
                        estimated_hours=float(parts[3]),
                        daily_hours=float(parts[4]),
                        priority=parts[5],
                        completed=parts[6].lower() == "true"
                    ))
    except Exception as e:
        print(f"Notice: Could not read existing text file ({e}). Starting with empty list.")
        return []

    return tasks


def save_tasks(tasks):
    """Saves the tasks list to tasks.txt using comma-separated text formatting."""
    try:
        with open(FILENAME, mode="w") as file:
            for t in tasks:
                file.write(t.to_line())
    except Exception as e:
        print(f"Error saving tasks to text file: {e}")


# ==============================================================================
# 3. INPUT HANDLING AND VALIDATION (EL Activity 3: Sub-problem 2)
# ==============================================================================
def input_non_empty_string(prompt):
    """Validates that text input is not left empty and does not contain commas."""
    while True:
        value = input(prompt).strip()
        if not value:
            print("   [!] Input cannot be empty.")
            continue
        if "," in value:
            print("   [!] Commas (',') are not allowed in task or subject names.")
            continue
        return value


def input_valid_integer(prompt, min_val=0):
    """Catches non-integer entries to prevent crashes."""
    while True:
        raw_val = input(prompt).strip()
        try:
            val = int(raw_val)
            if val >= min_val:
                return val
            print(f"   [!] Number must be at least {min_val}.")
        except ValueError:
            print("   [!] Invalid entry. Please enter a whole number.")


def input_valid_float(prompt, min_val=0.1):
    """Catches non-numeric entries and enforces positive hours."""
    while True:
        raw_val = input(prompt).strip()
        try:
            val = float(raw_val)
            if val >= min_val:
                return round(val, 2)
            print(f"   [!] Hours must be at least {min_val}.")
        except ValueError:
            print("   [!] Invalid entry. Please enter a valid number (e.g., 2.5).")


def input_yes_no(prompt):
    """Keeps asking until the user types y or n. Returns True for yes."""
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("   [!] Please type 'y' for yes or 'n' for no.")


# ==============================================================================
# 4. CORE LOGIC & SORTING (EL Activity 4: Card Sorting & Algorithmic Choice)
# ==============================================================================
def sort_by_priority(task_list):
    """Returns tasks sorted HIGH -> MEDIUM -> LOW, earlier deadline first."""
    priority_rank = {"HIGH": 1, "MEDIUM": 2, "LOW": 3}
    return sorted(
        task_list,
        key=lambda task: (priority_rank.get(task.priority, 4), task.days_left)
    )


# ==============================================================================
# 5. OUTPUT FORMATTING AND VISUAL PRESENTATION
# ==============================================================================
def clear_screen():
    """Clears the terminal so each screen looks clean."""
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    """Waits so the user can read the output before the menu comes back."""
    input("\n   Press Enter to return to the main menu...")


def print_header(title):
    """Prints a boxed screen title."""
    print("+" + "=" * (WIDTH - 2) + "+")
    print("|" + title.center(WIDTH - 2) + "|")
    print("+" + "=" * (WIDTH - 2) + "+")


def print_section(title):
    """Prints a section heading like  --- HIGH PRIORITY ---"""
    print("\n" + f"  --- {title} ".ljust(WIDTH, "-"))


def fit(text, width):
    """Cuts long text so table columns never break."""
    text = str(text)
    if len(text) > width:
        return text[:width - 2] + ".."
    return text


def display_task_table(task_list, show_index=False):
    """Renders a bordered, aligned table of tasks."""
    headers = ["Task", "Subject", "Days", "Hrs", "Hrs/D", "Priority", "Status"]
    widths = [15, 10, 4, 5, 5, 8, 7]
    if show_index:
        headers.insert(0, "#")
        widths.insert(0, 3)

    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def make_row(cells):
        parts = []
        for cell, w in zip(cells, widths):
            parts.append(" " + fit(cell, w).ljust(w) + " ")
        return "|" + "|".join(parts) + "|"

    print(border)
    print(make_row(headers))
    print(border)

    for idx, t in enumerate(task_list, start=1):
        status = "Done" if t.completed else "Pending"
        cells = [t.name, t.subject, t.days_left,
                 f"{t.estimated_hours:.1f}", f"{t.daily_hours:.2f}",
                 t.priority, status]
        if show_index:
            cells.insert(0, idx)
        print(make_row(cells))

    print(border)


def progress_bar(done, total, length=30):
    """Returns a text progress bar like [##########--------------]  33%"""
    if total == 0:
        return "[" + "-" * length + "]   0%"
    percent = done / total
    filled = int(percent * length)
    return "[" + "#" * filled + "-" * (length - filled) + "]" + f" {percent * 100:3.0f}%"


def hours_bar(value, biggest, length=20):
    """Small bar used to compare hours between subjects."""
    if biggest == 0:
        return ""
    return "#" * max(1, int(value / biggest * length))


# ==============================================================================
# 6. MENU OPTIONS (EL Activity 3 & 7: Workflows & Data Interpretation)
# ==============================================================================
def show_menu(tasks):
    """Prints the main menu with a small status line."""
    pending = len([t for t in tasks if not t.completed])
    clear_screen()
    print_header("SMART STUDY : TASK PRIORITY & STUDY PLANNER")
    print("|" + f"Tasks: {len(tasks)}   Pending: {pending}   Completed: {len(tasks) - pending}".center(WIDTH - 2) + "|")
    print("+" + "-" * (WIDTH - 2) + "+")
    print("|" + " " * (WIDTH - 2) + "|")
    options = [
        "[1]  Add a new task",
        "[2]  View all tasks",
        "[3]  View study plan (prioritized)",
        "[4]  Mark a task as completed",
        "[5]  Study summary",
        "[6]  Exit",
    ]
    for option in options:
        print("|" + ("      " + option).ljust(WIDTH - 2) + "|")
    print("|" + " " * (WIDTH - 2) + "|")
    print("+" + "-" * (WIDTH - 2) + "+")


def add_task(tasks):
    """Sub-algorithm A: Add a Task"""
    clear_screen()
    print_header("ADD A NEW TASK")
    print("   Fill in the details below.\n")
    name = input_non_empty_string("   Task name              : ")
    subject = input_non_empty_string("   Subject                : ")
    days_left = input_valid_integer("   Days remaining (0+)    : ", min_val=0)
    estimated_hours = input_valid_float("   Estimated study hours  : ", min_val=0.1)

    if days_left == 0:
        new_task = UrgentTask(name, subject, estimated_hours)
    else:
        new_task = Task(name, subject, days_left, estimated_hours)

    print_section("TASK PREVIEW")
    display_task_table([new_task])

    if input_yes_no("\n   Save this task? (y/n): "):
        tasks.append(new_task)
        save_tasks(tasks)
        print(f"\n   [OK] '{name}' saved with {new_task.priority} priority.")
        print(f"        You need about {new_task.daily_hours} hrs/day for this task.")
    else:
        print("\n   Task discarded.")
    pause()


def view_tasks(tasks):
    """Sub-algorithm B: View Tasks"""
    clear_screen()
    print_header("ALL SAVED TASKS")
    if not tasks:
        print("\n   No tasks available. Add one from the main menu.")
    else:
        print()
        display_task_table(tasks)
        print(f"   Total: {len(tasks)} task(s)")
    pause()


def generate_study_plan(tasks):
    """Sub-algorithm C: Calculate Priority and Show Study Plan"""
    clear_screen()
    print_header("PRIORITIZED STUDY PLAN")
    pending_tasks = [t for t in tasks if not t.completed]

    if not pending_tasks:
        print("\n   No pending tasks. Great job!")
        pause()
        return

    sorted_plan = sort_by_priority(pending_tasks)

    for level in ("HIGH", "MEDIUM", "LOW"):
        group = [t for t in sorted_plan if t.priority == level]
        if group:
            print_section(f"{level} PRIORITY ({len(group)})")
            display_task_table(group)

    total_daily = sum(t.daily_hours for t in pending_tasks)
    first = sorted_plan[0]
    print_section("STUDY ADVICE")
    print(f"   Start with        : {first.name} ({first.subject})")
    print(f"   Total daily load  : {total_daily:.2f} hrs/day for all pending tasks")
    if total_daily > MAX_DAILY_HOURS:
        print(f"   [!] Warning: this is more than {MAX_DAILY_HOURS} hrs/day. "
              "Finish HIGH priority tasks first")
        print("       and try to start the others early.")
    else:
        print("   Your workload looks manageable. Keep a steady routine.")
    pause()


def mark_task_completed(tasks):
    """Sub-algorithm D: Mark a Task as Completed"""
    clear_screen()
    print_header("MARK A TASK AS COMPLETED")
    pending_tasks = [t for t in tasks if not t.completed]

    if not pending_tasks:
        print("\n   No pending tasks.")
        pause()
        return

    print()
    display_task_table(pending_tasks, show_index=True)

    choice = input_valid_integer("\n   Enter the # of the task to complete (0 to cancel): ", min_val=0)
    if choice == 0:
        print("\n   Cancelled.")
    elif 1 <= choice <= len(pending_tasks):
        selected_task = pending_tasks[choice - 1]
        if input_yes_no(f"   Mark '{selected_task.name}' as completed? (y/n): "):
            selected_task.mark_completed()
            save_tasks(tasks)
            print(f"\n   [OK] '{selected_task.name}' marked as completed. Well done!")
        else:
            print("\n   No changes made.")
    else:
        print("\n   [!] That number is not in the list.")
    pause()


def study_summary(tasks):
    """Sub-algorithm E & EL Activity 7: Study Summary & Data Interpretation"""
    clear_screen()
    print_header("STUDY SUMMARY")

    if not tasks:
        print("\n   No tasks to summarize yet.")
        pause()
        return

    completed_count = 0
    pending_count = 0
    remaining_hours = 0.0
    priority_count = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
    subject_hours = {}

    for t in tasks:
        if t.completed:
            completed_count += 1
        else:
            pending_count += 1
            remaining_hours += t.estimated_hours
            priority_count[t.priority] = priority_count.get(t.priority, 0) + 1
            subject_hours[t.subject] = subject_hours.get(t.subject, 0) + t.estimated_hours

    print_section("OVERVIEW")
    print(f"   Total tasks tracked    : {len(tasks)}")
    print(f"   Completed tasks        : {completed_count}")
    print(f"   Pending tasks          : {pending_count}")
    print(f"   Remaining study hours  : {remaining_hours:.2f} hrs")
    print(f"\n   Progress  {progress_bar(completed_count, len(tasks))}")

    if pending_count > 0:
        print_section("PENDING TASKS BY PRIORITY")
        for level in ("HIGH", "MEDIUM", "LOW"):
            print(f"   {level:<7}: {priority_count[level]}  {'*' * priority_count[level]}")

        print_section("PENDING HOURS BY SUBJECT")
        biggest = max(subject_hours.values())
        for subject in sorted(subject_hours):
            hours = subject_hours[subject]
            share = (hours / remaining_hours * 100) if remaining_hours > 0 else 0.0
            print(f"   {fit(subject, 12):<12} {hours:6.2f} hrs ({share:4.1f}%)  {hours_bar(hours, biggest)}")

        busiest = max(subject_hours, key=subject_hours.get)
        print(f"\n   Subject needing the most time: {busiest}")
    else:
        print("\n   All tasks are completed. Excellent work!")
    pause()


# ==============================================================================
# 7. MAIN PROGRAM
# ==============================================================================
def main():
    tasks = load_tasks()

    while True:
        show_menu(tasks)
        choice = input("\n   Enter your choice (1-6): ").strip()

        if choice == "1":
            add_task(tasks)
        elif choice == "2":
            view_tasks(tasks)
        elif choice == "3":
            generate_study_plan(tasks)
        elif choice == "4":
            mark_task_completed(tasks)
        elif choice == "5":
            study_summary(tasks)
        elif choice == "6":
            if input_yes_no("   Are you sure you want to exit? (y/n): "):
                save_tasks(tasks)
                clear_screen()
                print_header("THANK YOU FOR USING SMART STUDY")
                print("\n   Your tasks are saved. Best of luck with your study schedule!\n")
                break
        else:
            print("\n   [!] Invalid choice. Please enter a number from 1 to 6.")
            input("   Press Enter to try again...")


if __name__ == "__main__":
    main()