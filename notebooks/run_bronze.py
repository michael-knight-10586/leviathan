# Databricks notebook source
# Weekly bronze run: load files landed today. See docs/runbooks/bronze.md.
import os
import sys

# Make the repo's src/ folder importable (this notebook sits in notebooks/).
sys.path.insert(0, os.path.abspath(os.path.join(os.getcwd(), "..", "src")))

from leviathan.bronze import flags, load

print(load.run(spark))   # load files landed today into bronze
print(flags.run(spark))  # compare each changed file with its previous copy
