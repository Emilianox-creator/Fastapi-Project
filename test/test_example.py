import pytest


def test_equal_or_notequal():
    assert 3 == 3
    assert 3 != 1
    
def test_is_instance():
    assert isinstance('this is a string', str)
    assert not isinstance('10', int)
    
def test_type():
    assert type('string' == str)
    assert type('int' != int)
    
def test_list():
    list = [1,2,3,4,5]
    any_list =[True, False]
    assert 1 in list
    assert 10 not in list
    assert all(list)
    assert any(any_list)
    
class Student:
    def __init__(self, first_name: str, last_name:str, major:str, years:int):
        self.first_name = first_name
        self.last_name = last_name
        self.major = major
        self.years = years
        
@pytest.fixture
def default():
    return Student('Emiliano', 'Deep', 'SWE Engenieering', 3)
    
def test_person_init(default):
    assert default.first_name == 'Emiliano', 'First name should be Emiliano'
    assert default.last_name == 'Deep', 'Last name should be Loera'
    assert default.major == 'SWE Engenieering', 'Major should be SWE Engenieering'
    assert default.years >= 3, 'Years should be minimum 3'        