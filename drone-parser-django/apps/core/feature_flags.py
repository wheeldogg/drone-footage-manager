"""
Simple feature flag system for Kerry From Above.
"""

FEATURES = {
    'contact_form': True,
    'living_frames': True,
    'prodigi_integration': False,
    'stripe_checkout': False,
}


def is_enabled(flag_name):
    return FEATURES.get(flag_name, False)
