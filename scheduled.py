"""Schedule each Monday; bootstrap missing trade state with a monthly refresh."""
import os
from datetime import date
from pathlib import Path
from monitor import run

def select_mode(day, has_live_cache):
    return 'monthly' if day<=7 or not has_live_cache else 'weekly'

if __name__=='__main__':
    run(select_mode(date.today().day,Path('live.csv').is_file()),os.getenv('QWEN_ENABLED','false').lower()=='true')
