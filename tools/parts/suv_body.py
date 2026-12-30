"""Body of the electric SUV with its cabin, steering wheel, and tailgate. It is the car itself, built by tools/vehicles/electric_suv.py, without the doors and the wheels, which are parts of their own."""
import os, runpy
os.environ["PART"] = "suv_body"
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vehicles", "electric_suv.py"), run_name="__main__")
