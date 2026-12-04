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

def test_has_enough_products():
    test_dict1 = {}
    for i in range(2200):
        key = i
        value = i
        test_dict1[key] = value
    test_dict2 = {}
    for i in range(1000):
        key = i
        value = i
        test_dict2[key] = value
    test_dict3 = {}
    for i in range(2000):
        key = i
        value = i
        test_dict3[key] = value
    test_dict4 = {}
    for i in range(2001):
            key = i
            value = i
            test_dict4[key] = value
    assert collector.has_enough_products(test_dict1)
    assert not collector.has_enough_products(test_dict2)
    assert not collector.has_enough_products(test_dict3)
    assert collector.has_enough_products(test_dict4)

