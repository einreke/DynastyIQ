#!/usr/bin/env python3
# Generates individual download scripts for NFLverse datasets

import os
import sys
import textwrap

# Directory containing this script and helper module
SCRIPT_DIR = os.path.dirname(__file__)
script_dir = SCRIPT_DIR
sys.path.append(script_dir)

# List of (filename_suffix, helper_function, human_label)
datasets = [
    ('ftn_data', 'download_ftn_data', 'FTN data'),
    ('player_ids', 'download_player_ids', 'Player IDs'),
    ('players', 'download_players', 'Players'),
    ('qbr_weekly', 'download_qbr_data', 'QBR weekly'),
    ('qbr_season', 'download_qbr_data', 'QBR season'),
    ('rosters_season', 'download_rosters', 'Season rosters'),
    ('rosters_weekly', 'download_rosters', 'Weekly rosters'),
    ('schedules', 'download_schedules', 'Schedules'),
    ('season_stats', 'download_season_stats', 'Season stats'),
    ('scoring_lines', 'download_scoring_lines', 'Scoring lines'),
    ('snap_counts', 'download_snap_counts', 'Snap counts'),
    ('teams', 'download_team_info', 'Teams'),
    ('weekly_stats', 'download_weekly_stats', 'Weekly stats'),
    ('win_totals', 'download_win_totals', 'Win totals'),
]

# Template for each download script
template = textwrap.dedent('''
    #!/usr/bin/env python3
    # Download NFLverse {label} data, create stable UUIDs, and dedupe.

    import os
    import sys
    import logging
    import hashlib
    import uuid
    import pandas as pd

    SCRIPT_DIR = os.path.dirname(__file__)
    sys.path.append(SCRIPT_DIR)

    from download_NFLVerse_data import ensure_data_directory, {func}, DATA_DIR

    def generate_stable_uuid(row):
        parts = [f"{{col}}={{row[col]}}" for col in sorted(c for c in row.index if c != 'id')]
        md5_hex = hashlib.md5("|".join(parts).encode('utf-8')).hexdigest()
        return str(uuid.UUID(md5_hex))

    def main():
        logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
        ensure_data_directory()
        {func}()

        csv_path = os.path.join(DATA_DIR, '{name}.csv')
        df = pd.read_csv(csv_path, dtype=str)

        if 'id' not in df.columns:
            df.insert(0, 'id', pd.NA)

        missing = df['id'].isna().sum()
        if missing:
            logging.info(f"Generating UUIDs for {{missing}} rows with no id")
            df.loc[df['id'].isna(), 'id'] = df[df['id'].isna()].apply(generate_stable_uuid, axis=1)

        before = len(df)
        df = df.drop_duplicates(subset=['id'], keep='first')
        logging.info(f"{label} deduped → {{len(df)}} rows (removed {{before - len(df)}})")

        df.to_csv(csv_path, index=False)
        logging.info('✅ {name}.csv written')

    if __name__ == '__main__':
        main()
''')

# Generate each script file
for name, func, label in datasets:
    file_path = os.path.join(script_dir, f'download_{name}.py')
    if os.path.exists(file_path):
        continue
    content = template.format(name=name, func=func, label=label)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

print('Generated all individual download scripts.') 