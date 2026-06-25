from django.db import migrations, models


LEVEL_POINT_THRESHOLDS = [
    0, 50, 120, 220, 350, 520, 720, 950, 1200, 1500,
    1830, 2200, 2600, 3030, 3500, 4000, 4550, 5150, 5800, 6500,
    7250, 8050, 8900, 9800, 10750, 11750, 12800, 13900, 15100, 16400,
]


def calculate_level(points):
    points = max(0, points or 0)
    level = 1
    for index, threshold in enumerate(LEVEL_POINT_THRESHOLDS, start=1):
        if points >= threshold:
            level = index
        else:
            break
    return level


def convert_level_to_number(apps, schema_editor):
    User = apps.get_model('accounts', 'User')
    for user in User.objects.all():
        user.level = str(calculate_level(user.points))
        user.save(update_fields=['level'])


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0004_user_age_user_investment_experience_and_more'),
    ]

    operations = [
        migrations.RunPython(convert_level_to_number, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='user',
            name='level',
            field=models.PositiveSmallIntegerField(default=1),
        ),
    ]
