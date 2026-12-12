"""
Template tags for the feature flags system.

Usage:
    {% load feature_flags %}
    {% feature_enabled 'flag_name' as flag %}
    {% if flag %}...{% endif %}

    Or inline:
    {% if feature_enabled 'flag_name' %}...{% endif %}
"""

from django import template
from apps.core.feature_flags import FEATURES

register = template.Library()


@register.simple_tag
def feature_enabled(flag_name):
    """Returns True if the named feature flag is enabled."""
    return FEATURES.get(flag_name, False)
