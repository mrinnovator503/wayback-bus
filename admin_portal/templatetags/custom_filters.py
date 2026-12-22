from django import template

register = template.Library()

@register.filter
def filter_present(attendance_records):
    return [record for record in attendance_records if record.is_present]

@register.filter
def filter_absent(attendance_records):
    return [record for record in attendance_records if not record.is_present]

@register.filter
def multiply(value, arg):
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0

@register.filter
def divide(value, arg):
    try:
        return round(float(value) / float(arg), 2)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0 