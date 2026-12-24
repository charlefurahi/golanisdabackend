from django.core.exceptions import ValidationError
from django.db import models

class Ministry(models.Model):
    name = models.CharField(max_length=255, help_text="e.g., Youth, Music, Health")
    description = models.TextField(blank=True, null=True)
    # Linking to the Leadership model from the leadership app
    leader = models.ForeignKey(
        'leadership.Leadership', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='ministries_led'
    )
    # A sub-ministry (e.g. "Youth Choir") belongs to a major ministry (e.g. "Youth").
    # SET_NULL so deleting a major ministry doesn't delete its sub-ministries —
    # they just become top-level, matching how `leader` is handled above.
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sub_ministries',
        help_text='Leave blank for a major ministry. Set this to nest it under another ministry.',
    )
    poster_image = models.ImageField(upload_to='ministries/posters/', blank=True, null=True)
    meeting_day = models.CharField(max_length=100, blank=True, default='')
    meeting_time = models.CharField(max_length=100, blank=True, default='')
    location = models.CharField(max_length=255, blank=True, default='')
    # Set only by the seed migration. Permanent ministries cannot be deleted,
    # renamed or moved; everything else about them can be edited.
    slug = models.SlugField(max_length=255, unique=True, blank=True, null=True, editable=False)
    is_permanent = models.BooleanField(default=False, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()
        if self._state.adding and not self.parent_id:
            raise ValidationError({'parent': 'New ministries must be sub-ministries. Choose a main ministry.'})

    class Meta:
        verbose_name_plural = "Ministries"
        ordering = ['name']