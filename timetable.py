
# ---------- INPUT ----------
def get_inputs():
    print("UNIVERSAL TIME TABLE GENERATOR")
    print("------------------------------")
    num_classes = int(input("How many Classes? (Ex: 2, 4, 8): "))
    periods_per_day = int(input("How many Periods per Day? (Ex: 5): "))

    classes = []
    class_entries = {}  # {class_name: [(faculty, subject), ...]}

    for i in range(num_classes):
        print(f"\n--- CLASS {i + 1} ---")
        class_name = input("Enter Class Name (Ex: MCA, MBA, CSE, ECE): ").strip()
        classes.append(class_name)

        num_subjects = int(input(f"How many Subjects for {class_name}? : "))
        entries = []
        for j in range(num_subjects):
            print(f"  Subject {j + 1}:")
            faculty = input("    Faculty Name: ").strip()
            subject = input("    Subject Name: ").strip()
            entries.append((faculty, subject))
        class_entries[class_name] = entries

    return classes, class_entries, periods_per_day

# ---------- GENERATE ONE DAY USING BACKTRACKING ----------
def generate_one_day(classes, class_entries, periods):
    # day_plan[class][period] = (faculty, subject)
    day_plan = {cls: [None] * periods for cls in classes}

    # Order of filling: Period-1 for all classes, then Period-2, and so on
    cells = [(p, cls) for p in range(periods) for cls in classes]

    def is_safe(cls, period, entry):
        faculty, subject = entry

        # Rule 1: Same entry should not repeat in same class on same day
        for p in range(periods):
            if day_plan[cls][p] == entry:
                return False

        # Rule 2: Same faculty should not be in same period in another class
        for other in classes:
            if other != cls and day_plan[other][period] is not None:
                if day_plan[other][period][0].lower() == faculty.lower():
                    return False
        return True

    def solve(index):
        if index == len(cells):
            return True

        period, cls = cells[index]
        entries = class_entries[cls]

        for entry in entries:
            if is_safe(cls, period, entry):
                day_plan[cls][period] = entry
                if solve(index + 1):
                    return True
                day_plan[cls][period] = None
        return False

    if solve(0):
        return day_plan
    return None

# ---------- MAIN FUNCTION ----------
def main():
    classes, class_entries, periods = get_inputs()
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    timetable = {cls: {} for cls in classes}

    for day_index, day in enumerate(days):
        # Rotate entries every day so timetable changes daily
        rotated = {}
        for cls in classes:
            entries = class_entries[cls]
            shift = day_index % len(entries)
            rotated[cls] = entries[shift:] + entries[:shift]

        plan = generate_one_day(classes, rotated, periods)

        if plan is None:
            print(f"\nCannot arrange timetable for {day} without clash.")
            print("Reason: More classes and less faculty.")
            return

        for cls in classes:
            timetable[cls][day] = plan[cls]

    # ---------- DISPLAY OUTPUT ----------
    print("\n\n========== FINAL TIME TABLES ==========")
    for cls in classes:
        print(f"\n===== TIME TABLE FOR {cls} =====")
        header = "Day       | " + " | ".join([f"Period-{p+1:<14}" for p in range(periods)])
        print(header)

        for day in days:
            row = []
            for faculty, subject in timetable[cls][day]:
                row.append(f"{subject} ({faculty})".ljust(20))
            print(f"{day:<10} | " + " | ".join(row))

if __name__ == "__main__":
    main()
