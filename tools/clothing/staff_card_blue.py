"""A staff card on a blue ribbon, put down on a table. The name and the office are invented."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from parted import release_worn, staff_card
def make(): return staff_card("#27446f", "HENDRA W.", "STAFF", ((.5, .10, "#e9e4d6"),))
if __name__ == "__main__": release_worn("staff_card_blue", "Staff card on a blue ribbon", make, ((-20, 34), (0, 78), (150, 30), (0, 60, 0, -.13, .0, .26)), style="card, hook, and woven ribbon, the name is invented")
