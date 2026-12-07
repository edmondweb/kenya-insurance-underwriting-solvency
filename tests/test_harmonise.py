from src.harmonise import number


def test_numeric_formats():
    assert number('( 1,234 )', 'KES') == (-1234000, 'numeric')
    assert number('2 0.69', 'pct') == (20.69, 'numeric')
    assert number('0.00', 'pct') == (0, 'numeric')


def test_missing_is_not_zero():
    assert number('-', 'KES') == (None, 'unreported')
    assert number('', 'KES') == (None, 'unreported')
    assert number('D -', 'pct') == (None, 'unparsed')
