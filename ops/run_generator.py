"""Apply the configured random seed before starting the existing generator."""
import os
import random
import runpy

seed = os.getenv("GENERATOR_SEED")
if seed:
    random.seed(int(seed))
runpy.run_path("/app/src/generator.py", run_name="__main__")
