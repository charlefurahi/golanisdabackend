from django import forms
from django.contrib import admin
from .models import Album, GalleryCategory, Photo


class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 0


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    widget = MultipleFileInput

    def clean(self, data, initial=None):
        files = data if isinstance(data, (list, tuple)) else [data] if data else []
        return [super(MultipleImageField, self).clean(f, initial) for f in files]


class AlbumForm(forms.ModelForm):
    add_photos = MultipleImageField(
        required=False, label='Add many photos',
        help_text='Select several pictures at once (about 10 per save), then press Save.',
    )

    class Meta:
        model = Album
        fields = '__all__'


@admin.register(GalleryCategory)
class GalleryCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_at')
    search_fields = ('name',)


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'date', 'photo_count', 'created_at')
    list_filter = ('category',)
    search_fields = ('title', 'description')
    inlines = [PhotoInline]
    form = AlbumForm

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        for image in form.cleaned_data.get('add_photos') or []:
            Photo.objects.create(album=form.instance, image=image)


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ('id', 'album', 'caption', 'created_at')
    list_filter = ('album',)
