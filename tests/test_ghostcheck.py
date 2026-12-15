import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from ghostcheck import find, SAFE, PAYGATE
def test_safe_harbor_detected():
    assert find(SAFE, "We offer safe harbor for authorized testing.")
def test_paygate_detected():
    assert find(PAYGATE, "A submission fee applies to every report.")
def test_clean_page_no_paygate():
    assert not find(PAYGATE, "Rewards from $500. Safe harbor applies.")
