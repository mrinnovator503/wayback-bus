from django import template

register = template.Library()

@register.filter
def subtract(value, arg):
    try:
        return value - arg
    except (ValueError, TypeError):
        return 0

@register.filter
def multiply(value, arg):
    try:
        return value * arg
    except (ValueError, TypeError):
        return 0

@register.filter
def divide(value, arg):
    try:
        return round(value / arg, 2)
    except (ValueError, TypeError, ZeroDivisionError):
        return 0 