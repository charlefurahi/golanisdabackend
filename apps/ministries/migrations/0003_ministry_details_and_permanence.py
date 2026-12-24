from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [('ministries', '0002_ministry_parent')]

    operations = [
        migrations.AddField('ministry', 'meeting_day', models.CharField(blank=True, default='', max_length=100)),
        migrations.AddField('ministry', 'meeting_time', models.CharField(blank=True, default='', max_length=100)),
        migrations.AddField('ministry', 'location', models.CharField(blank=True, default='', max_length=255)),
        migrations.AddField('ministry', 'slug', models.SlugField(blank=True, editable=False, max_length=255, null=True, unique=True)),
        migrations.AddField('ministry', 'is_permanent', models.BooleanField(default=False, editable=False)),
    ]
