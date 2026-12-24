from django.contrib import admin
from .models import Ministry

class SubMinistryInline(admin.TabularInline):
    model = Ministry
    fk_name = 'parent'
    extra = 0
    can_delete = False  # delete an added sub-ministry from its own page
    fields = ('name', 'leader', 'created_at')
    readonly_fields = ('created_at',)
    show_change_link = True
    verbose_name = 'Sub-ministry'
    verbose_name_plural = 'Sub-ministries'

    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)

        class PermanentSafeFormSet(formset):
            def add_fields(self, form, index):
                super().add_fields(form, index)
                if form.instance.is_permanent:
                    form.fields['name'].disabled = True

        return PermanentSafeFormSet


@admin.register(Ministry)
class MinistryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'leader', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('leader', 'parent')
    autocomplete_fields = ()
    inlines = [SubMinistryInline]

    def get_readonly_fields(self, request, obj=None):
        return ('name', 'parent') if obj and obj.is_permanent else ()

    def has_delete_permission(self, request, obj=None):
        if obj and obj.is_permanent:
            return False
        return super().has_delete_permission(request, obj)

    def delete_queryset(self, request, queryset):
        queryset.filter(is_permanent=False).delete()

    def get_inline_instances(self, request, obj=None):
        # Only show the "Sub-ministries" inline on major ministries (no parent
        # of their own) — a sub-ministry can't have children (one level deep).
        if obj and obj.parent_id is None:
            return super().get_inline_instances(request, obj)
        return []