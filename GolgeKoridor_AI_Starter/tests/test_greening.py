import pytest

from golgekoridor.analysis.application.greening import greening_priority


def test_urban_priority_and_target_guard():
    p = greening_priority(10, 70, 100)
    assert p['relative_deficit_percent'] == 66.7
    assert p['score'] == 67.7 and p['level'] == 'Çok yüksek'
    assert greening_priority(40, 30, 100)['score'] == 0
    assert greening_priority(30, 60, 100)['score'] == 0


def test_natural_and_uncertain_areas_are_not_prioritized():
    assert greening_priority(5, 0, 100)['score'] is None
    assert greening_priority(10, 10, 74.9)['score'] is None
    assert greening_priority(20, 60, 30)['score'] is None


def test_screening_threshold_boundaries_and_real_urban_pattern():
    assert greening_priority(5, 19.99, 100)['score'] is None
    assert greening_priority(5, 20, 75)['score'] is not None
    assert greening_priority(5, 20, 74.99)['score'] is None
    result = greening_priority(11.11, 88.89, 100)
    assert result['score'] == 70.8
    assert result['level'] == 'Çok yüksek'


@pytest.mark.parametrize('values', [(float('nan'), 50, 100), (-1, 30, 100),
                                    (80, 40, 100), (10, 20, 101)])
def test_invalid_percentages(values):
    with pytest.raises(ValueError):
        greening_priority(*values)
