import os
import runpy
import sys

project_root = os.path.dirname(os.path.abspath(__file__))

os.chdir(project_root)
sys.path.insert(0, project_root)

runpy.run_module("nexion.nexion", run_name="__main__")