import sys,pathlib; sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/"api"))
from perception_api import *
def test_all():
    assert coarse_cell(29.9,-95.1)["precision"]=="1deg"
    assert eeg_batch([])["route"]=="quarantine"
    try: detachment_status({"token":"x"}); assert False
    except ValueError: pass
if __name__=="__main__": test_all(); print("tests PASS")
