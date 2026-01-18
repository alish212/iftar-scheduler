# iftar-scheduler

A scheduling optimization tool that solves complex iftar hosting problems using integer programming. This project uses constrained integer programming (via PuLP library) to maximize the number of scheduled iftars while respecting host availability and guest constraints.

## Overview

The iftar-scheduler helps coordinate iftar (breaking of fast) gatherings across multiple hosts by:
- Scheduling iftars on available dates
- Ensuring each guest attends at most one iftar per day
- Maximizing the total number of successfully scheduled iftars
- Generating notifications and visualizations for hosts

## Installation

### Prerequisites
- Python 3.8+
- PuLP 2.7+

### Setup

```bash
# Install dependencies
pip install -r requirements.txt
# or manually
pip install pulp>=2.7
```

## Quick Start

### Step 1: Prepare Your Data (Text Format)

Create a text file with host and iftar information using this format:

```
Host: Alice
Available Dates: 2026-02-20, 2026-02-21, 2026-02-22, 2026-02-25, 2026-03-01
Iftars:
- Guests: Bob, Carol, Dave
- Guests: Eve, Frank, Grace
- Guests: Henry, Iris

Host: Bob
Available Dates: 2026-02-18, 2026-02-19, 2026-02-23, 2026-02-24, 2026-02-25
Iftars:
- Guests: Alice, Charlie
- Guests: Diana, Edward, Fiona
```

**Format Requirements:**
- Each host section starts with `Host: <name>`
- Available dates on the next line: `Available Dates: YYYY-MM-DD, YYYY-MM-DD, ...`
- Iftar section header: `Iftars:`
- Each iftar listed as: `- Guests: name1, name2, name3, ...`
- Guest names should not include the host name

### Step 2: Save Text Files and Generate JSON

**Option A: Automatic Processing (Recommended)**

1. Create a `data/source` folder in the project root (if it doesn't exist):
   ```bash
   mkdir data/source
   ```

2. Save your text files in `data/source/`. Each file should contain one or more hosts.
   - Example: `data/source/hosts1.txt`, `data/source/hosts2.txt`, etc.

3. Run the parser script to automatically process all txt files:
   ```bash
   python scripts/parse_iftars.py
   ```

The script will:
- Find all `.txt` files in `data/source/` folder
- Parse each file
- Generate corresponding JSON files in the `data/` folder with format: `<HostName>_iftars.json`

**Option B: Manual Processing**

If you prefer to process a single text input directly, you can edit `scripts/parse_iftars.py` and replace the `text_input` variable with your data at the bottom of the file, then run:

```bash
python scripts/parse_iftars.py
```

### Step 3: Run the Scheduling Pipeline

Execute the complete scheduling pipeline to solve the optimization problem:

```bash
python run_scheduler.py
```

**What this does:**
1. Loads all `*_iftars.json` files from the `data/` folder
2. Solves the constraint satisfaction problem using CBC solver
3. Generates visualizations (console output + HTML)
4. Creates solution files for each host
5. Generates notification messages

**Output Files:**
- `data/schedule_visualization.html` - Interactive HTML visualization
- `data/solutions/complete_schedule_solution.json` - Overall schedule summary
- `data/solutions/<HostName>_schedule_solution.json` - Individual host schedules
- `data/solutions/notifications/<HostName>_notification.txt` - Host notifications

## Project Structure

```
iftar-scheduler/
├── README.md                          # This file
├── pyproject.toml                     # Project metadata
├── run_scheduler.py                   # Main pipeline entry point
│
├── engine/                            # Core scheduling engine
│   ├── __init__.py
│   ├── guests.py                      # Guest and Host classes
│   └── scheduler.py                   # SchedulerEngine (optimization logic)
│
├── scripts/                           # Utility scripts
│   ├── __init__.py
│   ├── parse_iftars.py              # Text → JSON converter
│   ├── save_and_notify.py            # Solution saving & notifications
│   ├── visualize_solution.py         # Schedule visualization
│   └── generate_test_data.py         # Generate sample data
│
└── data/                              # Data files
    ├── *.iftars.json                 # Host data files
    ├── schedule_visualization.html   # HTML visualization
    └── solutions/                    # Output directory
        ├── complete_schedule_solution.json
        ├── *_schedule_solution.json
        └── notifications/
            └── *_notification.txt
```

## Advanced Usage

### Generate Test Data

To create sample data for testing:

```bash
python scripts/generate_test_data.py
```

This generates 10 hosts with random iftars, available dates, and guests.

### View Schedule Visualization

After running the pipeline, open the generated HTML file in a browser:

```bash
# On Windows
start data/schedule_visualization.html

# On macOS
open data/schedule_visualization.html

# On Linux
xdg-open data/schedule_visualization.html
```

## How It Works

### Algorithm

The scheduler uses **Constrained Integer Programming** to solve the problem:

**Variables:** Binary variables for each (iftar, date) pair
- 1 = iftar scheduled on that date
- 0 = iftar not scheduled

**Objective:** Maximize total number of scheduled iftars

**Constraints:**
1. Each iftar can be scheduled at most once
2. Each guest can attend at most one iftar per day
3. Iftars can only be scheduled on the host's available dates
4. All guests must be available on the scheduled date

**Solver:** CBC (Coin-OR Branch & Cut)
- Time limit: 30 seconds
- Target solution quality: 97%+ optimal
- Uses branch-and-bound with cutting planes

## Classes and Functions

### Core Classes (engine/guests.py)

- **Guest**: Represents a person with availability constraints
- **Host(Guest)**: Represents a host who organizes iftars
  - `add_iftar(guests)`: Add a new iftar request
- **IftarRequest**: Represents a scheduled or pending iftar
  - `can_schedule_on(date)`: Check if all participants are available

### Scheduler (engine/scheduler.py)

- **SchedulerEngine**: Main optimization engine
  - `solve()`: Solves the constraint satisfaction problem
  - Returns: schedule dict and statistics

### Utilities (scripts/)

- **parse_iftar_data()**: Convert text format to Python dict
- **save_solution()**: Save results to JSON files
- **visualize_schedule()**: Console visualization
- **create_visual_html()**: HTML visualization

## Example Workflow

### Simple 3-Step Process

```bash
# Step 1: Create text files in data/source/ with your host information
# (See EXAMPLE.txt in data/source/ for format reference)

# Step 2: Parse all text files to generate JSON
python scripts/parse_iftars.py

# Step 3: Run the scheduling pipeline
python run_scheduler.py

# Step 4: Check results
#    - View HTML: data/schedule_visualization.html
#    - JSON solutions: data/solutions/
#    - Notifications: data/solutions/notifications/
```


## Support

For issues or questions, check the following:
1. Ensure all guest names are correctly spelled and consistent
2. Verify available dates are in YYYY-MM-DD format
3. Check that at least one available date exists for each host
4. Review generated solution files in `data/solutions/`
