import os
import csv

def handle_root(line, state):
    folder_name = line.split(" ", 1)[1].strip()
    state['current_folder'] = folder_name
    os.makedirs(folder_name, exist_ok=True)

def handle_table(line, state):
    state['current_filename'] = line.split(" ", 1)[1].strip() + ".csv"

def handle_table_definition(line, state):
    state['columns'] = line.split(" ", 1)[1].split("|")

def handle_table_contents_start(state):
    state['collecting_contents'] = True
    state['rows'] = []

def handle_table_contents_end(state):
    if state['collecting_contents'] and state['columns'] and state['current_folder'] and state['current_filename']:
        table_data = {
            "folder": state['current_folder'],
            "filename": state['current_filename'],
            "columns": state['columns'],
            "rows": state['rows']
        }
        state['tables'].append(table_data)

    # Reset state
    state['collecting_contents'] = False
    state['columns'] = []
    state['rows'] = []
    state['current_filename'] = None

def handle_table_row(line, state):
    cols = line.split("|")
    if cols[0] != "{":
        state['rows'].append([col.strip() for col in cols])

def process_line(line, state):
    if line.startswith("Root "):
        handle_root(line, state)
    elif line.startswith("Table "):
        handle_table(line, state)
    elif line.startswith("TableDefinition"):
        handle_table_definition(line, state)
    elif line.startswith("TableContents"):
        handle_table_contents_start(state)
    elif line == "}":
        handle_table_contents_end(state)
    elif state['collecting_contents'] and line:
        handle_table_row(line, state)

    return state


def process_file(filepath):
    all_tables = []
    state = None

    with open(filepath, "r", encoding="latin1") as file:
        for raw_line in file:
            line = raw_line.strip()
            if not line:
                continue

            if line.startswith("Root "):
                if state:
                    all_tables.append(state)
                state = {
                    "current_folder": line.split(" ", 1)[1].strip(),
                    "current_filename": None,
                    "columns": [],
                    "rows": [],
                    "collecting_contents": False,
                    "tables": []
                }
                os.makedirs(state["current_folder"], exist_ok=True)
            elif state:
                process_line(line, state)

    if state:
        all_tables.append(state)

    return all_tables



def process_folder(all_states):
    for state in all_states:
        folder = state["current_folder"]
        for table in state["tables"]:
            output_path = os.path.join(folder, table["filename"])
            with open(output_path, "w", newline="", encoding="utf-8") as f_out:
                writer = csv.writer(f_out)
                writer.writerow(table["columns"])
                writer.writerows(table["rows"])
            print(f"Généré : {output_path}")




def main():
    input_path = "config/pfConfig"
    all_tables = process_file(input_path)
    process_folder(all_tables)



if __name__ == "__main__":
    main()
