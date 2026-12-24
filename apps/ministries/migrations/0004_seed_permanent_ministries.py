from django.db import migrations

# (slug, name, description, parent slug, other names it may already be saved as)
MINISTRIES = [
    ('adventist-youth-ministries', 'Adventist Youth Ministries',
     'A ministry dedicated to the spiritual growth, leadership development, service, and fellowship of young people.',
     None, ['Youth', 'Youth Ministry', 'Youth Ministries']),
    ('adventist-youth', 'Adventist Youth',
     'A ministry helping young people grow spiritually, develop leadership skills, and serve the church and community.',
     'adventist-youth-ministries', []),
    ('pathfinders', 'Pathfinders',
     'A youth organization providing practical skills, spiritual development, leadership training, and outdoor activities.',
     'adventist-youth-ministries', []),
    ('adventurers', 'Adventurers',
     'A program designed to help young children develop physically, mentally, socially, and spiritually.',
     'adventist-youth-ministries', []),
    ('ambassadors', 'Ambassadors',
     'A ministry supporting the spiritual and social development of older teenagers and young adults.',
     'adventist-youth-ministries', []),
    ('master-guide', 'Master Guide',
     'A leadership development program preparing individuals to serve and lead in youth ministries.',
     'adventist-youth-ministries', []),
    ('childrens-ministries', "Children's Ministries",
     'Supporting children in their spiritual growth and helping them develop a meaningful relationship with Jesus.',
     None, ['Children', 'Children Ministries', "Children's Ministry"]),
    ('womens-ministries', "Women's Ministries",
     'Supporting women in spiritual growth, fellowship, leadership, service, and community outreach.',
     None, ['Women', "Women's Ministry"]),
    ('mens-ministries', "Men's Ministries",
     'Encouraging men to grow spiritually, strengthen families, and serve the church and community.',
     None, ['Men', "Men's Ministry"]),
    ('family-ministries', 'Family Ministries',
     'Strengthening families through biblical principles, education, fellowship, and practical support.',
     None, ['Family', 'Family Ministry']),
    ('sabbath-school', 'Sabbath School',
     'Providing Bible study, fellowship, discipleship, and spiritual development for church members and visitors.',
     None, []),
    ('personal-ministries', 'Personal Ministries',
     'Equipping church members to share the gospel and participate in personal and community evangelism.',
     None, []),
    ('communication', 'Communication',
     'Sharing the church message and activities through effective communication and media.',
     None, []),
    ('health-ministries', 'Health Ministries',
     'Promoting healthy living and holistic wellbeing through education, outreach, and practical programs.',
     None, ['Health', 'Health Ministry']),
    ('education', 'Education',
     'Supporting Christian education and lifelong learning within the church and community.',
     None, []),
    ('stewardship', 'Stewardship',
     'Encouraging faithful management of time, talents, resources, and opportunities entrusted by God.',
     None, []),
    ('music', 'Music',
     'Supporting worship and evangelism through music and musical ministries.',
     None, ['Music Ministry']),
    ('publishing', 'Publishing',
     'Supporting the distribution and use of Christian literature for ministry and evangelism.',
     None, []),
    ('religious-liberty', 'Religious Liberty',
     'Promoting freedom of religion and conscience while supporting the church mission.',
     None, []),
    ('adventist-possibility-ministries', 'Adventist Possibility Ministries',
     'Creating opportunities for people of all abilities to participate fully in church life and ministry.',
     None, ['Possibility Ministry', 'Possibility Ministries']),
]


def seed(apps, schema_editor):
    Ministry = apps.get_model('ministries', 'Ministry')
    by_slug = {}

    for slug, name, description, parent_slug, aliases in MINISTRIES:
        # Already seeded (the migration was rolled back and applied again).
        ministry = Ministry.objects.filter(slug=slug).first()
        if ministry:
            by_slug[slug] = ministry
            continue
        # Reuse an existing record so its leader and poster are not lost.
        for candidate in [name, *aliases]:
            ministry = Ministry.objects.filter(name__iexact=candidate, slug__isnull=True).order_by('pk').first()
            if ministry:
                break
        if ministry is None:
            ministry = Ministry(description=description)

        ministry.name = name
        ministry.slug = slug
        ministry.is_permanent = True
        ministry.parent = by_slug.get(parent_slug)
        ministry.description = ministry.description or description
        ministry.save()

        # Nesting is one level deep: move any children of a sub-ministry up.
        if parent_slug:
            Ministry.objects.filter(parent=ministry).update(parent=by_slug[parent_slug])
        by_slug[slug] = ministry


class Migration(migrations.Migration):

    dependencies = [('ministries', '0003_ministry_details_and_permanence')]

    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
