import collector

def test_crossed():
    assert collector.is_crossed(10,5) 
    assert not collector.is_crossed(5,10) 
    assert not collector.is_crossed(None, 10) 
    assert not collector.is_crossed(10, None) 
    assert not collector.is_crossed(None, None) 

def test_count_crossed():
    rows1 = [
    ("t1", "A", 5.0, 10.0, 1, 1, 1, 1),
    ("t1", "B", 1.0, 2.0, 1, 1, 1, 1),
    ("t1", "C", 100.0, 101.0, 1, 1, 1, 1)
    ]
    rows2 = [
    ("t1", "A", 10.0, 5.0, 1, 1, 1, 1),     # crossed
    ("t1", "B", 1.0, 2.0, 1, 1, 1, 1),      # fine
    ("t1", "C", 101.0, 100.0, 1, 1, 1, 1),  # crossed
    ]
    assert collector.count_crossed(rows1) == 0
    assert collector.count_crossed(rows2) == 2

