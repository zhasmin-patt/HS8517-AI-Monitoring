"""Schedule each Monday. First Monday runs the monthly refresh."""
import os
from datetime import date
from monitor import run
run('monthly' if date.today().day<=7 else 'weekly',bool(os.getenv('OPENAI_API_KEY')))
