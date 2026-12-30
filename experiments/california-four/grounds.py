#!/usr/bin/env python3
"""Runs one of the earlier programs for the ground with the recorders of this folder: python3 grounds.py PROGRAM ARGUMENTS   (as ../echo-steps/places.py does for the islands)"""
import runpy, sys
import places_here
sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")
