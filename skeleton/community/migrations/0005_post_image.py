from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('community', '0004_f1307_community_features'),
    ]

    operations = [
        migrations.AddField(
            model_name='post',
            name='image',
            field=models.ImageField(blank=True, null=True, upload_to='community/posts/'),
        ),
    ]
