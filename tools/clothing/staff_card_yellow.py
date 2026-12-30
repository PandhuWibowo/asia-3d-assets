"""A staff card on a yellow ribbon, put down on a table. The name and the office are invented."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import release_worn, staff_card
def make(): return staff_card("#d8a420", "KEVIN L.", "PETUGAS PAJAK")
if __name__ == "__main__": release_worn("staff_card_yellow", "Staff card on a yellow ribbon", make, ((-20, 34), (0, 78), (150, 30), (0, 60, 0, -.13, .0, .26)), style="card, hook, and woven ribbon, the name is invented")
