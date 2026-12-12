"""
Core admin configuration.
"""

from django.contrib import admin
from .models import ContactEnquiry

admin.site.site_header = 'Kerry From Above'
admin.site.site_title = 'Kerry From Above'
admin.site.index_title = 'Administration'


@admin.register(ContactEnquiry)
class ContactEnquiryAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'enquiry_type', 'is_read', 'created_at']
    list_filter = ['enquiry_type', 'is_read', 'created_at']
    search_fields = ['name', 'email', 'message', 'location']
    list_editable = ['is_read']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        (None, {'fields': ('name', 'email', 'phone', 'enquiry_type', 'location')}),
        ('Message', {'fields': ('message',)}),
        ('Status', {'fields': ('is_read', 'notes')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
